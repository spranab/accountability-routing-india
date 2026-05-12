"""Per-scheme divergence scoring for v0.5.

Given the cross_ref output, compute a divergence score that captures
whether two channels (CAG audit attention vs Rajya Sabha PQ attention)
allocate proportionally similar volume to each scheme.

The v0.5 divergence model is intentionally simple and interpretable:

    For each priority scheme S:
        cag_share = # CAG audit paras mentioning S      / total CAG paras
        rs_share  = # RS PQ datasets mentioning S       / total RS records
        log_ratio = log10((cag_share + eps) / (rs_share + eps))
        attention = cag_count + rs_count

    `log_ratio` is signed:
        +ve → CAG over-attends relative to RS
        -ve → RS over-attends relative to CAG
        ~0  → channels in proportional agreement on scheme priority

    `attention` measures aggregate channel interest; small values
    indicate the scheme is under-scrutinized overall.

Schemes plotted (attention vs log_ratio) reveal the divergence map:
  - upper-right: high attention, CAG-leaning  (audit-driven scrutiny)
  - upper-left:  high attention, RS-leaning   (parliamentary scrutiny)
  - lower-mid:   under-scrutinized            (potential blind spots)

Usage:
    python -m src.analysis.divergence summary
    python -m src.analysis.divergence summary --markdown
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

CAG_DIR = Path("data/processed/cag")
RS_PATH = Path("data/processed/govin/rs_pq_corpus.jsonl")
DEFAULT_OUT = Path("data/processed/divergence")

EPS = 1e-6


def _load_cag_paras() -> list[dict]:
    paras = []
    for jl in sorted(CAG_DIR.glob("*.jsonl")):
        for line in jl.read_text(encoding="utf-8").splitlines():
            paras.append(json.loads(line))
    return paras


def _load_rs_pqs() -> list[dict]:
    if not RS_PATH.exists():
        return []
    return [json.loads(l) for l in RS_PATH.read_text(encoding="utf-8").splitlines()]


def compute_divergence(
    cag_paras: list[dict],
    rs_pqs: list[dict],
) -> list[dict]:
    """Return per-scheme divergence rows."""
    total_cag = len(cag_paras)
    total_rs = len(rs_pqs)
    if total_cag == 0 or total_rs == 0:
        return []

    cag_counts: Counter = Counter()
    for p in cag_paras:
        for s in p.get("schemes_mentioned") or []:
            cag_counts[s] += 1

    rs_counts: Counter = Counter()
    for p in rs_pqs:
        for s in p.get("schemes_mentioned") or []:
            rs_counts[s] += 1

    all_schemes = set(cag_counts) | set(rs_counts)
    rows: list[dict] = []
    for s in all_schemes:
        cag_n = cag_counts.get(s, 0)
        rs_n = rs_counts.get(s, 0)
        cag_share = cag_n / total_cag
        rs_share = rs_n / total_rs
        log_ratio = math.log10((cag_share + EPS) / (rs_share + EPS))
        attention = cag_n + rs_n
        # Concentration-adjusted score — schemes where BOTH channels attend
        # and proportions match get a high "agreement" magnitude; schemes
        # where one channel attends but the other doesn't get high
        # "divergence" magnitude.
        agreement = 1.0 / (1.0 + abs(log_ratio))
        rows.append(
            {
                "scheme": s,
                "cag_count": cag_n,
                "rs_count": rs_n,
                "cag_share": cag_share,
                "rs_share": rs_share,
                "log_ratio": log_ratio,
                "attention": attention,
                "agreement": agreement,
                "channel_lean": "CAG" if log_ratio > 0.2 else ("RS" if log_ratio < -0.2 else "balanced"),
            }
        )
    rows.sort(key=lambda r: -r["attention"])
    return rows


def _cmd_summary(args: argparse.Namespace) -> None:
    paras = _load_cag_paras()
    pqs = _load_rs_pqs()
    rows = compute_divergence(paras, pqs)
    if not rows:
        print("No data — load CAG paras + RS PQ corpus first.")
        return

    print(f"CAG paras (corpus):     {len(paras)}")
    print(f"RS PQ records (corpus): {len(pqs)}")
    print()
    print("Per-scheme divergence (sorted by total attention):")
    print(f"  {'scheme':>12}  {'CAG#':>5}  {'RS#':>5}  {'log_ratio':>9}  {'lean':>9}  {'agreement':>9}")
    print(f"  {'-'*12}  {'-'*5}  {'-'*5}  {'-'*9}  {'-'*9}  {'-'*9}")
    for r in rows:
        print(
            f"  {r['scheme']:>12}  "
            f"{r['cag_count']:>5}  {r['rs_count']:>5}  "
            f"{r['log_ratio']:>+9.3f}  "
            f"{r['channel_lean']:>9}  "
            f"{r['agreement']:>9.3f}"
        )

    # Save JSONL and optional Markdown
    out_path = Path(args.out or DEFAULT_OUT / "scheme_divergence.jsonl")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"\n-> {out_path}")

    if args.markdown:
        md_path = out_path.with_suffix(".md")
        _write_markdown(rows, md_path, len(paras), len(pqs))
        print(f"-> {md_path}")


def _write_markdown(rows: list[dict], md_path: Path, n_cag: int, n_rs: int) -> None:
    with md_path.open("w", encoding="utf-8") as f:
        f.write("# Per-scheme Channel Divergence (v0.5)\n\n")
        f.write(f"Corpus: {n_cag} CAG audit paras x {n_rs} Rajya Sabha PQ records.\n\n")
        f.write("`log_ratio = log10(cag_share / rs_share)`. Positive = CAG over-attends; ")
        f.write("negative = RS over-attends; near zero = balanced.\n\n")
        f.write("| Scheme | CAG paras | RS PQs | log_ratio | Channel lean | Agreement |\n")
        f.write("| ------ | ---------:| ------:| ---------:| ------------ | --------- |\n")
        for r in rows:
            f.write(
                f"| {r['scheme']} | {r['cag_count']} | {r['rs_count']} | "
                f"{r['log_ratio']:+.3f} | {r['channel_lean']} | "
                f"{r['agreement']:.3f} |\n"
            )


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    p_sum = sub.add_parser("summary", help="per-scheme divergence table")
    p_sum.add_argument("--out", default=None)
    p_sum.add_argument("--markdown", action="store_true")
    p_sum.set_defaults(func=_cmd_summary)

    args = p.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
