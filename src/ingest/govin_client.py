"""data.gov.in API client (Open Government Data Platform India).

Wraps api.data.gov.in for authenticated access to Indian government
datasets. The API key is read from the GOV_IN_API_KEY environment
variable (loaded from `.env` at the project root).

Primary use in this project:
    - Scheme MIS data for Signal 2 (PMAY-G, NFSA, MGNREGA, Ayushman, PMJDY)
    - Exposure denominators (sanctioned houses, ration cards, active job cards)

Catalog browse:
    Use the data.gov.in web catalog (https://data.gov.in/catalogsv2) to
    discover resource IDs for the schemes you care about. Then call
    `fetch(resource_id)` here.

Usage:
    python -m src.ingest.govin_client info <resource_id>
    python -m src.ingest.govin_client fetch <resource_id> --limit 10 --offset 0
    python -m src.ingest.govin_client dump <resource_id> --out data/raw/govin/{id}.jsonl
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import requests

API_BASE = "https://api.data.gov.in"
DEFAULT_TIMEOUT = 120  # seconds — data.gov.in can be slow
DEFAULT_PAGE_SIZE = 1000
HEADERS = {
    "User-Agent": (
        "AccountabilityRoutingResearch/0.5 (contact developer@pranab.co.in)"
    )
}


def _load_env(env_path: Path = Path(".env")) -> None:
    """Tiny .env loader — populate os.environ from KEY=VAL lines."""
    if not env_path.exists():
        return
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        if k.strip() not in os.environ:
            os.environ[k.strip()] = v.strip()


def _get_key() -> str:
    _load_env()
    key = os.environ.get("GOV_IN_API_KEY")
    if not key:
        raise SystemExit(
            "GOV_IN_API_KEY not set. Add it to .env at the project root "
            "or export it as an environment variable."
        )
    return key


def fetch_page(
    resource_id: str,
    *,
    limit: int = DEFAULT_PAGE_SIZE,
    offset: int = 0,
    filters: dict[str, str] | None = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """Fetch one page of records from a data.gov.in resource.

    Returns the raw JSON response, which includes:
        title, description, total, count, records, field
    """
    params: dict[str, Any] = {
        "api-key": _get_key(),
        "format": "json",
        "limit": limit,
        "offset": offset,
    }
    if filters:
        for k, v in filters.items():
            params[f"filters[{k}]"] = v

    url = f"{API_BASE}/resource/{resource_id}"
    r = requests.get(url, params=params, headers=HEADERS, timeout=timeout)
    if not r.ok:
        # Don't leak api-key into error messages / logs.
        body = (r.text or "")[:300]
        raise requests.HTTPError(
            f"HTTP {r.status_code} for resource_id={resource_id} "
            f"limit={limit} offset={offset}: {body}",
            response=r,
        )
    return r.json()


def iter_records(
    resource_id: str,
    *,
    page_size: int = DEFAULT_PAGE_SIZE,
    filters: dict[str, str] | None = None,
    sleep_s: float = 0.5,
):
    """Iterate every record in a data.gov.in resource via paginated GET."""
    offset = 0
    total = None
    while True:
        page = fetch_page(
            resource_id, limit=page_size, offset=offset, filters=filters
        )
        if total is None:
            total = int(page.get("total", 0))
        records = page.get("records", [])
        if not records:
            return
        yield from records
        offset += len(records)
        if total and offset >= total:
            return
        time.sleep(sleep_s)


def info(resource_id: str) -> dict[str, Any]:
    """Hit the resource with limit=1 to get title/total/field schema."""
    return fetch_page(resource_id, limit=1)


def _cmd_info(args: argparse.Namespace) -> None:
    page = info(args.resource_id)
    summary = {
        "title": page.get("title"),
        "description": (page.get("description") or "")[:300],
        "total": page.get("total"),
        "count_returned": page.get("count"),
        "field_count": len(page.get("field") or []),
        "fields": [
            f.get("id") for f in (page.get("field") or [])[:30]
        ],
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


def _cmd_fetch(args: argparse.Namespace) -> None:
    page = fetch_page(args.resource_id, limit=args.limit, offset=args.offset)
    print(json.dumps(page, indent=2, ensure_ascii=False)[:4000])


def _cmd_dump(args: argparse.Namespace) -> None:
    out_path = Path(args.out or f"data/raw/govin/{args.resource_id}.jsonl")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with out_path.open("w", encoding="utf-8") as f:
        for record in iter_records(args.resource_id, page_size=args.page_size):
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            n += 1
            if args.limit and n >= args.limit:
                break
    print(f"Dumped {n} records -> {out_path}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    p_info = sub.add_parser("info", help="resource title + total + field schema")
    p_info.add_argument("resource_id")
    p_info.set_defaults(func=_cmd_info)

    p_fetch = sub.add_parser("fetch", help="fetch one page (default 10)")
    p_fetch.add_argument("resource_id")
    p_fetch.add_argument("--limit", type=int, default=10)
    p_fetch.add_argument("--offset", type=int, default=0)
    p_fetch.set_defaults(func=_cmd_fetch)

    p_dump = sub.add_parser("dump", help="iterate full resource to JSONL")
    p_dump.add_argument("resource_id")
    p_dump.add_argument("--out", default=None)
    p_dump.add_argument("--limit", type=int, default=None)
    p_dump.add_argument("--page-size", type=int, default=DEFAULT_PAGE_SIZE)
    p_dump.set_defaults(func=_cmd_dump)

    args = p.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
