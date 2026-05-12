"""Rajya Sabha parliamentary-question metadata extractor (Channel 4 substrate).

Parses data.gov.in catalog records published by `Rajya Sabha` into
structured (scheme, question_type, question_date, ministry, topic) tuples.
Each title follows the convention:

    "<TOPIC / DATA SLICE> (in reply to (Starred|Unstarred) Question
     [No. NNN]? on <DATE>)"

Even when /resource/{id} access is gated, the *title metadata* gives us
the Channel-4 substrate the v0.5 adverse-signal composite needs:
"recurring PQ on same scheme in later session."

Usage:
    python -m src.ingest.rs_pq_extractor extract \\
        --in  data/raw/govin/catalog.jsonl \\
        --out data/processed/govin/rs_pq_corpus.jsonl
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Iterator

# ---------------------------------------------------------------------------
# Title-pattern regex set
# ---------------------------------------------------------------------------

# The "(in reply to ... Question on DATE)" tail. Order of patterns matters —
# more specific patterns come first.
PQ_TAIL_RE = re.compile(
    r"""
    \(\s*
    (?:in\s+reply\s+to\s+)?
    (?P<qtype>Starred|Un[-\s]?starred|Lok\s+Sabha\s+(?:Un)?starred|Rajya\s+Sabha\s+(?:Un)?starred)
    \s+
    Question(?:\s+No\.?\s*[\d,/]+)?
    \s+
    (?:on|dated)\s+
    (?P<date>\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+,?\s*\d{4}|\d{1,2}[\-/.]\d{1,2}[\-/.]\d{2,4})
    \s*\)\s*$
    """,
    re.IGNORECASE | re.VERBOSE,
)

# Fallback for titles missing the "in reply to" prefix
PQ_TAIL_FALLBACK_RE = re.compile(
    r"\((?P<qtype>Starred|Un[-\s]?starred)\s+Question[^)]*?(?P<date>\d{1,2}[^)]*?\d{4})[^)]*\)\s*$",
    re.IGNORECASE,
)

# "From: Ministry of X" tag that sometimes appears
FROM_MINISTRY_RE = re.compile(
    r"\(\s*From\s*:\s*(?P<ministry>Ministry\s+of\s+[^)]+|Department\s+of\s+[^)]+)\)",
    re.IGNORECASE,
)

# In-line "Ministry of X" mentions in the topic text
INLINE_MINISTRY_RE = re.compile(
    r"Ministry\s+of\s+[A-Z][A-Za-z &,/\-]+?(?=[,.\(]|\s+(?:and|in|on|to|for|the|during))",
)

# Scheme detection — reused / harmonized with cag_pdf.py
SCHEME_PATTERNS = {
    "PMAY-G": re.compile(r"\b(PMAY-?G|PMAY\s*Gramin|Pradhan\s+Mantri\s+Awa+s\s+Yojana[\s\-]*Gramin|Indira\s+Awa+s\s+Yojana|IAY)\b", re.I),
    "PMAY-U": re.compile(r"\b(PMAY-?U|PMAY\s*Urban|Pradhan\s+Mantri\s+Awa+s\s+Yojana[\s\-]*Urban|Housing\s+for\s+All)\b", re.I),
    "MGNREGA": re.compile(r"\b(MGNREGA|MGNREGS|NREGA|NREGS|Mahatma\s+Gandhi\s+National\s+Rural\s+Employment)\b", re.I),
    "NFSA": re.compile(r"\b(NFSA|National\s+Food\s+Security\s+Act)\b", re.I),
    "PDS": re.compile(r"\b(TPDS|Targeted\s+Public\s+Distribution\s+System|PDS|Fair\s+Price\s+Shop)\b", re.I),
    "Ayushman": re.compile(r"\b(Ayushman\s+Bharat|PM-?JAY|PMJAY|Ayushman\s+Card|Ayushman\s+Vay)\b", re.I),
    "PMJDY": re.compile(r"\b(PMJDY|Pradhan\s+Mantri\s+Jan\s+Dhan\s+Yojana|Jan\s+Dhan)\b", re.I),
    "DDUGJY": re.compile(r"\b(DDUGJY|Deen\s+Dayal\s+Upadhyaya\s+Gram\s+Jyoti)\b", re.I),
    "PMKVY": re.compile(r"\b(PMKVY|Pradhan\s+Mantri\s+Kaushal\s+Vikas)\b", re.I),
    "Saubhagya": re.compile(r"\b(Saubhagya|PMSBHGY)\b", re.I),
    "PM-KISAN": re.compile(r"\b(PM[-\s]?KISAN)\b", re.I),
    "Atal Pension": re.compile(r"\b(Atal\s+Pension|APY)\b", re.I),
}

DATE_FORMATS = [
    "%d %B, %Y",   # "6 April, 2022"
    "%d %B %Y",    # "6 April 2022"
    "%d-%m-%Y",
    "%d/%m/%Y",
    "%d-%m-%y",
    "%d %b, %Y",
    "%d %b %Y",
]


@dataclasses.dataclass
class ParliamentaryAnswer:
    """One structured Rajya Sabha question-answer derived from catalog metadata."""

    resource_id: str
    title: str
    topic: str
    question_type: str | None         # "starred" | "unstarred"
    question_date_iso: str | None     # YYYY-MM-DD if parseable
    question_date_raw: str | None
    ministry: str | None
    schemes_mentioned: list[str]
    matched_keyword: str | None       # which sweep keyword surfaced this record
    catalog_org: list

    def as_jsonl(self) -> str:
        return json.dumps(dataclasses.asdict(self), ensure_ascii=False)


def _normalize_qtype(raw: str) -> str | None:
    t = raw.lower().replace("-", " ").replace("  ", " ").strip()
    if "unstarred" in t or "un starred" in t:
        return "unstarred"
    if "starred" in t:
        return "starred"
    return None


def _parse_date(raw: str) -> str | None:
    if not raw:
        return None
    cleaned = re.sub(r"(\d+)(st|nd|rd|th)", r"\1", raw).strip().rstrip(",.")
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(cleaned, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def _detect_schemes(text: str) -> list[str]:
    return sorted({k for k, p in SCHEME_PATTERNS.items() if p.search(text)})


def _detect_ministry(text: str) -> str | None:
    m = FROM_MINISTRY_RE.search(text)
    if m:
        return m.group("ministry").strip().rstrip(",.)")
    m = INLINE_MINISTRY_RE.search(text)
    if m:
        return m.group(0).strip().rstrip(",.")
    return None


def parse_title(title: str) -> tuple[str, str | None, str | None, str | None]:
    """Return (topic, question_type, date_iso, date_raw)."""
    title = title.strip()
    m = PQ_TAIL_RE.search(title)
    if not m:
        m = PQ_TAIL_FALLBACK_RE.search(title)
    if not m:
        return title, None, None, None
    topic = title[: m.start()].strip().rstrip(",.;:")
    qtype = _normalize_qtype(m.group("qtype"))
    date_raw = m.group("date")
    date_iso = _parse_date(date_raw)
    return topic, qtype, date_iso, date_raw


def extract_from_catalog(catalog_jsonl: Path) -> Iterator[ParliamentaryAnswer]:
    """Walk the catalog JSONL and emit ParliamentaryAnswer records for RS rows."""
    for line in catalog_jsonl.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        org = rec.get("org") or []
        # Flatten nested-list orgs
        first = org[0] if org else None
        primary = first[0] if isinstance(first, list) and first else (
            first if isinstance(first, str) else None
        )
        if primary != "Rajya Sabha":
            continue
        title = rec.get("title") or ""
        topic, qtype, date_iso, date_raw = parse_title(title)
        ministry = _detect_ministry(title) or _detect_ministry(rec.get("desc") or "")
        schemes = _detect_schemes(title) or _detect_schemes(rec.get("desc") or "")
        yield ParliamentaryAnswer(
            resource_id=rec.get("resource_id", ""),
            title=title,
            topic=topic,
            question_type=qtype,
            question_date_iso=date_iso,
            question_date_raw=date_raw,
            ministry=ministry,
            schemes_mentioned=schemes,
            matched_keyword=rec.get("matched_keyword"),
            catalog_org=rec.get("org") or [],
        )


def _cmd_extract(args: argparse.Namespace) -> None:
    in_path = Path(args.in_path)
    out_path = Path(args.out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    by_year: Counter = Counter()
    by_qtype: Counter = Counter()
    by_scheme: Counter = Counter()
    by_ministry: Counter = Counter()

    n_total = 0
    n_with_date = 0
    n_with_qtype = 0
    n_with_scheme = 0

    with out_path.open("w", encoding="utf-8") as f:
        for pq in extract_from_catalog(in_path):
            f.write(pq.as_jsonl() + "\n")
            n_total += 1
            if pq.question_date_iso:
                n_with_date += 1
                by_year[pq.question_date_iso[:4]] += 1
            if pq.question_type:
                n_with_qtype += 1
                by_qtype[pq.question_type] += 1
            for s in pq.schemes_mentioned:
                by_scheme[s] += 1
            if pq.schemes_mentioned:
                n_with_scheme += 1
            if pq.ministry:
                by_ministry[pq.ministry] += 1

    pct = lambda n: f"{100*n/n_total:.1f}%" if n_total else "0%"
    print(f"Extracted {n_total} Rajya Sabha PQ-answer records -> {out_path}")
    print(f"  With question type:  {n_with_qtype} ({pct(n_with_qtype)})")
    print(f"  With parsed date:    {n_with_date} ({pct(n_with_date)})")
    print(f"  With scheme tag:     {n_with_scheme} ({pct(n_with_scheme)})")
    print()
    print("Question type distribution:")
    for k, v in by_qtype.most_common():
        print(f"    {k:>12}: {v}")
    print()
    print("Year distribution (parsed dates):")
    for y, v in sorted(by_year.items()):
        print(f"    {y}: {v}")
    print()
    print("Scheme coverage (top 10):")
    for k, v in by_scheme.most_common(10):
        print(f"    {k:>12}: {v}")
    print()
    print("Top ministries (top 10):")
    for k, v in by_ministry.most_common(10):
        print(f"    {v:>5}  {k}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    p_ex = sub.add_parser("extract", help="parse RS catalog rows into PQ records")
    p_ex.add_argument("--in", dest="in_path", default="data/raw/govin/catalog.jsonl")
    p_ex.add_argument("--out", dest="out_path",
                      default="data/processed/govin/rs_pq_corpus.jsonl")
    p_ex.set_defaults(func=_cmd_extract)

    args = p.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
