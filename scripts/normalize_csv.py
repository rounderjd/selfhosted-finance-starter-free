#!/usr/bin/env python3
"""Normalize institution-specific CSV exports into a common schema.

Usage example:
  ./scripts/normalize_csv.py --input raw.csv --mapping mappings/td_canada.json --output normalized.csv

The mapping file is JSON with keys:
  {
    "date": "Transaction Date",
    "description": "Description",
    "amount": "Amount",
    "type": "Debit/Credit",
    "currency": "Currency",
    "account": "Account Number",
    "debit_indicator": "D/C"  # optional, used when amount sign needs flipping
  }
"""

from __future__ import annotations

import argparse
import csv
import json
import pathlib
from typing import Any

NORMALIZED_HEADER = [
    "date",
    "description",
    "amount",
    "currency",
    "account",
    "type",
]


def load_mapping(path: pathlib.Path) -> dict[str, str]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def normalize_row(row: dict[str, Any], mapping: dict[str, str]) -> dict[str, str]:
    normalized: dict[str, str] = {}
    for key in NORMALIZED_HEADER:
        source_key = mapping.get(key)
        if source_key is None:
            raise KeyError(f"Missing '{key}' in mapping file")
        normalized[key] = row.get(source_key, "").strip()

    # Apply optional debit/credit logic.
    debit_field = mapping.get("debit_indicator")
    if debit_field:
        flag = row.get(debit_field, "").strip().upper()
        if flag in {"D", "DEBIT", "WITHDRAWAL"}:
            normalized["amount"] = f"-{normalized['amount'].lstrip('+')}"
    elif mapping.get("amount_is_credit"):
        normalized["amount"] = f"-{normalized['amount'].lstrip('+')}"

    return normalized


def normalize_csv(input_path: pathlib.Path, mapping_path: pathlib.Path, output_path: pathlib.Path) -> None:
    mapping = load_mapping(mapping_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with input_path.open("r", encoding="utf-8-sig", newline="") as infile, output_path.open(
        "w", encoding="utf-8", newline=""
    ) as outfile:
        reader = csv.DictReader(infile)
        writer = csv.DictWriter(outfile, fieldnames=NORMALIZED_HEADER)
        writer.writeheader()
        for row in reader:
            normalized = normalize_row(row, mapping)
            writer.writerow(normalized)


def main() -> int:
    parser = argparse.ArgumentParser(description="Normalize bank CSV exports")
    parser.add_argument("--input", required=True, help="Input CSV file from bank")
    parser.add_argument("--mapping", required=True, help="JSON mapping file")
    parser.add_argument("--output", required=True, help="Destination normalized CSV")
    args = parser.parse_args()

    normalize_csv(pathlib.Path(args.input), pathlib.Path(args.mapping), pathlib.Path(args.output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
