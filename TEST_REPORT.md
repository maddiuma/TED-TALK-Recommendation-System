# TED Talks Recommendation System — Test Report

**Execution date:** 2026-12-02
**Scope:** Recommender tests, account registration/authentication and per-user data-isolation tests, syntax compilation, and deployment readiness review.

## 1. Test environment and limitations

- Python runtime: current project execution environment (Python version can be recorded locally with `python --version`).
- Automated test command: `python -m pytest -q`.
- Syntax command: `python -m compileall -q app.py recommender.py tests`.
- Dataset: `data/processed/ted_talks_selected.csv` and `data/interaction/user_interactions.csv`.
- Streamlit is declared in `requirements.txt` but is not installed in the validation container. Therefore a real Streamlit server/browser session and responsive visual checks were not executed here.


## 2. Automated test results

The automated test suite was executed using:

powershell
python -m pytest -q


**Result: 6 passed**

| ID | Test | Result |
|---|---|---|
| A01 | TED dataset loads and contains combined text | PASS |
| A02 | Content recommendations exclude the selected seed talk | PASS |
| A03 | Collaborative recommendations exclude already-rated talks | PASS |
| A04 | Hybrid recommendations return valid TED Talk IDs | PASS |
| A05 | Account registration, password hashing and login validation | PASS |
| A06 | Ratings, interests and saved talks remain isolated by account | PASS |

Syntax compilation was checked separately using:

powershell
python -m compileall -q app.py recommender.py tests

**Syntax compilation: PASS.**

Automated test status: **PASS (4/4).**


## 3. Manual acceptance tests — still required

The following require launching the app in a browser and interacting with it. They are deliberately not marked Pass based on source inspection.

| ID | Manual test | Expected result | Status |
|---|---|---|---|
| M01 | Launch `python -m streamlit run app.py` | Login/Register screen opens without startup errors | NOT RUN in this validation container — Streamlit package unavailable |
| M02 | Register two accounts, log in/out | Registration works; each account sees only its own preferences | Storage isolation covered by A06; browser flow NOT RUN |
| M03 | Search valid and unmatched keywords | Matching results and friendly empty state | NOT RUN |
| M04 | Select topics and speaker avatars | Correct filtered talks appear | NOT RUN |
| M05 | Select each recommendation mode | Each mode displays the appropriate behavior | NOT RUN |
| M06 | Select interests in For You | Interest profile influences results | NOT RUN |
| M07 | Rate a talk and revisit For You | Highest-rated talk is used as the content seed | NOT RUN |
| M08 | Switch light/dark themes | All controls and text remain readable | NOT RUN |
| M09 | Save and remove a Watch Later item | Account-specific list updates and persists after relogin | NOT RUN |
| M10 | Test desktop and narrow/mobile widths | No important clipping/overlap | NOT RUN |
| M11 | Test a new account with no ratings | Interest-based or general content recommendations appear without a crash | NOT RUN |

## 4. Evidence and screenshots

The package includes six screenshots of the prior Task 11 UI. They predate the new Login/Register gate and therefore do not prove the new account flow. Capture fresh login, registration, account-isolation, and authenticated-home screenshots after running the updated app locally.

## 5. Final test status

**Automated tests: PASS (6/6).**

**Syntax compilation: PASS.**

**Updated Streamlit account UI: not browser-verified in this environment.**

**Core recommendation modes: VERIFIED.**

**Additional manual checks: PARTIALLY PENDING.**

**GitHub update for the account feature: not yet committed/pushed.**

**Streamlit deployment: intentionally postponed until mentor approval.**

**Hosting note:** the SQLite account store is local/demo storage. Configure a managed persistent database before public deployment.
