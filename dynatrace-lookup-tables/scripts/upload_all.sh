#!/usr/bin/env bash
# upload_all.sh – convenience wrapper to upload all sample lookup tables
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"

# Activate virtual env if it exists
if [[ -d "$REPO_ROOT/.venv" ]]; then
  source "$REPO_ROOT/.venv/bin/activate"
fi

cd "$REPO_ROOT"

echo "=================================================="
echo "  Dynatrace Lookup Table Uploader"
echo "=================================================="

# Pass through any extra args (e.g. --dry-run)
python scripts/upload_lookup_table.py --all "$@"
