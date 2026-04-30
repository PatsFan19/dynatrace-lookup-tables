# Dynatrace Lookup Table Uploader

Upload CSV files to [Dynatrace Lookup Tables](https://docs.dynatrace.com/docs/platform/grail/data-model/lookup-tables) (Grail) via the API — locally or automatically through GitHub Actions CI/CD.

---

## 📁 Repository Structure

```
dynatrace-lookup-tables/
├── sample-data/                  # CSV files → one file per lookup table
│   ├── application_mapping.csv
│   ├── host_classification.csv
│   ├── service_ownership.csv
│   └── error_code_mapping.csv
├── scripts/
│   ├── upload_lookup_table.py    # Main upload script
│   ├── validate_csvs.py          # Pre-upload validation
│   └── upload_all.sh             # Shell convenience wrapper
├── .github/
│   └── workflows/
│       └── upload.yml            # CI/CD: validate + upload on push to main
├── .env.example                  # Template for your credentials
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start (Local)

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/dynatrace-lookup-tables.git
cd dynatrace-lookup-tables
```

### 2. Set up Python environment

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure credentials

```bash
cp .env.example .env
```

Edit `.env` with your values:

```env
DT_ENV_URL=https://abc12345.live.dynatrace.com
DT_API_TOKEN=dt0c01.XXXX...YYYY
```

> ⚠️ **Never commit `.env` to git.** It is already listed in `.gitignore`.

### 4. Create your Dynatrace API token

1. In Dynatrace, go to **Settings → Access Tokens → Generate new token**
2. Give it a name (e.g., `lookup-table-uploader`)
3. Enable these scopes:
   - `bizevents.ingest`
   - `Davis data tables (read)` *(optional, for `--list`)*
4. Copy the token into your `.env`

---

## 📋 CSV File Format

Each CSV file becomes one lookup table. Rules:
- **First column** = primary key (must be unique per row)
- **Remaining columns** = attributes stored on each entry
- Header row is required
- No blank primary key values

**Example — `application_mapping.csv`:**

```csv
app_id,app_name,team_owner,environment,criticality,tier
APP-001,frontend-portal,platform-team,production,high,1
APP-002,payment-service,payments-team,production,critical,1
```

The table name in Dynatrace will match the filename (without `.csv`).

---

## 🛠 Usage

### Validate CSVs (recommended before uploading)

```bash
python scripts/validate_csvs.py
```

### Upload a single table

```bash
python scripts/upload_lookup_table.py \
  --file sample-data/application_mapping.csv \
  --table-name application_mapping
```

### Upload all tables

```bash
python scripts/upload_lookup_table.py --all

# Or use the shell wrapper:
bash scripts/upload_all.sh
```

### Dry run (preview without uploading)

```bash
python scripts/upload_lookup_table.py --all --dry-run
```

### List existing tables in Dynatrace

```bash
python scripts/upload_lookup_table.py --list
```

---

## 🤖 GitHub Actions CI/CD

The workflow in `.github/workflows/upload.yml` automatically:
1. **Validates** all CSVs on every push and pull request
2. **Uploads** all tables to Dynatrace when changes are pushed to `main`

### Set GitHub Secrets

1. Go to your repo on GitHub
2. **Settings → Secrets and variables → Actions → New repository secret**
3. Add two secrets:

| Secret Name    | Value                                         |
|----------------|-----------------------------------------------|
| `DT_ENV_URL`   | `https://abc12345.live.dynatrace.com`         |
| `DT_API_TOKEN` | `dt0c01.XXXX...YYYY`                          |

Once secrets are set, push to `main` to trigger an automatic upload.

---

## 🔍 Using Lookup Tables in Dynatrace

After uploading, reference your table in DQL (Dynatrace Query Language):

```dql
fetch bizevents
| lookup [fetch `dt.system.lookup_tables.application_mapping`], sourceField: app_id, lookupField: app_id
| fields timestamp, app_id, app_name, team_owner, criticality
```

Or in a Davis AI metric event:

```
lookup("application_mapping", app_id) -> team_owner
```

---

## ➕ Adding a New Lookup Table

1. Create a new CSV in `sample-data/` (e.g., `my_new_table.csv`)
2. Ensure the first column is the unique primary key
3. Run validation: `python scripts/validate_csvs.py`
4. Upload: `python scripts/upload_lookup_table.py --file sample-data/my_new_table.csv --table-name my_new_table`
5. Commit and push — GitHub Actions will re-upload automatically

---

## 🐛 Troubleshooting

| Error | Likely Cause | Fix |
|-------|-------------|-----|
| `401 Unauthorized` | Bad or expired API token | Regenerate token in Dynatrace |
| `403 Forbidden` | Token missing required scope | Add `bizevents.ingest` scope |
| `Connection refused` | Wrong `DT_ENV_URL` | Check URL format — no trailing slash |
| `CSV is empty` | Header-only file | Add at least one data row |
| `Duplicate key` | Repeated value in first column | Make primary key values unique |

---

## 📄 License

MIT — see [LICENSE](LICENSE) for details.
