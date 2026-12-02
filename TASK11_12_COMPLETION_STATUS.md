# Task 11–12 Completion Status

## Task 11 — Streamlit UI and model integration

| Mentor requirement | Status | Notes |
|---|---|---|
| Set up Streamlit application | Implemented in source | `app.py`; dependency declared in `requirements.txt` |
| Home page introducing the system | Implemented in source | TED Talks branding and recommendation feed |
| Select or search TED Talks | Implemented in source | Search field and content-based seed selector |
| Select interests or provide ratings | Implemented in source | Multi-interest selector; session talk ratings |
| Connect to hybrid model | Implemented | Signed-in account interests and highest-rated talk seed the content component; research collaborative data remains simulated |
| Display recommended talks and details | Implemented in source | Talk cards show title, speaker, tags, duration and watch link where available |
| Option for content or user-preference recommendations | Implemented in source | For You (Hybrid), Content Based, Collaborative |
| Handle invalid inputs/missing user information | Implemented and unit-tested at recommender/integration-contract level | Empty/unknown IDs and no-result states handled |
| Streamlit source code | Included | `app.py`, `recommender.py` |
| Working application screenshots | Partially available | Existing screenshots are Tasks 6–8; fresh Task 11 browser screenshots still need capture |
| requirements and setup instructions | Included | `requirements.txt`, `requirements-dev.txt`, `README.md` |

## Task 12 — Testing, documentation and deployment

| Mentor requirement | Status | Notes |
|---|---|---|
| Test with different users | Account-isolation automated test passes; browser verification pending | Register two accounts and verify private ratings, interests and Watch Later lists |
| Test valid and invalid inputs | Automated tests pass | Manual UI test cases listed in `TEST_REPORT.md` |
| Verify recommendation generation | Automated model tests pass | Content, CF, hybrid and interest route covered |
| Verify Streamlit/model integration | Source and syntax checks pass; browser verification pending | Streamlit is not installed in this validation environment |
| Fix errors/usability | Source updated | Hybrid menu label, interests and session rating personalization wired into feed |
| Prepare documentation | Complete | README and technical documentation updated |
| README setup/run instructions | Complete | Windows PowerShell and test commands included |
| Deploy using suitable platform | Prepared, not published | Streamlit Community Cloud steps supplied; owner account required |
| Final demonstration | Preparation complete; live demo pending | Capture current UI screenshots and demonstrate 3 modes after local launch |

## New account feature update (2026-12-02)

- Login and Register screens replace the public demo-user profile selector.
- Usernames are unique and passwords are stored as salted PBKDF2-HMAC-SHA256 hashes.
- Ratings, interests, and Watch Later items are persisted per account in local SQLite storage.
- The app no longer exposes the existing 12 simulated user profiles for visitors to select.
- Registered users' private ratings are not currently merged into the collaborative research matrix; the collaborative demonstration still uses the supplied simulated interactions.
- The local SQLite database is ignored by Git. Before public hosting, migrate to a managed persistent database.

## Verification summary

- `python -m compileall -q app.py recommender.py auth_store.py tests`: passed.
- `python -m pytest -q`: 6 passed (including registration/login and account-isolation tests).
- Updated Streamlit UI/browser flow: not executed in this validation environment because Streamlit is not installed here.
- GitHub update for this account feature: not yet pushed.
- Public deployment: intentionally postponed until mentor approval.

Do not describe the updated account UI as browser-verified until the login, registration, logout, and two-account isolation flows have been tested in the local Streamlit app.


## Research-profile account linking update (2026-12-02)

- Registration now optionally allows a person to link one unclaimed simulated research profile from `user_interactions.csv` to their private login account.
- The profile list is shown only during registration, not as a public profile-switching menu.
- The database enforces a unique link so a research profile cannot be claimed by multiple accounts.
- Collaborative recommendations use the research profile linked to the authenticated account. Accounts without a linked profile receive an explanatory cold-start message.
- New tests verify profile linking and duplicate-link rejection.
- Browser/UI verification remains necessary; do not claim the new account screens are visually tested until launched locally.
