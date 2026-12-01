# Technical Documentation — TED Talks Recommendation System

## 1. Overview

The project is a Streamlit-based TED Talks discovery application. It provides search, topic and speaker browsing, session-based saving and ratings, and three recommendation modes. The reusable recommendation engine is implemented in `recommender.py`.

## 2. Architecture

- `app.py`: Streamlit UI, navigation, theme, search, topic and speaker filters, user profile selector, interest selection, talk cards, session ratings/saved list, and recommendation mode routing.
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

- **For You (Hybrid):** uses the selected demo profile's interaction history; optional selected interests create a content profile, and a talk rated during the current session can be used as the content seed. The collaborative component is included when valid profile interaction data is available.
- **Content Based:** requires a selected seed talk.
- **Collaborative:** requires a selected demo user with sufficient neighbor rating data.

## 4. UI personalization and state

- Users can select multiple topic interests in the For You feed.
- A rating saved on a talk card is stored in `st.session_state.ratings`; the highest-rated session talk becomes the content seed for the next hybrid request.
- Demo profile ratings come from the interaction CSV.
- Saved talks and session ratings are temporary. No persistent user account or database is implemented.

## 5. Data limitations

The interaction records are simulated project data. Collaborative and hybrid results demonstrate the algorithms and must not be represented as learned from real TED viewers. Recommendation coverage depends on overlap in the sparse user–talk matrix. New users and talks can experience cold-start limitations.

## 6. Run and test

Install `requirements.txt`, run `streamlit run app.py`, and execute automated tests using `pip install -r requirements-dev.txt` followed by `python -m pytest -q`. See `README.md` and `TEST_REPORT.md`.
