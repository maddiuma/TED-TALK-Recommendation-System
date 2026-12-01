# TED Talks Recommendation System

A Streamlit application for discovering TED Talks with content-based, user-based collaborative-filtering, and hybrid recommendations.

## Features

- Search TED Talks by title, speaker, description, and topic tags.
- Browse topics and speaker collections.
- Switch between light and dark themes.
- Select a demonstration user profile.
- Choose interests to personalize the **For You (Hybrid)** feed.
- Rate talks (1–5); the highest-rated talk in the current session becomes a content seed for hybrid recommendations.
- Compare three recommendation modes:
  1. **For You (Hybrid)** — combines content similarity with collaborative user preferences where interaction data is available.
  2. **Content Based** — recommends talks similar to a selected talk.
  3. **Collaborative** — recommends talks based on ratings from users with similar rating patterns.
- Save talks to a session-based Watch Later list.
- Open the original TED page when a valid TED URL is present.

## Project structure

```text
TED-TALK-Recommendation-System/
├── app.py
├── recommender.py
├── requirements.txt
├── requirements-dev.txt
├── README.md
├── TECHNICAL_DOCUMENTATION.md
├── TEST_REPORT.md
├── DEPLOYMENT_GUIDE.md
├── .streamlit/config.toml
├── data/
│   ├── processed/ted_talks_selected.csv
│   └── interaction/user_interactions.csv
├── notebooks/                 # Tasks 1–10
├── reports/                   # Task reports and evaluation outputs
├── screenshots/               # Streamlit application screenshots
└── tests/
```

The app prefers `data/processed/ted_talks_selected.csv`. If it is absent, the recommender falls back to `ted_talks_cleaned.csv`. The interaction file is `data/interaction/user_interactions.csv`.

## Requirements

- Python 3.10 or later (tested locally with Python 3.14)
- pip
- Windows, macOS, or Linux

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

**Note:** If the `.venv` folder already exists, skip the virtual environment creation command.

If PowerShell blocks activation, run this in the current terminal and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`). Stop the server with `Ctrl+C`.
## Run tests

```powershell
pip install -r requirements-dev.txt
python -m compileall -q app.py recommender.py tests
python -m pytest -q
```

The automated test suite verifies dataset loading, content-based recommendations, collaborative recommendations, and hybrid recommendation output. The latest verified result is 4 passed.

## Data and privacy notes

- The project contains 4,609 selected TED Talk records in the selected dataset.
- The interaction dataset contains simulated demonstration ratings. It is not real TED viewer activity. Collaborative and hybrid recommendations are academic demonstrations based on those simulated interactions.
- Ratings and Watch Later selections are stored only in the current Streamlit session. They are not permanent accounts and may reset when the session ends.
- The application does not require passwords or personal account information.
- Talk cards use generated gradient artwork; they are not official TED thumbnails.

## Deployment

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md). The app is structured for Streamlit Community Cloud, but publishing requires the project owner to connect GitHub and deploy from their account. Do not commit the optional raw or cleaned source CSVs if they exceed GitHub's individual-file size limit; the app's selected dataset is the runtime input by default. A deployment is complete only after a hosted build succeeds and the live acceptance checks pass.

## Current completion status

See [TEST_REPORT.md](TEST_REPORT.md) and [TASK11_12_COMPLETION_STATUS.md](TASK11_12_COMPLETION_STATUS.md) for verified automated results and remaining account/browser-dependent steps.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.