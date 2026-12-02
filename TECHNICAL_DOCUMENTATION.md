# Technical Documentation — TED Talks Recommendation System

## 1. Overview

The project is a Streamlit-based TED Talks discovery application. It provides search, topic and speaker browsing, session-based saving and ratings, and three recommendation modes. The reusable recommendation engine is implemented in `recommender.py`.

## 2. Architecture

- `app.py`: Streamlit UI, navigation, theme, search, topic and speaker filters, account registration/login, interest selection, talk cards, account-specific ratings/saved list, and recommendation mode routing.
- `auth_store.py`: SQLite account registration/authentication, salted PBKDF2-HMAC-SHA256 password hashing, and per-account ratings/interests/Watch Later persistence.
- `recommender.py`: dataset preparation, TF-IDF vectorization, cosine similarity, interaction loading, user-item matrix, user similarity, content-based scoring, user-based collaborative scoring, and weighted hybrid ranking.
- `data/processed/ted_talks_selected.csv`: default runtime TED dataset.
- `data/interaction/user_interactions.csv`: optional user–talk rating records.

## 3. Recommendation methods

### Content-based filtering

The selected text features are transformed into TF-IDF vectors. Cosine similarity ranks talks similar to a selected seed talk. The selected talk is excluded from its own results.

### User-based collaborative filtering

Ratings are pivoted into a user–talk matrix. Mean-centred user rating vectors are compared using cosine similarity. Ratings from similar users are used to estimate scores for talks the target user has not rated.

### Hybrid recommendation

The hybrid method normalizes content and collaborative candidate scores, applies the configured weights, merges candidate IDs to avoid duplicates, excludes talks already rated by the selected demo user, and ranks the combined scores. If one signal is unavailable, the available signal is used rather than treating missing collaborative evidence as a valid score.

The Streamlit menu exposes:

- **For You (Hybrid):** uses the signed-in account's selected interests and highest-rated talk as a content profile. The app does not let a visitor choose another person's demo profile. The collaborative research mode still uses the supplied simulated interaction dataset; registered account ratings are private and are not currently merged into that research matrix.
- **Content Based:** requires a selected seed talk.
- **Collaborative:** uses the research user ID linked to the authenticated account. Accounts without a linked research profile see an explanatory message instead of being able to select another person's profile.

## 4. Accounts and personalization

- Visitors must register or log in before accessing the application. Usernames are unique (case-insensitive); passwords must be at least eight characters.
- Passwords are salted and hashed using PBKDF2-HMAC-SHA256; plaintext passwords are never stored.
- `auth_store.py` stores account records, ratings, selected interests, and saved talk IDs in SQLite. Each query is scoped to the authenticated username.
- Logging out clears the account-specific Streamlit session state. Logging into another account loads that account's own preferences.
- The highest-rated talk in the account becomes a content seed; saved interests also contribute to the For You feed.
- During registration, a user may optionally claim one unlinked `user_id` from the simulated interaction dataset. The database enforces one account per research profile, and the account owner must authenticate with their own password on subsequent visits.
- The account database is local/demo storage and is ignored by Git. For public multi-instance hosting, use a managed persistent database and appropriate deployment secrets; do not rely on an ephemeral app filesystem.

## 5. Data limitations

The interaction records are simulated project data. Collaborative and hybrid results demonstrate the algorithms and must not be represented as learned from real TED viewers. Recommendation coverage depends on overlap in the sparse user–talk matrix. New accounts start with an empty profile and receive content recommendations from selected interests or the TED library until they rate talks. New accounts without a linked research profile are not part of the collaborative research matrix. Accounts linked to one of the 12 simulated profiles receive collaborative recommendations from that profile’s existing ratings; new private ratings remain account-specific and are not automatically written into the research dataset.

## 6. Run and test

Install `requirements.txt`, run `streamlit run app.py`, and execute automated tests using `pip install -r requirements-dev.txt` followed by `python -m pytest -q`. See `README.md` and `TEST_REPORT.md`.
