# How to Publish This Repo to Your Personal GitHub

Follow these steps from your terminal to create and push this repository to GitHub.

---

## Prerequisites

- [Git](https://git-scm.com/downloads) installed
- [GitHub account](https://github.com) — log in before starting
- [GitHub CLI](https://cli.github.com/) (optional but recommended)

---

## Step 1 — Create a New GitHub Repository

### Option A: Via GitHub website (no CLI needed)
1. Go to https://github.com/new
2. Fill in:
   - **Repository name**: `dynatrace-lookup-tables`
   - **Description**: `Upload CSV data to Dynatrace Grail Lookup Tables via API`
   - **Visibility**: Public or Private (your choice)
3. ❌ Do NOT check "Add a README file" (you already have one)
4. Click **Create repository**
5. Copy the SSH or HTTPS URL shown — you'll need it in Step 3

### Option B: Via GitHub CLI
```bash
gh repo create dynatrace-lookup-tables \
  --description "Upload CSV data to Dynatrace Grail Lookup Tables via API" \
  --public \
  --source . \
  --remote origin \
  --push
```
If you use Option B, skip Steps 2–4.

---

## Step 2 — Initialize a Local Git Repository

Open your terminal in the `dynatrace-lookup-tables/` folder:

```bash
cd dynatrace-lookup-tables

git init
git add .
git commit -m "Initial commit: Dynatrace lookup table uploader"
```

---

## Step 3 — Connect to GitHub and Push

Replace `YOUR_USERNAME` with your GitHub username:

```bash
# Using HTTPS (recommended for most users):
git remote add origin https://github.com/YOUR_USERNAME/dynatrace-lookup-tables.git

# OR using SSH (if you have SSH keys configured):
git remote add origin git@github.com:YOUR_USERNAME/dynatrace-lookup-tables.git
```

Then push:

```bash
git branch -M main
git push -u origin main
```

---

## Step 4 — Add GitHub Secrets for CI/CD

So the GitHub Actions workflow can upload to Dynatrace automatically:

1. Go to your repo: `https://github.com/YOUR_USERNAME/dynatrace-lookup-tables`
2. Click **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret** and add:

| Name           | Value                                         |
|----------------|-----------------------------------------------|
| `DT_ENV_URL`   | `https://abc12345.live.dynatrace.com`         |
| `DT_API_TOKEN` | Your Dynatrace API token                      |

---

## Step 5 — Verify Everything Works

1. Go to your repo on GitHub
2. Click the **Actions** tab
3. You should see the **"Validate & Upload Lookup Tables"** workflow
4. It runs automatically when you push to `main`

To trigger it manually:
- Click the workflow → **Run workflow** button

---

## Step 6 — Future Updates

Any time you edit a CSV or add a new one:

```bash
git add sample-data/
git commit -m "Update lookup table data"
git push
```

GitHub Actions will automatically validate and upload your changes to Dynatrace.

---

## Troubleshooting Git

### "Authentication failed" when pushing
- Use a [Personal Access Token](https://github.com/settings/tokens) instead of your password
- Or set up [SSH keys](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)

### "Remote origin already exists"
```bash
git remote set-url origin https://github.com/YOUR_USERNAME/dynatrace-lookup-tables.git
```

### Check your remote is set correctly
```bash
git remote -v
```
