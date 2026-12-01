import unittest
from pathlib import Path

from recommender import TEDTalkRecommender


class RecommenderSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = TEDTalkRecommender()

    def test_engine_loads_dataset(self):
        self.assertGreater(len(self.engine.talks), 100)
        self.assertIn("combined_text", self.engine.talks.columns)

    def test_content_recommendations_exclude_seed(self):
        talk_id = str(self.engine.talks.iloc[0]["talkid"])
        results = self.engine.content_recommendations(talk_id, top_n=5)
        self.assertLessEqual(len(results), 5)
        self.assertNotIn(talk_id, results["talkid"].astype(str).tolist())

    def test_collaborative_recommendations_exclude_rated_talks(self):
        if not self.engine.user_ids:
            self.skipTest("No interaction dataset available")
        user_id = self.engine.user_ids[0]
        results = self.engine.collaborative_recommendations(user_id, top_n=5)
        seen = set(self.engine.user_item.loc[user_id].dropna().index.astype(str))
        self.assertTrue(set(results["talkid"].astype(str)).isdisjoint(seen))

    def test_hybrid_results_are_valid_talks(self):
        if not self.engine.user_ids:
            self.skipTest("No interaction dataset available")
        results = self.engine.hybrid_recommendations(
            user_id=self.engine.user_ids[0], top_n=5
        )
        valid_ids = set(self.engine.talks["talkid"].astype(str))
        self.assertTrue(set(results["talkid"].astype(str)).issubset(valid_ids))


if __name__ == "__main__":
    unittest.main()
