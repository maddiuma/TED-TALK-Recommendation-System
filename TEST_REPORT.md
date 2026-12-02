# TED Talks Recommendation System â€” Test Report

**Report date:** 2026-12-02
**Repository branch:** `uma`
**Latest confirmed pushed commit:** `8db693e`
**Scope:** Recommendation logic, account registration/authentication, per-account data isolation, syntax compilation, application feature checks, and deployment readiness.

## 1. Test environment and limitations

- Local development environment: Windows PowerShell with the project virtual environment (`.venv`).
- Python version previously reported for the project environment: Python 3.14.6.
- Automated test command: `python -m pytest -q`.
- Syntax command: `python -m compileall -q app.py recommender.py auth_store.py tests`.
- Main dataset: `data/processed/ted_talks_selected.csv`.
- Interaction dataset: `data/interaction/user_interactions.csv`.
- The results below reflect the latest test results recorded during project work. The documentation update itself does not constitute a fresh test execution.

## 2. Automated test results

The recorded automated test run reported:

```powershell
python -m pytest -q
```

**Recorded result: 6 passed.**

Coverage represented in the test suite includes:

- TED dataset loading and preparation of combined text.
- Content-based recommendation behavior, including exclusion of the selected seed talk.
- Collaborative recommendation behavior, including exclusion of already-rated talks.
- Hybrid recommendation output.
- Account registration, password hashing, login validation, and duplicate-username rejection.
- Per-account isolation of ratings, saved items, and interests.
- One-to-one research-profile linking and duplicate-link rejection.

The account test file includes a test for linking a dataset profile once. The public registration interface no longer exposes a profile-selection control; the backend linking capability and its test are separate from that UI behavior.

**Important count note:** The recorded pytest output says `6 passed`. Do not interpret the coverage bullets above as seven separate tests. Re-run pytest to confirm the current count if code has changed since that recorded run.

Syntax compilation was previously recorded as successful using:

```powershell
python -m compileall -q app.py recommender.py auth_store.py tests
```

**Recorded syntax result: PASS.**

## 3. Application feature checks

The following feature areas were exercised during the local project walkthrough:

| ID | Feature area | Recorded status |
|---|---|---|
| F01 | Login and registration flow | Checked during local feature testing |
| F02 | Search and Explore | Checked during local feature testing |
| F03 | Topic browsing | Checked during local feature testing |
| F04 | Recommendation modes: Hybrid, Content Based, Collaborative | Checked during local feature testing |
| F05 | Interest and rating-based personalization | Checked during local feature testing |
| F06 | Speaker profile and Follow/Unfollow | Checked during local feature testing |
| F07 | Subscriptions and followed-speaker talks | Checked during local feature testing |
| F08 | Library save/remove behavior | Checked during local feature testing |
| F09 | History records Watch/open clicks | Checked during local feature testing |
| F10 | Light/dark theme | Checked during local feature testing |

These feature checks are based on the project walkthrough history; they are not a substitute for a fresh, reproducible test run. A final clean-startup check and a dedicated responsive-width check should be confirmed before release.

## 4. Screenshot evidence

The current repository contains these application screenshots:

- `screenshots/01_login.png`
- `screenshots/02_home_recommendations.png`
- `screenshots/03_explore_search.png`
- `screenshots/04_browse_topics.png`
- `screenshots/05_speaker_profile.png`
- `screenshots/06_subscriptions.png`
- `screenshots/07_library.png`
- `screenshots/09_recommendation_modes.png`

The current set does not include a dedicated History screenshot. Older task/evaluation screenshots are also present in the screenshots folder. Screenshots provide UI evidence but do not independently prove backend behavior or successful video playback.

## 5. Known limitations and pending checks

| ID | Check | Status / note |
|---|---|---|
| P01 | Fresh clean-startup verification | Confirm once more from the current committed working tree |
| P02 | Responsive desktop and narrow/mobile layout | Not confirmed by the evidence reviewed for this report |
| P03 | Hosted Streamlit build and live acceptance tests | Pending; deployment has not been performed |
| P04 | Persistent account storage for public hosting | Pending; local SQLite is currently used |
| P05 | History playback confirmation | Not supported; History records the Watch/open click, not actual playback or completion |

## 6. Repository and deployment status

- The project changes were committed on branch `uma`.
- Latest confirmed pushed commit: `8db693e` (`Update TED Talks recommendation system and screenshots`).
- The working tree was reported clean after the push.
- Streamlit deployment is intentionally postponed until mentor approval.
- Before public deployment, replace local SQLite persistence with a managed persistent database and complete hosted acceptance testing.

## 7. Final status

- **Recorded automated tests:** 6 passed.
- **Recorded syntax compilation:** PASS.
- **Application feature checks:** Exercised during the local walkthrough; see Section 3.
- **Fresh clean-startup and responsive-layout checks:** Require final confirmation.
- **GitHub update:** Committed and pushed to `origin/uma` at `8db693e`.
- **Public deployment:** Not performed; awaiting mentor approval.
