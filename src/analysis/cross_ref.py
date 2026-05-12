"""Cross-channel cross-reference — kill-gate-lite for v0.5.

For each CAG audit paragraph (Channel 3, extracted) that mentions a v0.5
priority scheme, find Rajya Sabha parliamentary-question datasets
(Channel 4 substrate, derived from data.gov.in catalog) that touch the
same scheme. This is a stripped-down preview of the cross-channel
divergence story before we have full Channel 1/2/4 corpora.

The output shows, for every CAG finding, "what did the Rajya Sabha
publish that touches the same scheme around the same time?" — which is
the literal mechanism of cross-channel divergence detection.

Usage:
    python -m src.analysis.cross_ref summary
    python -m src.analysis.cross_ref pairs --cag-id 123660 --top 10
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

CAG_DIR = Path("data/processed/cag")
CAG_LISTING = Path("data/raw/cag/listing.jsonl")
RS_PATH = Path("data/processed/govin/rs_pq_corpus.jsonl")
DEFAULT_OUT = Path("data/processed/cross_ref")

# "Report No. N of YYYY" — recover tabling-year from the CAG listing title
REPORT_YEAR_RE = re.compile(r"Report\s+(?:No\.?\s*)?\d+\s+of\s+(\d{4})", re.I)


def _load_cag_listing_years() -> dict[str, int]:
    """Map CAG report_id -> tabling year derived from `Report No. N of YYYY`."""
    if not CAG_LISTING.exists():
        return {}
    out: dict[str, int] = {}
    for line in CAG_LISTING.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        title = rec.get("title") or ""
        m = REPORT_YEAR_RE.search(title)
        if m:
            out[rec.get("report_id", "")] = int(m.group(1))
    return out


def _load_cag_paras() -> list[dict]:
    paras: list[dict] = []
    years = _load_cag_listing_years()
    for jl in sorted(CAG_DIR.glob("*.jsonl")):
        for line in jl.read_text(encoding="utf-8").splitlines():
            para = json.loads(line)
            # Enrich with report tabling year
            para["report_year"] = years.get(para.get("pdf_id", ""))
            paras.append(para)
    return paras


def _load_rs_pqs() -> list[dict]:
    if not RS_PATH.exists():
        return []
    return [json.loads(l) for l in RS_PATH.read_text(encoding="utf-8").splitlines()]


def cross_ref(
    cag_paras: list[dict],
    rs_pqs: list[dict],
    *,
    window_months: int | None = None,
) -> list[dict]:
    """For each CAG para, find RS PQs sharing a scheme tag.

    When `window_months` is set, requires the RS PQ date to fall within
    [report_year - 18mo, report_year + window_months) months of the CAG
    report's tabling year. RS PQs without parseable dates remain matched
    (we mark them as `date_in_window=None` so downstream can filter).

    This is the v0.5 adverse-signal-composite temporal hook: a CAG audit
    flagging a scheme should plausibly correlate with parliamentary
    questions on that scheme in a +/-window around the audit tabling.
    """
    # Index RS PQs by scheme
    rs_by_scheme: dict[str, list[dict]] = defaultdict(list)
    for pq in rs_pqs:
        for s in pq.get("schemes_mentioned") or []:
            rs_by_scheme[s].append(pq)

    pairs: list[dict] = []
    for para in cag_paras:
        schemes = para.get("schemes_mentioned") or []
        if not schemes:
            continue
        report_year = para.get("report_year")
        matches: list[dict] = []
        for s in schemes:
            for pq in rs_by_scheme.get(s, []):
                pq_date_str = pq.get("question_date_iso")
                date_in_window: bool | None = None
                if window_months is not None and report_year and pq_date_str:
                    try:
                        pq_date = datetime.strptime(pq_date_str, "%Y-%m-%d")
                        report_t0 = datetime(report_year, 1, 1)
                        delta = pq_date - report_t0
                        date_in_window = (
                            timedelta(days=-18 * 30) <= delta
                            <= timedelta(days=window_months * 30)
                        )
                        if not date_in_window:
                            continue
                    except ValueError:
                        date_in_window = None
                matches.append(
                    {
                        "scheme": s,
                        "pq_resource_id": pq.get("resource_id"),
                        "pq_title": pq.get("title"),
                        "pq_date": pq_date_str,
                        "pq_type": pq.get("question_type"),
                        "pq_ministry": pq.get("ministry"),
                        "date_in_window": date_in_window,
                    }
                )
        if not matches:
            continue
        pairs.append(
            {
                "cag_pdf_id": para.get("pdf_id"),
                "cag_report_year": report_year,
                "cag_para_id": para.get("para_id"),
                "cag_chapter": para.get("chapter"),
                "cag_heading": para.get("heading"),
                "cag_schemes": schemes,
                "cag_ministries": para.get("ministries_mentioned") or [],
                "cag_pages": (para.get("page_start"), para.get("page_end")),
                "match_count": len(matches),
                "rs_matches": matches,
            }
        )
    return pairs


def _cmd_summary(args: argparse.Namespace) -> None:
    paras = _load_cag_paras()
    pqs = _load_rs_pqs()
    print(f"CAG audit paras loaded:        {len(paras)}")
    print(f"  with report-year:            {sum(1 for p in paras if p.get('report_year'))}")
    print(f"RS PQ records loaded:          {len(pqs)}")
    print(f"  with parsed date:            {sum(1 for p in pqs if p.get('question_date_iso'))}")
    print()

    pairs = cross_ref(paras, pqs, window_months=args.window_months)
    label = (
        f"(temporal window: -18mo / +{args.window_months}mo around CAG tabling)"
        if args.window_months is not None else
        "(no temporal filter)"
    )
    print(f"{label}")
    print(f"CAG paras with >=1 RS match:   {len(pairs)}")
    print(f"Total CAG <-> RS pair records: {sum(p['match_count'] for p in pairs)}")
    print()

    # Per-scheme cross-ref coverage
    per_scheme: Counter = Counter()
    for p in pairs:
        for s in p["cag_schemes"]:
            per_scheme[s] += p["match_count"]
    print("Cross-references by scheme:")
    for s, n in per_scheme.most_common():
        print(f"  {s:>12}: {n} CAG-RS pair records")
    print()

    # Sample 3 pairs to inspect
    print("Sample cross-references:")
    for pair in pairs[:3]:
        print(
            f"  CAG: {pair['cag_pdf_id']} para {pair['cag_para_id']} "
            f"({pair['cag_chapter']}) - {pair['cag_heading']}"
        )
        for m in pair["rs_matches"][:3]:
            date_str = m["pq_date"] or "(no date)"
            print(
                f"    -> RS {m['pq_resource_id']} [{m['scheme']} | {date_str}] "
                f"{(m['pq_title'] or '')[:90]}"
            )
        if len(pair["rs_matches"]) > 3:
            print(f"    ...({len(pair['rs_matches']) - 3} more)")
        print()


def _cmd_pairs(args: argparse.Namespace) -> None:
    paras = _load_cag_paras()
    pqs = _load_rs_pqs()
    if args.cag_id:
        paras = [p for p in paras if p.get("pdf_id") == args.cag_id]
        if not paras:
            print(f"No CAG paras for pdf_id={args.cag_id}", file=sys.stderr)
            return
    pairs = cross_ref(paras, pqs)
    out_path = Path(args.out or DEFAULT_OUT / "pairs.jsonl")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for p in pairs[: args.top] if args.top else pairs:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print(f"Wrote {min(len(pairs), args.top or len(pairs))} pair records -> {out_path}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    p_sum = sub.add_parser("summary", help="cross-ref coverage stats")
    p_sum.add_argument(
        "--window-months",
        type=int,
        default=None,
        help="only match RS PQs within (-18mo, +WINDOW mo) of CAG tabling year",
    )
    p_sum.set_defaults(func=_cmd_summary)

    p_pairs = sub.add_parser("pairs", help="dump all CAG<->RS pair records")
    p_pairs.add_argument("--cag-id", default=None,
                         help="restrict to one CAG report id (e.g. 123660)")
    p_pairs.add_argument("--top", type=int, default=None,
                         help="cap number of pair records written")
    p_pairs.add_argument("--out", default=None)
    p_pairs.set_defaults(func=_cmd_pairs)

    args = p.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
