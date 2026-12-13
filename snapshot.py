#!/usr/bin/env python3
"""Daily Deribit options-chain snapshot (standalone, stdlib-only, no keys).

Fetches the full quoted IV surface (mark_iv, mark_price, bid/ask) for BTC,
ETH, and every USDC-margined alt (SOL/XRP/TRX/HYPE/AVAX), and writes ONE
gzipped JSON file per day. Designed to run from a GitHub Actions cron; a
schedule commit stores it in git so history accrues for free.

Run:  python3 snapshot.py [outdir]      (default: snapshots/)
"""

from __future__ import annotations

import gzip
import json
import os
import sys
import time
import urllib.request
from datetime import UTC, datetime

UA = {"User-Agent": "wing-vol-recorder/1.0"}
INDEX = "https://www.deribit.com/api/v2/public/get_index_price?index_name={sym}"
BOOK = "https://www.deribit.com/api/v2/public/get_book_summary_by_currency?currency={cur}&kind=option"

# name, currency param  (USDC lists every linear alt chain in one call)
CHAINS = (("BTC", "BTC"), ("ETH", "ETH"), ("USDC", "USDC"))
SPOTS = ("btc_usd", "eth_usd", "sol_usd")


def get_json(url: str, retries: int = 3) -> dict:
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(2.0 * (i + 1))
    raise RuntimeError(f"get_json {url}: {last}")


def main() -> None:
    outdir = sys.argv[1] if len(sys.argv) > 1 else "snapshots"
    os.makedirs(outdir, exist_ok=True)
    ts = datetime.now(UTC)

    spot = {}
    for sym in SPOTS:
        try:
            spot[sym] = float(get_json(INDEX.format(sym=sym))["result"]["index_price"])
        except Exception:
            spot[sym] = None

    chains = {}
    for name, cur in CHAINS:
        try:
            chains[name] = get_json(BOOK.format(cur=cur))["result"]
        except Exception:
            chains[name] = []

    payload = {"ts": int(ts.timestamp()), "spot": spot, "chains": chains}
    path = os.path.join(outdir, f"{ts.strftime('%Y-%m-%d')}.json.gz")
    with open(path, "wb") as fh:
        fh.write(gzip.compress(json.dumps(payload).encode()))
    n = sum(len(chains[c]) for c in chains)
    print(f"wrote {path} ({n} instruments)")


if __name__ == "__main__":
    main()
