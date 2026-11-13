# Task 4 Findings Report — TED Talks Recommendation System

## Dataset review
- Source: `data/processed/ted_talks_cleaned.csv`
- Records: **4,609**
- Columns: **16**
- Required fields `title` and `combined_text`: available
- Usable records: **4,609**
- Empty combined-text records: **0**
- Duplicate rows: **0**
- Unique talk IDs: **4,609**

The `combined_text` field was already prepared in Task 3 from title, tags, description, and transcript. Task 4 reuses this field without repeating cleaning.

## TF-IDF vectorization
- Vectorizer: `TfidfVectorizer(stop_words="english")`
- TF-IDF matrix dimensions: **(4609, 78301)**
- Vocabulary size: **78,301 terms**

Interpretation:
- Each of the 4,609 rows represents one TED Talk.
- Each of the 78,301 columns represents a vocabulary term.
- Each matrix value is the TF-IDF weight of a term in a talk. A zero indicates that the term is absent from that document after preprocessing.
- The matrix is sparse because each talk contains only a small part of the full vocabulary.

## Similarity analysis and recommendations
Cosine similarity was calculated between a selected talk's TF-IDF vector and all talk vectors. The selected talk itself was excluded before sorting because its similarity with itself would be 1.0.

### Selected talk 1: “Do schools kill creativity?” — Sir Ken Robinson

| Rank | Recommended talk | Similarity |
|---:|---|---:|
| 1 | How to escape education's death valley | 0.3235 |
| 2 | Bring on the learning revolution! | 0.3041 |
| 3 | Our failing schools. Enough is enough! | 0.2646 |
| 4 | How I stopped the Taliban from shutting down my school | 0.2646 |
| 5 | How to run a company with almost no rules | 0.2606 |

Manual review: The leading recommendations are largely connected to education, learning, or schools. The fifth result is a weaker topical match, illustrating that term overlap can return an imperfect result.

### Selected talk 2: “Your body language may shape who you are” — Amy Cuddy

| Rank | Recommended talk | Similarity |
|---:|---|---:|
| 1 | How to understand power | 0.2565 |
| 2 | What new power looks like | 0.2506 |
| 3 | What does the future hold? 11 characters offer quirky answers | 0.2380 |
| 4 | Play! Experiment! Discover! | 0.2205 |
| 5 | How to run a company with almost no rules | 0.2196 |

Manual review: The first two recommendations have a broad connection to power and influence, but some lower-ranked items are not clearly about body language. This is a useful example of imperfect keyword-based matching.

### Selected talk 3: “The power of vulnerability” — Brené Brown

| Rank | Recommended talk | Similarity |
|---:|---|---:|
| 1 | Listening to shame | 0.4970 |
| 2 | Connected, but alone? | 0.2375 |
| 3 | How to find work you love | 0.2324 |
| 4 | What does the future hold? 11 characters offer quirky answers | 0.2311 |
| 5 | How changing your story can change your life | 0.2298 |

Manual review: “Listening to shame” is a particularly strong match because it shares the speaker and closely related subject matter. The remaining suggestions cover broader personal and social themes with varying relevance.

## Observations and limitations
1. TF-IDF can identify useful topical overlap, as seen in the education-related recommendations for “Do schools kill creativity?”.
2. Talks with closely related language and subject matter can receive high similarity scores; “Listening to shame” is a strong match for “The power of vulnerability”.
3. Word overlap does not guarantee semantic relevance. Some recommendations share broad terms but do not address the selected talk's exact subject.
4. TF-IDF may miss synonyms and related expressions when different words are used for similar ideas.
5. Missing, short, or noisy transcripts can weaken a talk's vector representation.
6. This content-based baseline does not learn individual preferences from clicks, likes, saves, or watch history.

A high cosine similarity score measures similarity in weighted text features. It does **not** guarantee that a user will like or watch the recommended talk.

## Conclusion
Task 4 converts the prepared TED Talk text into numerical TF-IDF vectors, compares talk vectors using cosine similarity, and ranks the five closest talks for three selected talks. This provides an initial content-based recommendation baseline for the next stage: more systematic recommendation evaluation and eventual Streamlit integration.
