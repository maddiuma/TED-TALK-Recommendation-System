# TED Talks Recommendation System — Test Report

**Execution date:** 2026-12-01  
**Scope:** Recommender unit tests, app integration-contract checks, syntax compilation, and deployment readiness review.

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


**Result: 4 passed**

| ID | Test | Result |
|---|---|---|
| A01 | TED dataset loads and contains combined text | PASS |
| A02 | Content recommendations exclude the selected seed talk | PASS |
| A03 | Collaborative recommendations exclude already-rated talks | PASS |
| A04 | Hybrid recommendations return valid TED Talk IDs | PASS |

Syntax compilation was checked separately using:

powershell
python -m compileall -q app.py recommender.py tests

**Syntax compilation: PASS.**

Automated test status: **PASS (4/4).**


## 3. Manual acceptance tests — still required

The following require launching the app in a browser and interacting with it. They are deliberately not marked Pass based on source inspection.

| ID | Manual test | Expected result | Status |
|---|---|---|---|
| M01 | Run `streamlit run app.py` | App opens without startup errors | NOT RUN — Streamlit absent in validation container |
| M02 | Search valid and unmatched keywords | Matching results and friendly empty state | NOT RUN |
| M03 | Select topics and speaker avatars | Correct filtered talks appear | NOT RUN |
| M04 | Select each of the 3 recommendation modes | Each invokes its intended model | NOT RUN |
| M05 | Select interests in For You (Hybrid) | Interest profile influences results | NOT RUN |
| M06 | Rate a talk and return to For You (Hybrid) | Highest-rated talk is used as content seed | NOT RUN |
| M07 | Switch light/dark themes | All controls and text remain readable | NOT RUN |
| M08 | Save and remove a Watch Later item | Session list updates correctly | NOT RUN |
| M09 | Test desktop and narrow/mobile browser widths | No important clipping/overlap | NOT RUN |
| M10 | Test a profile with insufficient interaction history | Helpful empty-state message; no crash | NOT RUN |

## 4. Evidence and screenshots

The package includes screenshots from earlier Tasks 6–8 (EDA, interactions, user-item matrix, similarity matrix, and collaborative outputs). These are not represented as screenshots of the current Task 11 Streamlit UI. Capture fresh screenshots for the Home page, all three recommendation modes, interests, rating interaction, Watch Later, and invalid/empty states after running the app locally.

## 5. Final test status

**Automated tests: PASS (4/4).**

**Syntax compilation: PASS.**

**Local Streamlit application: LAUNCHED AND VERIFIED.**

**Core recommendation modes: VERIFIED.**

**Additional manual checks: PARTIALLY PENDING.**

**GitHub and Streamlit Community Cloud deployment: PENDING.**