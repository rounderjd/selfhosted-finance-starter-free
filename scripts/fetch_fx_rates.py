#!/usr/bin/env python3
"""Fetch CAD/USD exchange rates from exchangerate.host and append to a CSV log."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import pathlib
import sys
from typing import Iterable

import urllib.request
import urllib.parse

API_URL = "https://api.exchangerate.host/latest"
DEFAULT_SYMBOLS = ("USD", "CAD")
OUTPUT_PATH = pathlib.Path("data/fx_rates.csv")


def fetch_rates(base: str, symbols: Iterable[str]) -> dict[str, float]:
    params = {
        "base": base,
        "symbols": ",".join(symbols),
    }
    url = f"{API_URL}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url) as response:  # nosec B310
        payload = response.read().decode("utf-8")
    data = json.loads(payload)
    if not data.get("success", True):
        raise RuntimeError(f"API returned error: {data}")
    return data["rates"]


def write_csv_row(timestamp: dt.datetime, base: str, rates: dict[str, float]) -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    is_new_file = not OUTPUT_PATH.exists()
    with OUTPUT_PATH.open("a", newline="") as handle:
        writer = csv.writer(handle)
        if is_new_file:
            writer.writerow(["timestamp", "base", "symbol", "rate"])
        for symbol, rate in sorted(rates.items()):
            writer.writerow([timestamp.isoformat(), base, symbol, f"{rate:.6f}"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="CAD", help="Base currency (default: CAD)")
    parser.add_argument(
        "--symbols",
        nargs="*",
        default=DEFAULT_SYMBOLS,
        help="Target currency codes (default: USD CAD)",
    )
    args = parser.parse_args(argv)

    timestamp = dt.datetime.utcnow().replace(microsecond=0)
    try:
        rates = fetch_rates(args.base.upper(), [s.upper() for s in args.symbols])
    except Exception as exc:  # pragma: no cover - CLI surface
        print(f"Error fetching FX rates: {exc}", file=sys.stderr)
        return 1

    write_csv_row(timestamp, args.base.upper(), rates)
    print(f"Logged {len(rates)} FX rates at {timestamp.isoformat()} UTC → {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI
    raise SystemExit(main())
