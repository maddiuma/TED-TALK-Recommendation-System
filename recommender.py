from __future__ import annotations

from pathlib import Path
from typing import Iterable
import re

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


PROJECT_ROOT = Path(__file__).resolve().parent
SELECTED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "ted_talks_selected.csv"
CLEANED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "ted_talks_cleaned.csv"
DEFAULT_DATA_PATH = SELECTED_DATA_PATH if SELECTED_DATA_PATH.exists() else CLEANED_DATA_PATH
DEFAULT_INTERACTIONS_PATH = PROJECT_ROOT / "data" / "interaction" / "user_interactions.csv"


def _find_column(frame: pd.DataFrame, candidates: Iterable[str]) -> str | None:
    lookup = {str(col).strip().lower(): col for col in frame.columns}
    for candidate in candidates:
        if candidate.lower() in lookup:
            return lookup[candidate.lower()]
    return None


class TEDTalkRecommender:
    """Reusable content, user-based CF, and hybrid TED Talk recommender.

    The app uses the project's selected content field (combined_text) and the
    existing Task 7 interaction data. The supplied interaction records are
    simulated, so collaborative/hybrid results are demonstrations, not actual
    viewer behaviour.
    """

    def __init__(
        self,
        talks_path: str | Path = DEFAULT_DATA_PATH,
        interactions_path: str | Path = DEFAULT_INTERACTIONS_PATH,
    ):
        self.talks_path = Path(talks_path)
        self.interactions_path = Path(interactions_path)
        if not self.talks_path.exists():
            raise FileNotFoundError(
                f"TED Talks dataset not found at {self.talks_path}. "
                "Keep data/processed/ted_talks_cleaned.csv in the project."
            )

        self.talks = pd.read_csv(self.talks_path, low_memory=False)
        id_col = _find_column(self.talks, ["talkid", "talk_id", "id"])
        title_col = _find_column(self.talks, ["title", "talk_title", "name"])
        text_col = _find_column(self.talks, ["combined_text"])
        if not all([id_col, title_col]):
            raise ValueError("TED dataset must contain talkid and title columns.")

        self.talks = self.talks.copy()
        self.talks["talkid"] = self.talks[id_col].astype(str)
        self.talks["title"] = self.talks[title_col].fillna("").astype(str).str.strip()
        if text_col is not None:
            self.talks["combined_text"] = self.talks[text_col].fillna("").astype(str)
        else:
            # The compact Task 6 dataset intentionally retains the selected
            # Title + Description + Tags features. Build the same text field
            # at runtime so the app can ship with a smaller deployment asset.
            self.talks["combined_text"] = (
                self.talks["title"] + " " + self.talks["description"].fillna("").astype(str)
                + " " + self.talks["tags"].fillna("").astype(str)
            )
        self.talks = self.talks[
            self.talks["title"].ne("") & self.talks["combined_text"].str.strip().ne("")
        ].drop_duplicates("talkid").reset_index(drop=True)

        for col in ["speaker", "description", "tags", "url", "event"]:
            if col not in self.talks:
                self.talks[col] = ""
            self.talks[col] = self.talks[col].fillna("").astype(str)

        if "duration" not in self.talks:
            self.talks["duration"] = np.nan
        if "views" not in self.talks:
            self.talks["views"] = np.nan

        self.vectorizer = TfidfVectorizer(stop_words="english", max_features=100_000)
        self.tfidf = self.vectorizer.fit_transform(self.talks["combined_text"])
        # Do not build an N x N dense similarity matrix at startup.
        # Similarity rows are calculated on demand; this saves substantial
        # memory and startup time for the full TED library.
        self.title_to_index = {
            title.casefold(): idx for idx, title in enumerate(self.talks["title"])
        }
        self.id_to_index = {tid: idx for idx, tid in enumerate(self.talks["talkid"])}

        self.interactions = self._load_interactions()
        self.user_item = pd.DataFrame()
        self.user_means = pd.Series(dtype=float)
        self.user_similarity = pd.DataFrame()
        if not self.interactions.empty:
            self.user_item = self.interactions.pivot_table(
                index="user_id", columns="talkid", values="rating", aggfunc="mean"
            )
            self.user_means = self.user_item.mean(axis=1)
            centered = self.user_item.sub(self.user_means, axis=0).fillna(0)
            sim = cosine_similarity(centered)
            self.user_similarity = pd.DataFrame(
                sim, index=centered.index, columns=centered.index
            )

    def _load_interactions(self) -> pd.DataFrame:
        if not self.interactions_path.exists():
            return pd.DataFrame(columns=["user_id", "talkid", "rating"])
        interactions = pd.read_csv(self.interactions_path)
        required = {"user_id", "talkid", "rating"}
        if not required.issubset(interactions.columns):
            return pd.DataFrame(columns=["user_id", "talkid", "rating"])
        interactions = interactions.copy()
        interactions["user_id"] = interactions["user_id"].astype(str)
        interactions["talkid"] = interactions["talkid"].astype(str)
        interactions["rating"] = pd.to_numeric(interactions["rating"], errors="coerce")
        interactions = interactions.dropna(subset=["rating"])
        valid_ids = set(self.talks["talkid"])
        interactions = interactions[interactions["talkid"].isin(valid_ids)]
        return interactions

    @property
    def user_ids(self) -> list[str]:
        return sorted(self.user_item.index.astype(str).tolist())

    def search(self, query: str, topics: list[str] | None = None, limit: int = 60) -> pd.DataFrame:
        frame = self.talks
        if query and query.strip():
            q = query.strip().casefold()
            mask = (
                frame["title"].str.casefold().str.contains(re.escape(q), na=False)
                | frame["speaker"].str.casefold().str.contains(re.escape(q), na=False)
                | frame["description"].str.casefold().str.contains(re.escape(q), na=False)
                | frame["tags"].str.casefold().str.contains(re.escape(q), na=False)
            )
            frame = frame[mask]
        if topics:
            topic_mask = frame["tags"].str.casefold().apply(
                lambda value: any(topic.casefold() in value for topic in topics)
            )
            frame = frame[topic_mask]
        return frame.head(limit).copy()

    def _content_scores(self, talk_index: int) -> np.ndarray:
        """Return one sparse-TF-IDF similarity row as a 1-D array."""
        return cosine_similarity(self.tfidf[talk_index], self.tfidf).ravel()

    def content_recommendations(self, talk_id: str, top_n: int = 5) -> pd.DataFrame:
        idx = self.id_to_index.get(str(talk_id))
        if idx is None:
            return pd.DataFrame()
        scores = self._content_scores(idx)
        order = np.argsort(scores)[::-1]
        order = [i for i in order if i != idx][:top_n]
        result = self.talks.iloc[order].copy()
        result["recommendation_score"] = scores[order]
        result["recommendation_reason"] = "Similar talk content"
        return result.reset_index(drop=True)

    def collaborative_recommendations(self, user_id: str, top_n: int = 5) -> pd.DataFrame:
        user_id = str(user_id)
        if user_id not in self.user_item.index:
            return pd.DataFrame()
        target = self.user_item.loc[user_id]
        seen = set(target[target.notna()].index.astype(str))
        similarities = self.user_similarity.loc[user_id].drop(index=user_id)
        neighbors = similarities[similarities > 0].sort_values(ascending=False)
        rows = []
        for talk_id in self.user_item.columns.astype(str):
            if talk_id in seen or talk_id not in self.id_to_index:
                continue
            ratings = self.user_item.loc[neighbors.index, talk_id].dropna()
            if ratings.empty:
                continue
            weights = neighbors.loc[ratings.index]
            denom = float(weights.sum())
            if denom <= 0:
                continue
            neighbor_means = self.user_means.loc[ratings.index]
            predicted = float(self.user_means.loc[user_id] +
                              ((ratings - neighbor_means) * weights).sum() / denom)
            rows.append((talk_id, float(np.clip(predicted, 1, 5)), denom))
        if not rows:
            return pd.DataFrame()
        scores = pd.DataFrame(rows, columns=["talkid", "recommendation_score", "similarity_weight_sum"])
        scores = scores.sort_values(
            ["recommendation_score", "similarity_weight_sum", "talkid"],
            ascending=[False, False, True]
        ).head(top_n)
        result = scores.merge(self.talks, on="talkid", how="inner")
        result["recommendation_reason"] = "Users with similar rating patterns"
        return result.reset_index(drop=True)

    def hybrid_recommendations(
        self, user_id: str | None = None, seed_talk_id: str | None = None,
        top_n: int = 6, content_weight: float = 0.2, collaborative_weight: float = 0.8,
        interests: list[str] | None = None,
    ) -> pd.DataFrame:
        """Combine content and collaborative signals, normalizing each candidate list."""
        content = pd.DataFrame()
        collaborative = pd.DataFrame()

        if seed_talk_id:
            content = self.content_recommendations(seed_talk_id, top_n=100)
        elif interests:
            # Score the complete talk library against the selected interest
            # terms. Searching for the combined phrase first can incorrectly
            # return zero rows when users select several separate topics.
            cleaned_interests = [str(item).strip() for item in interests if str(item).strip()]
            query = " ".join(cleaned_interests)
            if query:
                query_vec = self.vectorizer.transform([query])
                scores = cosine_similarity(query_vec, self.tfidf).ravel()
                order = np.argsort(scores)[::-1]
                order = [idx for idx in order if scores[idx] > 0][:100]
                if order:
                    content = self.talks.iloc[order].copy()
                    content["recommendation_score"] = scores[order]
                    content["recommendation_reason"] = "Matches your selected interests"
        elif user_id and user_id in self.user_item.index:
            # Build a content profile from the user's highest-rated talks.
            # This lets the default feed combine both model families.
            rated = self.user_item.loc[str(user_id)].dropna().sort_values(ascending=False)
            rated = rated.head(3)
            if not rated.empty:
                accumulated = {}
                for known_talk_id, rating in rated.items():
                    idx = self.id_to_index.get(str(known_talk_id))
                    if idx is None:
                        continue
                    similarities = self._content_scores(idx)
                    for candidate_idx, similarity in enumerate(similarities):
                        candidate_id = self.talks.iloc[candidate_idx]["talkid"]
                        if candidate_id == str(known_talk_id):
                            continue
                        accumulated[candidate_id] = accumulated.get(candidate_id, 0.0) + (
                            float(similarity) * max(float(rating), 0.1)
                        )
                seen_ids = set(self.user_item.loc[str(user_id)].dropna().index.astype(str))
                for known_talk_id in rated.index.astype(str):
                    accumulated.pop(known_talk_id, None)
                accumulated = {k: v for k, v in accumulated.items() if k not in seen_ids}
                if accumulated:
                    top_ids = sorted(accumulated, key=accumulated.get, reverse=True)[:100]
                    content = self.talks[self.talks["talkid"].isin(top_ids)].copy()
                    content["recommendation_score"] = content["talkid"].map(accumulated)
                    content = content.sort_values("recommendation_score", ascending=False)
                    content["recommendation_reason"] = "Related to talks you rated highly"

        if user_id and user_id in self.user_ids:
            collaborative = self.collaborative_recommendations(user_id, top_n=100)

        # No collaborative history: make the content route a useful first-run experience.
        if collaborative.empty:
            content_weight, collaborative_weight = 1.0, 0.0
        if content.empty:
            content_weight, collaborative_weight = 0.0, 1.0

        parts = []
        for frame, weight, source in [
            (content, content_weight, "content"),
            (collaborative, collaborative_weight, "collaborative"),
        ]:
            if frame.empty or weight <= 0:
                continue
            temp = frame.copy()
            values = pd.to_numeric(temp["recommendation_score"], errors="coerce").fillna(0)
            lo, hi = float(values.min()), float(values.max())
            temp[f"{source}_normalized"] = (values - lo) / (hi - lo) if hi > lo else 1.0
            temp[f"{source}_contribution"] = temp[f"{source}_normalized"] * weight
            parts.append(temp[["talkid", f"{source}_normalized", f"{source}_contribution"]])

        if not parts:
            return pd.DataFrame()

        combined = parts[0].copy()
        for part in parts[1:]:
            combined = combined.merge(part, on="talkid", how="outer")
        for col in ["content_contribution", "collaborative_contribution"]:
            if col not in combined:
                combined[col] = 0.0
        combined[["content_contribution", "collaborative_contribution"]] = combined[
            ["content_contribution", "collaborative_contribution"]
        ].fillna(0)
        combined["recommendation_score"] = (
            combined["content_contribution"] + combined["collaborative_contribution"]
        )
        combined = combined.sort_values("recommendation_score", ascending=False)
        if user_id and user_id in self.user_item.index:
            seen = set(self.user_item.loc[user_id].dropna().index.astype(str))
            combined = combined[~combined["talkid"].isin(seen)]
        if seed_talk_id:
            combined = combined[combined["talkid"].ne(str(seed_talk_id))]
        result = combined.merge(self.talks, on="talkid", how="inner").head(top_n).copy()
        result["recommendation_reason"] = np.where(
            result["collaborative_contribution"] > 0,
            "Content + similar-user preferences",
            "Related to your selected interests/talk"
        )
        return result.reset_index(drop=True)

    def get_talk(self, talk_id: str) -> pd.Series | None:
        idx = self.id_to_index.get(str(talk_id))
        return None if idx is None else self.talks.iloc[idx]
