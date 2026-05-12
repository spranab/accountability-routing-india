"""CAG performance audit report scraper (Channel 3).

Scrapes cag.gov.in performance audit reports for the Indian Comptroller
and Auditor General. Implements the URL pattern decoded in Week-1
accessibility audit (saga task #3):

    Listing  : /en/audit-report?report_type=54&gt=50&page=N
    Detail   : /en/audit-report/details/{report_id}
    PDF      : /uploads/download_audit_report/{year}/{filename}.pdf

The full Union performance-audit corpus is 234 reports across 24 pages,
spanning 2009-2026. This is the only Week-1 channel that doesn't need
VPN or browser-driven discovery — it's directly scrapable.

Usage:
    python -m src.ingest.cag_scraper list                  # dump full listing as JSONL
    python -m src.ingest.cag_scraper fetch <report_id>     # fetch one report + PDF
    python -m src.ingest.cag_scraper fetch-all --since 2019  # bulk fetch
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import re
import sys
import time
from pathlib import Path
from typing import Iterator
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://cag.gov.in"
LISTING_TEMPLATE = (
    BASE + "/en/audit-report?report_type=54&gt=50&page={page}"
)
DETAIL_TEMPLATE = BASE + "/en/audit-report/details/{report_id}"

# Polite headers — identify the scrape so site operators can contact us.
HEADERS = {
    "User-Agent": (
        "AccountabilityRoutingResearch/0.5 (+https://github.com/spranab "
        "research bot, contact developer@pranab.co.in)"
    )
}

DEFAULT_DATA_DIR = Path("data/raw/cag")


@dataclasses.dataclass
class AuditReport:
    """One row in the CAG performance-audit listing."""

    report_id: str            # numeric id from /details/{id}
    report_number: str        # e.g. "Report No. 35 of 2025"
    title: str
    ministry: str | None
    sector: str | None
    date_tabled: str | None   # ISO-ish, "YYYY-MM-DD" if known
    report_type: str = "Performance"
    detail_url: str = ""
    pdf_url: str | None = None
    pdf_size_bytes: int | None = None

    def as_jsonl(self) -> str:
        return json.dumps(dataclasses.asdict(self), ensure_ascii=False)


def _get(url: str, *, sleep_s: float = 1.0) -> str:
    """GET a CAG URL with polite throttle + a small retry."""
    last_err: Exception | None = None
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            r.raise_for_status()
            time.sleep(sleep_s)
            return r.text
        except requests.RequestException as exc:  # noqa: BLE001
            last_err = exc
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"GET {url} failed: {last_err}")


def _parse_listing(html: str) -> list[AuditReport]:
    """Extract one page of audit-report rows from the listing HTML."""
    soup = BeautifulSoup(html, "html.parser")
    rows: list[AuditReport] = []

    # The listing renders each report as a card / list-item; CAG uses
    # different markup variants across years, so we anchor on the
    # detail link `/en/audit-report/details/{id}` which is invariant.
    for a in soup.select('a[href*="/en/audit-report/details/"]'):
        href = a.get("href", "")
        m = re.search(r"/en/audit-report/details/(\d+)", href)
        if not m:
            continue
        report_id = m.group(1)
        title = a.get_text(strip=True)
        # Walk up to the nearest container to harvest neighbour fields.
        container = a.find_parent(["article", "li", "div"])
        text = container.get_text("\n", strip=True) if container else ""

        report_number_m = re.search(
            r"Report\s+(?:No\.?\s*)?(\d+)\s+of\s+(\d{4})", text, flags=re.I
        )
        report_number = (
            f"Report No. {report_number_m.group(1)} of {report_number_m.group(2)}"
            if report_number_m
            else ""
        )

        ministry_m = re.search(
            r"Ministry of [^\n]+|Department of [^\n]+", text
        )
        ministry = ministry_m.group(0).strip() if ministry_m else None

        date_m = re.search(
            r"\b(\d{1,2}\s+\w+\s+\d{4}|\d{4}-\d{2}-\d{2})\b", text
        )
        date_tabled = date_m.group(1) if date_m else None

        rows.append(
            AuditReport(
                report_id=report_id,
                report_number=report_number,
                title=title,
                ministry=ministry,
                sector=None,  # Sector parsed from detail page (sidebar)
                date_tabled=date_tabled,
                detail_url=urljoin(BASE, href),
            )
        )

    # Dedupe (the same detail-link may appear inside both title and "Read more")
    seen: set[str] = set()
    deduped: list[AuditReport] = []
    for r in rows:
        if r.report_id in seen:
            continue
        seen.add(r.report_id)
        deduped.append(r)
    return deduped


def _parse_detail(html: str, report: AuditReport) -> AuditReport:
    """Enrich `report` with sector + direct PDF URL from the detail page."""
    soup = BeautifulSoup(html, "html.parser")

    for a in soup.select('a[href*="/uploads/download_audit_report/"]'):
        href = a.get("href", "")
        report.pdf_url = urljoin(BASE, href)
        # Try to parse "(3.81 MB)" size label sitting beside the link.
        sib_text = (a.parent.get_text(" ", strip=True) if a.parent else "")
        size_m = re.search(r"\(([\d.]+)\s*(KB|MB|GB)\)", sib_text, flags=re.I)
        if size_m:
            value = float(size_m.group(1))
            unit = size_m.group(2).upper()
            mult = {"KB": 1024, "MB": 1024**2, "GB": 1024**3}[unit]
            report.pdf_size_bytes = int(value * mult)
        break

    # Sector tag is usually inside a definition list / sidebar.
    text = soup.get_text("\n", strip=True)
    sector_m = re.search(r"Sector\s*[:\-]\s*([^\n]+)", text)
    if sector_m:
        report.sector = sector_m.group(1).strip()

    return report


def list_all_reports(*, max_pages: int = 24) -> Iterator[AuditReport]:
    """Walk every page of the Union performance-audit listing."""
    for page in range(1, max_pages + 1):
        html = _get(LISTING_TEMPLATE.format(page=page))
        rows = _parse_listing(html)
        if not rows:
            return
        yield from rows


def fetch_detail(report: AuditReport) -> AuditReport:
    """Pull the detail page to enrich the audit-report metadata."""
    if not report.detail_url:
        report.detail_url = DETAIL_TEMPLATE.format(report_id=report.report_id)
    html = _get(report.detail_url)
    return _parse_detail(html, report)


def download_pdf(report: AuditReport, out_dir: Path = DEFAULT_DATA_DIR) -> Path:
    """Download the report PDF to `out_dir/{report_id}.pdf`. Returns path."""
    if not report.pdf_url:
        report = fetch_detail(report)
    if not report.pdf_url:
        raise RuntimeError(f"No PDF URL discoverable for report {report.report_id}")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{report.report_id}.pdf"
    if out_path.exists() and out_path.stat().st_size > 0:
        return out_path  # cached
    r = requests.get(report.pdf_url, headers=HEADERS, timeout=120, stream=True)
    r.raise_for_status()
    with out_path.open("wb") as f:
        for chunk in r.iter_content(chunk_size=64 * 1024):
            f.write(chunk)
    return out_path


def _cmd_list(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir or DEFAULT_DATA_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "listing.jsonl"
    n = 0
    with out_path.open("w", encoding="utf-8") as f:
        for r in list_all_reports(max_pages=args.max_pages):
            f.write(r.as_jsonl() + "\n")
            n += 1
            if args.verbose:
                print(f"[{n}] {r.report_number}  {r.title[:70]}", file=sys.stderr)
            if args.limit and n >= args.limit:
                break
    print(f"Listed {n} reports -> {out_path}")


def _cmd_fetch(args: argparse.Namespace) -> None:
    report = AuditReport(
        report_id=args.report_id,
        report_number="",
        title="",
        ministry=None,
        sector=None,
        date_tabled=None,
        detail_url=DETAIL_TEMPLATE.format(report_id=args.report_id),
    )
    report = fetch_detail(report)
    print(json.dumps(dataclasses.asdict(report), ensure_ascii=False, indent=2))
    if args.download:
        pdf_path = download_pdf(report, Path(args.out_dir or DEFAULT_DATA_DIR))
        print(f"PDF -> {pdf_path} ({pdf_path.stat().st_size} bytes)")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="dump full listing as JSONL")
    p_list.add_argument("--max-pages", type=int, default=24)
    p_list.add_argument("--limit", type=int, default=None)
    p_list.add_argument("--out-dir", default=None)
    p_list.add_argument("-v", "--verbose", action="store_true")
    p_list.set_defaults(func=_cmd_list)

    p_fetch = sub.add_parser("fetch", help="fetch one report's detail+PDF")
    p_fetch.add_argument("report_id")
    p_fetch.add_argument("--download", action="store_true", help="also download the PDF")
    p_fetch.add_argument("--out-dir", default=None)
    p_fetch.set_defaults(func=_cmd_fetch)

    args = p.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
