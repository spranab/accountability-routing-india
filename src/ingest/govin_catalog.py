"""data.gov.in catalog mapper for the 6 priority schemes.

Sweeps the api.data.gov.in `/lists` endpoint with `filters[title]=<keyword>`
for each scheme we care about in v0.5 Signal 2 substrate work, recording
every matching `resource_id` + metadata to a single JSONL.

This is useful even before per-resource authorization is granted: it lets
Pranab paste the resource_id list into the data.gov.in dashboard to
request access in bulk, instead of one-at-a-time. Once access is granted
the same resource_ids feed into `govin_client.fetch_page` for actual data.

Usage:
    python -m src.ingest.govin_catalog sweep
        # writes data/raw/govin/catalog.jsonl + a Markdown index

    python -m src.ingest.govin_catalog sweep --keywords PMAY MGNREGA NFSA \\
                                              --out data/raw/govin/catalog.jsonl
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

from src.ingest.govin_client import fetch_page  # type: ignore

# Default sweep — six schemes + a few high-yield synonyms.
DEFAULT_KEYWORDS = [
    "PMAY",            # PMAY-G + PMAY-U
    "Awas Yojana",     # legacy + Hindi naming
    "MGNREGA",
    "NREGA",
    "Job Card",
    "NFSA",
    "PDS",
    "Ration Card",
    "Ayushman",
    "PMJAY",
    "PMJDY",
    "Jan Dhan",
]

DEFAULT_OUT = Path("data/raw/govin/catalog.jsonl")
DEFAULT_MD = Path("data/raw/govin/catalog.md")


def sweep_keyword(keyword: str, *, max_pages: int = 20, page_size: int = 100):
    """Yield every catalog record whose `title` matches `keyword`."""
    offset = 0
    pages = 0
    total = None
    while pages < max_pages:
        page = fetch_page(
            resource_id="",  # ignored when we hit /lists directly below
            limit=page_size,
            offset=offset,
        ) if False else _fetch_lists(keyword, limit=page_size, offset=offset)

        records = page.get("records") or []
        if not records:
            return
        if total is None:
            total = int(page.get("total", 0))
        for rec in records:
            rec["_sweep_keyword"] = keyword
            yield rec
        offset += len(records)
        pages += 1
        if total and offset >= total:
            return
        time.sleep(0.4)  # polite throttle


def _fetch_lists(keyword: str, *, limit: int, offset: int) -> dict:
    """Hit the /lists endpoint directly (govin_client.fetch_page targets /resource/)."""
    import os
    import requests

    from src.ingest.govin_client import _load_env  # type: ignore

    _load_env()
    api_key = os.environ.get("GOV_IN_API_KEY", "")
    params = {
        "api-key": api_key,
        "format": "json",
        "limit": limit,
        "offset": offset,
        "filters[title]": keyword,
    }
    r = requests.get(
        "https://api.data.gov.in/lists",
        params=params,
        headers={"User-Agent": "AccountabilityRoutingResearch/0.5"},
        timeout=60,
    )
    if not r.ok:
        body = (r.text or "")[:200]
        raise RuntimeError(f"/lists HTTP {r.status_code} for keyword={keyword}: {body}")
    return r.json()


def _cmd_sweep(args: argparse.Namespace) -> None:
    out_path = Path(args.out or DEFAULT_OUT)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    keywords = args.keywords or DEFAULT_KEYWORDS

    seen_ids: set[str] = set()
    by_keyword: Counter = Counter()
    by_org: Counter = Counter()
    total_written = 0

    with out_path.open("w", encoding="utf-8") as f:
        for kw in keywords:
            print(f"[sweep] {kw!r}...", file=sys.stderr, flush=True)
            n_kw = 0
            try:
                for rec in sweep_keyword(kw, max_pages=args.max_pages_per_keyword):
                    rid = rec.get("index_name") or rec.get("resource_id")
                    if not rid:
                        continue
                    if rid in seen_ids:
                        by_keyword[kw] += 1  # still attribute the keyword hit
                        continue
                    seen_ids.add(rid)
                    by_keyword[kw] += 1
                    org_list = rec.get("org") or []
                    # data.gov.in occasionally nests org as list-of-lists
                    primary_org: str | None = None
                    if org_list:
                        first = org_list[0]
                        primary_org = first[0] if isinstance(first, list) and first else (
                            first if isinstance(first, str) else None
                        )
                    if primary_org:
                        by_org[primary_org] += 1
                    # Slim record — drop heavy 'field' schema for the catalog file
                    slim = {
                        "resource_id": rid,
                        "title": rec.get("title"),
                        "desc": (rec.get("desc") or "")[:300],
                        "org_type": rec.get("org_type"),
                        "org": rec.get("org"),
                        "sector": rec.get("sector"),
                        "created_date": rec.get("created_date"),
                        "updated_date": rec.get("updated_date"),
                        "active": rec.get("active"),
                        "matched_keyword": kw,
                    }
                    f.write(json.dumps(slim, ensure_ascii=False) + "\n")
                    n_kw += 1
                    total_written += 1
            except RuntimeError as exc:
                print(f"[sweep]   ERROR on {kw!r}: {exc}", file=sys.stderr)
            print(f"[sweep]   {kw!r}: {n_kw} new datasets", file=sys.stderr, flush=True)

    print(f"\n[sweep] DONE: {total_written} unique datasets -> {out_path}")
    print("[sweep] By keyword:")
    for kw, n in by_keyword.most_common():
        print(f"          {kw:>15}: {n}")
    print("[sweep] Top 10 publishing orgs:")
    for org, n in by_org.most_common(10):
        print(f"          {org}: {n}")

    # Write a Markdown index for human review
    if args.markdown:
        md_path = Path(args.markdown) if args.markdown != "default" else DEFAULT_MD
        _write_markdown_index(out_path, md_path)
        print(f"[sweep] Markdown index -> {md_path}")


def _write_markdown_index(jsonl_path: Path, md_path: Path) -> None:
    by_org: dict[str, list[dict]] = {}
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        org_list = rec.get("org") or ["(unknown)"]
        first = org_list[0] if org_list else "(unknown)"
        # Flatten nested-list orgs
        org_key = first[0] if isinstance(first, list) and first else (
            first if isinstance(first, str) else "(unknown)"
        )
        by_org.setdefault(org_key, []).append(rec)

    md_path.parent.mkdir(parents=True, exist_ok=True)
    with md_path.open("w", encoding="utf-8") as f:
        f.write("# data.gov.in catalog sweep — v0.5 priority schemes\n\n")
        f.write(f"Generated from `{jsonl_path}`.\n\n")
        f.write(
            "Paste resource_id values into the data.gov.in dashboard "
            "to request access (one-time per dataset).\n\n"
        )
        for org, recs in sorted(by_org.items(), key=lambda kv: -len(kv[1])):
            f.write(f"## {org} ({len(recs)})\n\n")
            for rec in recs[:50]:  # cap per-org to keep file scannable
                rid = rec.get("resource_id")
                title = (rec.get("title") or "").replace("\n", " ")
                kw = rec.get("matched_keyword", "")
                f.write(f"- `{rid}` — *{kw}* — {title}\n")
            if len(recs) > 50:
                f.write(f"- ...({len(recs) - 50} more in JSONL)\n")
            f.write("\n")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    p_sweep = sub.add_parser("sweep", help="sweep catalog for priority-scheme datasets")
    p_sweep.add_argument(
        "--keywords",
        nargs="*",
        default=None,
        help="keywords to search (default: 12 priority scheme keywords)",
    )
    p_sweep.add_argument("--max-pages-per-keyword", type=int, default=20)
    p_sweep.add_argument("--out", default=None)
    p_sweep.add_argument(
        "--markdown",
        nargs="?",
        const="default",
        default=None,
        help="also write a Markdown index for human review",
    )
    p_sweep.set_defaults(func=_cmd_sweep)

    args = p.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
