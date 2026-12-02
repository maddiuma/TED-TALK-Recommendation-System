# TED Talks Recommendation System

A Streamlit application for discovering TED Talks using content-based, user-based collaborative-filtering, and hybrid recommendations.

**Repository:** [GitHub â€“ TED Talks Recommendation System](https://github.com/maddiuma/TED-TALK-Recommendation-System)

## Features

- Search TED Talks by title, speaker, description, and topic tags.
- Browse talks by topic and explore speaker profiles.
- Follow and unfollow speakers from their profiles.
- View followed speakers and their talks in **Subscriptions**.
- Save talks to an account-specific **Library** and remove saved talks.
- View account-specific **History** of talks opened using the Watch action. History records the click/open action; it does not verify that the external TED video was played or completed.
- Switch between light and dark themes.
- Register a private account or log in with an existing username and password.
- Keep each account's ratings, interests, Library, and History separate.
- Choose interests to personalize the **For You (Hybrid)** feed.
- Rate talks (1â€“5); the highest-rated talk can be used as a content seed for hybrid recommendations.
- Compare three recommendation modes:
  1. **For You (Hybrid)** â€” combines content similarity with collaborative preferences where linked research-profile interaction data is available.
  2. **Content Based** â€” recommends talks similar to a selected talk.
  3. **Collaborative** â€” recommends talks using ratings from users with similar rating patterns.
- Open the original TED page when a valid TED URL is available.

## Project structure

```text
TED-TALK-Recommendation-System/
â”œâ”€â”€ app.py
â”œâ”€â”€ recommender.py
â”œâ”€â”€ auth_store.py
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ requirements-dev.txt
â”œâ”€â”€ README.md
â”œâ”€â”€ LICENSE
â”œâ”€â”€ TECHNICAL_DOCUMENTATION.md
â”œâ”€â”€ TEST_REPORT.md
â”œâ”€â”€ TASK11_12_COMPLETION_STATUS.md
â”œâ”€â”€ DEPLOYMENT_GUIDE.md
â”œâ”€â”€ .streamlit/
â”‚   â””â”€â”€ config.toml
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ raw/
â”‚   â”‚   â””â”€â”€ ted_talks.csv
â”‚   â”œâ”€â”€ processed/
â”‚   â”‚   â”œâ”€â”€ ted_talks_selected.csv
â”‚   â”‚   â””â”€â”€ ted_talks_cleaned.csv
â”‚   â””â”€â”€ interaction/
â”‚       â””â”€â”€ user_interactions.csv
â”œâ”€â”€ notebooks/                 # Analysis and recommendation tasks
â”œâ”€â”€ reports/                   # Task reports and evaluation outputs
â”œâ”€â”€ screenshots/               # Application and task evidence
â””â”€â”€ tests/
    â”œâ”€â”€ test_auth_store.py
    â””â”€â”€ test_recommender.py
```

Local account databases (`data/user_accounts.sqlite3` and `speaker_follows.db`) are created during app use and are excluded from Git. Do not commit local account databases.

The app prefers `data/processed/ted_talks_selected.csv`. If it is absent, the recommender can fall back to `data/processed/ted_talks_cleaned.csv`. The interaction file is `data/interaction/user_interactions.csv`.

## Application screenshots

The repository includes these current application screenshots:

- `screenshots/01_login.png`
- `screenshots/02_home_recommendations.png`
- `screenshots/03_explore_search.png`
- `screenshots/04_browse_topics.png`
- `screenshots/05_speaker_profile.png`
- `screenshots/06_subscriptions.png`
- `screenshots/07_library.png`
- `screenshots/09_recommendation_modes.png`

The current screenshot set does not include a dedicated History screenshot.

## Requirements

- Python 3.10 or later
- pip
- Windows, macOS, or Linux

The project has been used locally with Python 3.14.

## Run locally (Windows PowerShell)

Open PowerShell in the project root:

```powershell
# Create a virtual environment (only if it does not already exist)
py -3.14 -m venv .venv

# Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install project dependencies
python -m pip install -r requirements.txt

# Start the Streamlit application
python -m streamlit run app.py
```

If the `.venv` folder already exists, skip the virtual environment creation command.

If PowerShell blocks activation, run this in the current terminal and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`). Stop the server with `Ctrl+C`.

## Run tests

```powershell
python -m pip install -r requirements-dev.txt
python -m compileall -q app.py recommender.py auth_store.py tests
python -m pytest -q
```

See [TEST_REPORT.md](TEST_REPORT.md) for the recorded automated results and manual acceptance-test status. Re-run the commands above before relying on the results for a new release.

## Data and privacy notes

- The selected dataset contains 4,609 TED Talk records.
- The interaction dataset contains simulated demonstration ratings associated with up to 12 research profiles. It is not real TED viewer activity.
- The public registration flow does not offer a research-profile selector. The backend retains one-to-one research-profile linking support for the project's configured accounts; newly registered accounts are not offered a public profile-selection step.
- Usernames and PBKDF2-HMAC-SHA256 password hashes are stored in local SQLite storage; plaintext passwords are not stored.
- Ratings, interests, saved Library items, and History entries are stored per account. Speaker follows are stored separately in the local speaker-follows database.
- Local SQLite files are intended for local/demo use. Before public hosting, configure managed persistent storage so account data and preferences survive restarts and app instances.
- Talk cards use generated gradient artwork; these are not official TED thumbnails.

## Deployment

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md). The project includes preparation guidance for Streamlit Community Cloud, but it has not been published. Deployment is intentionally postponed until mentor approval. Before public deployment, configure managed persistent storage and complete hosted acceptance checks.

## Current completion and verification status

See [TEST_REPORT.md](TEST_REPORT.md) and [TASK11_12_COMPLETION_STATUS.md](TASK11_12_COMPLETION_STATUS.md) for the recorded test results, feature completion summary, and remaining checks.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
