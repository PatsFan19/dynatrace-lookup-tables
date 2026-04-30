#!/usr/bin/env python3
"""
validate_csvs.py – Validate CSV files before uploading to Dynatrace.
Checks for: header presence, empty files, duplicate keys, and blank required fields.

Usage:
    python scripts/validate_csvs.py                      # validate all in sample-data/
    python scripts/validate_csvs.py --file mydata.csv    # validate one file
"""

import argparse
import csv
import sys
from pathlib import Path

SAMPLE_DATA_DIR = Path(__file__).parent.parent / "sample-data"


def validate_csv(path: Path) -> list[str]:
    """Return a list of error strings. Empty list = valid."""
    errors = []

    with open(path, newline="", encoding="utf-8") as f:
        content = f.read().strip()

    if not content:
        return [f"{path.name}: File is empty"]

    reader = csv.DictReader(content.splitlines())
    fieldnames = reader.fieldnames or []

    if not fieldnames:
        return [f"{path.name}: No header row found"]

    primary_key = fieldnames[0]
    seen_keys = set()
    rows = list(reader)

    if not rows:
        errors.append(f"{path.name}: No data rows found (only a header)")

    for i, row in enumerate(rows, start=2):  # row 1 is header
        key_val = row.get(primary_key, "").strip()

        if not key_val:
            errors.append(f"{path.name}: Row {i} has an empty primary key ('{primary_key}')")

        if key_val in seen_keys:
            errors.append(f"{path.name}: Row {i} has duplicate key '{key_val}'")
        seen_keys.add(key_val)

        blank_fields = [k for k, v in row.items() if not v.strip()]
        if blank_fields:
            errors.append(f"{path.name}: Row {i} has blank fields: {blank_fields}")

    return errors


def main():
    parser = argparse.ArgumentParser(description="Validate CSV files for Dynatrace upload")
    parser.add_argument("--file", help="Validate a single CSV file")
    args = parser.parse_args()

    if args.file:
        paths = [Path(args.file)]
    else:
        paths = sorted(SAMPLE_DATA_DIR.glob("*.csv"))
        if not paths:
            print(f"No CSV files found in {SAMPLE_DATA_DIR}")
            sys.exit(1)

    all_errors = []
    for path in paths:
        errors = validate_csv(path)
        if errors:
            all_errors.extend(errors)
            for e in errors:
                print(f"[FAIL] {e}")
        else:
            rows_count = sum(1 for _ in open(path)) - 1  # minus header
            print(f"[OK]   {path.name} ({rows_count} rows)")

    print(f"\n{'─'*50}")
    if all_errors:
        print(f"Validation FAILED: {len(all_errors)} error(s) found.")
        sys.exit(1)
    else:
        print(f"All {len(paths)} file(s) passed validation. ✓")


if __name__ == "__main__":
    main()
