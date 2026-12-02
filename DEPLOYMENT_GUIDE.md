# Deployment Guide — Streamlit Community Cloud

## 1. Before publishing

1. Run the application locally and complete the manual acceptance tests in `TEST_REPORT.md`.
2. Run `python -m pytest -q` and resolve failures.
3. Confirm `app.py`, `recommender.py`, `requirements.txt`, `.streamlit/config.toml`, `data/processed/ted_talks_selected.csv`, and `data/interaction/user_interactions.csv` are included.
4. The app uses `ted_talks_selected.csv` by default. The optional raw and cleaned source CSVs are not required at runtime; do not commit an individual file larger than GitHub's file-size limit. Keep those large source files in approved storage or Git LFS if needed for the academic repository.
5. Do not commit `.venv/`, caches, credentials, secrets, `data/user_accounts.sqlite3`, or personal data.
6. The current account store is local SQLite for development/demo use. Before enabling public Streamlit Cloud deployment, migrate account records and preferences to a managed persistent database; local app files may be ephemeral and may not be shared consistently across app instances.
7. Confirm that you have permission to publish the TED dataset and its derived data.

## 2. Run locally (Windows PowerShell)

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

For tests:

```powershell
pip install -r requirements-dev.txt
python -m compileall -q app.py recommender.py tests
python -m pytest -q
```

## 3. Publish on Streamlit Community Cloud

1. Create or use a GitHub repository that you control.
2. Push the project source and the runtime files listed above to the selected branch.
3. Sign in to Streamlit Community Cloud using the GitHub account that can access the repository.
4. Create a new app and select the repository, branch, and `app.py` as the main file.
5. In advanced settings, select Python 3.11 if available.
6. Deploy and inspect the build logs. Resolve missing dependencies or missing data paths if shown.
7. Open the generated URL and repeat the manual acceptance tests in `TEST_REPORT.md` against the hosted app.
8. Add the verified public URL to `README.md` only after the hosted app builds and passes the live checks.

**Important:** Deployment cannot be completed from this working copy because it requires your GitHub/hosting account and an explicit publish action. No deployment URL is claimed in this package.

## 4. Privacy and data limitations

- Interaction ratings in the research CSV are simulated demonstration data, not actual TED viewer activity.
- Account passwords are stored as salted PBKDF2-HMAC-SHA256 hashes, not plaintext.
- The local SQLite database stores per-account ratings, interests, and Watch Later items. It must never be committed to Git.
- Before public hosting, move this database to a managed persistent database and configure credentials through the hosting provider's secrets facility. Do not collect unnecessary personal information.

## 5. Rollback

Keep a known-working Git commit before deployment changes. If a new build fails, redeploy the last known-working commit and review build logs before retrying.
