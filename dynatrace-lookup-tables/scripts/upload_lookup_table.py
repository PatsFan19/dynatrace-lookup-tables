#!/usr/bin/env python3
"""
Dynatrace Lookup Table Uploader
Uploads CSV files to Dynatrace as lookup tables via the Grail Business Events API.

Usage:
    python upload_lookup_table.py --file sample-data/application_mapping.csv --table-name application_mapping
    python upload_lookup_table.py --file sample-data/host_classification.csv --table-name host_classification
    python upload_lookup_table.py --all   # Upload all CSVs in sample-data/

Requirements:
    pip install requests python-dotenv
"""

import argparse
import csv
import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

# ── Configuration ────────────────────────────────────────────────────────────
DT_ENV_URL = os.getenv("DT_ENV_URL")          # e.g. https://abc12345.live.dynatrace.com
DT_API_TOKEN = os.getenv("DT_API_TOKEN")       # Needs: bizevents.ingest, Davis data tables scopes

LOOKUP_TABLE_API = "{env}/api/v2/bizevents/lookup-tables/{table_name}"
HEADERS = {
    "Authorization": f"Api-Token {DT_API_TOKEN}",
    "Content-Type": "application/json",
}

SAMPLE_DATA_DIR = Path(__file__).parent / "sample-data"

# ── Helpers ──────────────────────────────────────────────────────────────────

def validate_env():
    """Ensure required environment variables are set."""
    missing = [v for v in ["DT_ENV_URL", "DT_API_TOKEN"] if not os.getenv(v)]
    if missing:
        print(f"[ERROR] Missing environment variables: {', '.join(missing)}")
        print("  Copy .env.example to .env and fill in your values.")
        sys.exit(1)


def csv_to_lookup_payload(csv_path: Path) -> dict:
    """
    Convert a CSV file into the Dynatrace lookup table payload format.

    The first column in the CSV is treated as the primary key.
    All other columns become attributes.
    """
    rows = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        if not fieldnames:
            raise ValueError(f"CSV file is empty or has no header: {csv_path}")

        primary_key = fieldnames[0]

        for row in reader:
            entry = {
                "key": row[primary_key],
                "attributes": {k: v for k, v in row.items() if k != primary_key},
            }
            rows.append(entry)

    return {
        "primaryKey": primary_key,
        "entries": rows,
    }


def upload_table(table_name: str, payload: dict, dry_run: bool = False) -> bool:
    """Upload a lookup table to Dynatrace. Returns True on success."""
    url = LOOKUP_TABLE_API.format(env=DT_ENV_URL.rstrip("/"), table_name=table_name)

    print(f"\n[INFO] Table  : {table_name}")
    print(f"[INFO] Entries: {len(payload['entries'])}")
    print(f"[INFO] Key    : {payload['primaryKey']}")

    if dry_run:
        print("[DRY-RUN] Would POST to:", url)
        print("[DRY-RUN] Payload preview (first 2 entries):")
        preview = {**payload, "entries": payload["entries"][:2]}
        print(json.dumps(preview, indent=2))
        return True

    try:
        response = requests.put(url, headers=HEADERS, json=payload, timeout=30)
        response.raise_for_status()
        print(f"[OK] Successfully uploaded '{table_name}' ({response.status_code})")
        return True
    except requests.exceptions.HTTPError as e:
        print(f"[ERROR] HTTP {response.status_code}: {response.text}")
        return False
    except requests.exceptions.ConnectionError:
        print(f"[ERROR] Could not connect to {DT_ENV_URL}. Check DT_ENV_URL in .env")
        return False
    except requests.exceptions.Timeout:
        print("[ERROR] Request timed out after 30 seconds.")
        return False


def list_lookup_tables() -> None:
    """Print all existing lookup tables in the Dynatrace environment."""
    url = f"{DT_ENV_URL.rstrip('/')}/api/v2/bizevents/lookup-tables"
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        tables = response.json().get("lookupTables", [])
        if tables:
            print("\n[INFO] Existing lookup tables:")
            for t in tables:
                print(f"  - {t.get('name')} ({t.get('entryCount', '?')} entries)")
        else:
            print("[INFO] No lookup tables found in this environment.")
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Failed to list tables: {e}")


# ── CLI ───────────────────────────────────────────────────────────────────────

def parse_args():
    parser = argparse.ArgumentParser(
        description="Upload CSV files to Dynatrace Lookup Tables",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Upload a single table
  python upload_lookup_table.py --file sample-data/application_mapping.csv --table-name application_mapping

  # Upload all CSVs in sample-data/
  python upload_lookup_table.py --all

  # Dry run (preview without uploading)
  python upload_lookup_table.py --all --dry-run

  # List existing tables
  python upload_lookup_table.py --list
        """,
    )
    parser.add_argument("--file", help="Path to a single CSV file to upload")
    parser.add_argument("--table-name", help="Name for the lookup table (required with --file)")
    parser.add_argument("--all", action="store_true", help="Upload all CSVs in sample-data/")
    parser.add_argument("--list", action="store_true", help="List existing lookup tables")
    parser.add_argument("--dry-run", action="store_true", help="Preview without uploading")
    return parser.parse_args()


def main():
    args = parse_args()
    validate_env()

    if args.list:
        list_lookup_tables()
        return

    results = []

    if args.all:
        csv_files = sorted(SAMPLE_DATA_DIR.glob("*.csv"))
        if not csv_files:
            print(f"[ERROR] No CSV files found in {SAMPLE_DATA_DIR}")
            sys.exit(1)
        for csv_path in csv_files:
            table_name = csv_path.stem  # filename without extension
            payload = csv_to_lookup_payload(csv_path)
            success = upload_table(table_name, payload, dry_run=args.dry_run)
            results.append((table_name, success))

    elif args.file:
        if not args.table_name:
            print("[ERROR] --table-name is required when using --file")
            sys.exit(1)
        csv_path = Path(args.file)
        if not csv_path.exists():
            print(f"[ERROR] File not found: {csv_path}")
            sys.exit(1)
        payload = csv_to_lookup_payload(csv_path)
        success = upload_table(args.table_name, payload, dry_run=args.dry_run)
        results.append((args.table_name, success))

    else:
        print("[ERROR] Provide --file, --all, or --list")
        sys.exit(1)

    # Summary
    if results:
        print("\n── Summary " + "─" * 40)
        for name, ok in results:
            status = "✓ OK   " if ok else "✗ FAILED"
            print(f"  {status}  {name}")
        failed = sum(1 for _, ok in results if not ok)
        if failed:
            sys.exit(1)


if __name__ == "__main__":
    main()
