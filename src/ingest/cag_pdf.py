"""CAG performance-audit PDF text extractor + audit-para segmenter.

Channel-3 ingest stage 2: turns the downloaded `data/raw/cag/{id}.pdf`
files into structured records that downstream divergence / outbreak
detection can consume.

The CAG performance-audit PDFs use a fairly consistent structure:

    - Front matter: title page, preface, table of contents
    - Executive summary (highlights, recommendations)
    - Chapter 1: Introduction / scheme background
    - Chapter 2+: Findings (one "audit para" per finding, numbered)
    - Annexures with district-wise / state-wise tables

We segment on numbered-finding boundaries (regex `^(\d+\.\d+(\.\d+)?)\s+`)
and on chapter headers. Each "audit para" gets:
    - para_id (e.g. "2.4.3")
    - chapter heading
    - title heading
    - body text
    - any tables that fall under it
    - mentioned scheme names + ministry refs (regex pass for keyword tags)

Usage:
    python -m src.ingest.cag_pdf extract <pdf_path> [--out data/processed/cag/{id}.jsonl]
    python -m src.ingest.cag_pdf extract-all  # all PDFs under data/raw/cag/
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import re
import sys
from pathlib import Path
from typing import Iterator

# Regex set for CAG performance-audit segmentation
PARA_NUM_RE = re.compile(r"^\s*(\d+(?:\.\d+){1,3})\s+", re.MULTILINE)
CHAPTER_RE = re.compile(
    r"^\s*(CHAPTER\s+[IVX0-9]+|EXECUTIVE\s+SUMMARY|RECOMMENDATIONS?)\s*$",
    re.IGNORECASE | re.MULTILINE,
)
# Priority schemes — used to tag each audit para with which v0.5 scheme it touches
SCHEME_PATTERNS = {
    "PMAY-G": re.compile(r"\b(PMAY-?G|PMAY\s*Gramin|Pradhan\s+Mantri\s+Awa+s\s+Yojana[\s\-]*Gramin)\b", re.I),
    "PMAY-U": re.compile(r"\b(PMAY-?U|PMAY\s*Urban|Pradhan\s+Mantri\s+Awa+s\s+Yojana[\s\-]*Urban)\b", re.I),
    "NFSA": re.compile(r"\b(NFSA|National\s+Food\s+Security\s+Act)\b", re.I),
    "PDS": re.compile(r"\b(TPDS|Targeted\s+Public\s+Distribution\s+System|PDS|Fair\s+Price\s+Shop)\b", re.I),
    "MGNREGA": re.compile(r"\b(MGNREGA|MGNREGS|NREGA|NREGS|Mahatma\s+Gandhi\s+National\s+Rural\s+Employment)\b", re.I),
    "Ayushman": re.compile(r"\b(Ayushman\s+Bharat|PM-?JAY|PMJAY)\b", re.I),
    "PMJDY": re.compile(r"\b(PMJDY|Pradhan\s+Mantri\s+Jan\s+Dhan\s+Yojana|Jan\s+Dhan)\b", re.I),
    "DDUGJY": re.compile(r"\b(DDUGJY|Deen\s+Dayal\s+Upadhyaya\s+Gram\s+Jyoti)\b", re.I),
    "PMKVY": re.compile(r"\b(PMKVY|Pradhan\s+Mantri\s+Kaushal\s+Vikas)\b", re.I),
    "Saubhagya": re.compile(r"\b(Saubhagya|PMSBHGY|Pradhan\s+Mantri\s+Sahaj\s+Bijli)\b", re.I),
}
MINISTRY_RE = re.compile(
    r"\bMinistry\s+of\s+[A-Z][A-Za-z &,/\-]+(?=[\.,\n]|\s+(?:and|to|for|of|on|the))",
)


@dataclasses.dataclass
class AuditPara:
    """One numbered finding in a CAG performance audit."""

    pdf_id: str          # report_id from cag_scraper (filename without .pdf)
    para_id: str         # e.g. "2.4.3" — paragraph number
    chapter: str | None
    heading: str | None
    body: str
    page_start: int
    page_end: int
    schemes_mentioned: list[str]
    ministries_mentioned: list[str]
    char_count: int

    def as_jsonl(self) -> str:
        return json.dumps(dataclasses.asdict(self), ensure_ascii=False)


def extract_pages(pdf_path: Path) -> list[tuple[int, str]]:
    """Return (page_number, page_text) tuples. Page numbers are 1-indexed."""
    import pdfplumber

    out: list[tuple[int, str]] = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            out.append((i, text))
    return out


def _detect_schemes(text: str) -> list[str]:
    return sorted({k for k, p in SCHEME_PATTERNS.items() if p.search(text)})


def _detect_ministries(text: str) -> list[str]:
    raw = MINISTRY_RE.findall(text)
    # de-noise: trim trailing commas/periods, dedupe
    out: set[str] = set()
    for m in raw:
        m = m.strip().rstrip(",.")
        # keep "Ministry of X" up to ~6 words to avoid trailing garbage
        words = m.split()
        if len(words) <= 8:
            out.add(m)
    return sorted(out)


def segment_paras(pages: list[tuple[int, str]], pdf_id: str) -> Iterator[AuditPara]:
    """Walk pages, segment on `N.N` para boundaries, emit AuditPara records."""
    # Flatten into a single stream of (page_no, line, kind) where kind is
    # one of "para_start", "chapter", "text". This lets the segmenter reset
    # chapter context as we go.
    current_chapter: str | None = None
    current_para_id: str | None = None
    current_heading: str | None = None
    current_body: list[str] = []
    current_page_start: int = 1
    current_page_end: int = 1

    def flush() -> AuditPara | None:
        if not current_para_id:
            return None
        body = "\n".join(current_body).strip()
        if len(body) < 40:  # skip TOC / index-style stubs
            return None
        return AuditPara(
            pdf_id=pdf_id,
            para_id=current_para_id,
            chapter=current_chapter,
            heading=current_heading,
            body=body,
            page_start=current_page_start,
            page_end=current_page_end,
            schemes_mentioned=_detect_schemes(body),
            ministries_mentioned=_detect_ministries(body),
            char_count=len(body),
        )

    for page_no, text in pages:
        for raw_line in text.split("\n"):
            line = raw_line.rstrip()
            if not line.strip():
                if current_para_id:
                    current_body.append("")  # preserve paragraph breaks
                continue

            chap_m = CHAPTER_RE.match(line)
            if chap_m:
                # Flush current para before changing chapter
                p = flush()
                if p is not None:
                    yield p
                current_para_id = None
                current_heading = None
                current_body = []
                current_chapter = chap_m.group(1).strip()
                continue

            para_m = PARA_NUM_RE.match(line)
            if para_m:
                # Boundary — flush previous, start new
                p = flush()
                if p is not None:
                    yield p
                current_para_id = para_m.group(1)
                # The rest of the line is the para heading
                current_heading = line[para_m.end():].strip() or None
                current_body = []
                current_page_start = page_no
                current_page_end = page_no
                continue

            if current_para_id:
                current_body.append(line)
                current_page_end = page_no

    # Last para in document
    p = flush()
    if p is not None:
        yield p


def extract_pdf(pdf_path: Path, out_path: Path | None = None) -> Path:
    """Extract `pdf_path` to JSONL of AuditPara records. Returns out path."""
    pdf_id = pdf_path.stem
    if out_path is None:
        out_path = Path("data/processed/cag") / f"{pdf_id}.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    pages = extract_pages(pdf_path)
    if not pages:
        raise RuntimeError(f"No pages extracted from {pdf_path}")

    n = 0
    with out_path.open("w", encoding="utf-8") as f:
        for para in segment_paras(pages, pdf_id=pdf_id):
            f.write(para.as_jsonl() + "\n")
            n += 1

    print(f"Extracted {n} audit paras from {pdf_path.name} ({len(pages)} pages) -> {out_path}")
    return out_path


def _cmd_extract(args: argparse.Namespace) -> None:
    pdf_path = Path(args.pdf)
    extract_pdf(pdf_path, Path(args.out) if args.out else None)


def _cmd_extract_all(args: argparse.Namespace) -> None:
    raw_dir = Path(args.raw_dir or "data/raw/cag")
    out_dir = Path(args.out_dir or "data/processed/cag")
    pdfs = sorted(raw_dir.glob("*.pdf"))
    if not pdfs:
        print(f"No PDFs found under {raw_dir}", file=sys.stderr)
        return
    for pdf in pdfs:
        out_path = out_dir / f"{pdf.stem}.jsonl"
        if out_path.exists() and out_path.stat().st_size > 0 and not args.force:
            print(f"[skip] {pdf.name} -> {out_path} already exists")
            continue
        try:
            extract_pdf(pdf, out_path)
        except Exception as exc:  # noqa: BLE001
            print(f"[error] {pdf.name}: {exc}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    p_one = sub.add_parser("extract", help="extract one PDF")
    p_one.add_argument("pdf")
    p_one.add_argument("--out", default=None)
    p_one.set_defaults(func=_cmd_extract)

    p_all = sub.add_parser("extract-all", help="extract every PDF under data/raw/cag/")
    p_all.add_argument("--raw-dir", default=None)
    p_all.add_argument("--out-dir", default=None)
    p_all.add_argument("--force", action="store_true", help="re-extract even if output exists")
    p_all.set_defaults(func=_cmd_extract_all)

    args = p.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
