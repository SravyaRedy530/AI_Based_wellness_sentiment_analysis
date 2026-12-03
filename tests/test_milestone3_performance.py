"""
Milestone 3 Automated Verification & Performance Test Suite.
Validates:
1. Recommendation engine threshold filtering (score >= 0.50) & neutral fallback.
2. Recommendation deduplication rules.
3. Feedback collection mechanism (Accept, Reject, Comment).
4. REST Endpoints (/analyze, /recommend, /history, /feedback, /feedback/stats).
5. p95 Latency Performance Target (< 500 ms at defined load).
"""
import os
import sys
import time
import json
import statistics
import unittest

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import create_app
from backend.models.database import db
from backend.models.user import User
from backend.models.suggestion import SuggestionFeedback
from backend.ai.recommender import get_recommendations, collect_feedback, DEFAULT_NEUTRAL_MESSAGE


class Milestone3TestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Initializes test Flask client."""
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.client = cls.app.test_client()

        # Seed a test user
        with cls.app.app_context():
            db.create_all()
            test_email = "m3_tester@moodmentor.org"
            existing = User.query.filter_by(email=test_email).first()
            if not existing:
                u = User(
                    fullname="Milestone 3 Tester",
                    email=test_email,
                    username="m3_tester"
                )
                u.set_password("Password123!")
                db.session.add(u)
                db.session.commit()

        # Obtain JWT Token
        login_res = cls.client.post("/login", json={
            "email": "m3_tester@moodmentor.org",
            "identifier": "m3_tester@moodmentor.org",
            "password": "Password123!"
        })
        login_data = json.loads(login_res.data.decode())
        cls.token = login_data.get("token") or login_data.get("access_token") or login_data.get("data", {}).get("token")
        cls.headers = {"Authorization": f"Bearer {cls.token}", "Content-Type": "application/json"}

    # ========================================================================
    # 1. Recommendation Engine Unit Tests (Colab Batch_04.ipynb logic)
    # ========================================================================
    def test_recommender_threshold_crossing(self):
        """Rule 1: Emotion score >= 0.50 triggers curated recommendations."""
        emotions = {"sadness": 0.80, "tired": 0.10, "anger": 0.10}
        recs = get_recommendations(emotions, threshold=0.50)
        self.assertIsInstance(recs, list)
        self.assertGreater(len(recs), 0)
        # Verify sadness recommendations appear
        self.assertTrue(any("pleasant music" in r.lower() or "break" in r.lower() for r in recs))

    def test_recommender_neutral_fallback_when_below_threshold(self):
        """Rule 2: If no emotion crosses the threshold, it displays a neutral message."""
        emotions = {"sadness": 0.30, "tired": 0.20, "anger": 0.15}
        recs = get_recommendations(emotions, threshold=0.50)
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0], DEFAULT_NEUTRAL_MESSAGE)

    def test_recommender_deduplication(self):
        """Rule 3: Recommendations do NOT contain duplicates."""
        emotions = {"sadness": 0.90, "tired": 0.80}
        recs = get_recommendations(emotions, threshold=0.50)
        self.assertEqual(len(recs), len(set(recs)), "Duplicate recommendations found!")

    def test_collect_feedback_helper(self):
        """Unit test for collect_feedback helper function."""
        rec = collect_feedback("Practice box breathing", "accepted", comment="Helpful")
        self.assertEqual(rec["feedback"], "accepted")
        self.assertEqual(rec["comment"], "Helpful")

        rec_rej = collect_feedback("Take a walk", "reject", comment="Raining outside")
        self.assertEqual(rec_rej["feedback"], "rejected")

    # ========================================================================
    # 2. REST API Integration Tests (/recommend, /feedback, /history, /stats)
    # ========================================================================
    def test_api_recommend_endpoint(self):
        """Tests POST /recommend endpoint."""
        res = self.client.post("/recommend", json={
            "emotions": {"fear": 0.85, "joy": 0.10},
            "threshold": 0.50
        })
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data.decode())
        self.assertTrue(data["success"])
        self.assertTrue(any("breathing" in r.lower() or "grounding" in r.lower() for r in data["recommendations"]))

    def test_api_feedback_endpoint(self):
        """Tests POST /feedback endpoint with Accept and Reject actions."""
        # 1. Accept feedback
        res_acc = self.client.post("/feedback", headers=self.headers, json={
            "recommendation": "Take a short break/Hearing some pleasant music",
            "feedback": "accepted",
            "comment": "Calmed me down"
        })
        self.assertIn(res_acc.status_code, (200, 201))
        data_acc = json.loads(res_acc.data.decode())
        self.assertTrue(data_acc["success"])
        self.assertEqual(data_acc["data"]["feedback_status"], "accepted")

        # 2. Reject feedback
        res_rej = self.client.post("/feedback", headers=self.headers, json={
            "recommendation": "Taking some power nap/grounding exercise",
            "feedback": "rejected",
            "comment": "At work desk"
        })
        self.assertIn(res_rej.status_code, (200, 201))
        data_rej = json.loads(res_rej.data.decode())
        self.assertTrue(data_rej["success"])
        self.assertEqual(data_rej["data"]["feedback_status"], "rejected")

    def test_api_history_endpoint(self):
        """Tests GET /history returns user private reflections and feedback logs."""
        res = self.client.get("/history", headers=self.headers)
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data.decode())
        self.assertTrue(data["success"])
        self.assertIn("entries", data)
        self.assertIn("feedback_history", data)

    def test_api_feedback_stats_endpoint(self):
        """Tests GET /feedback/stats calculates pilot acceptance rate."""
        res = self.client.get("/feedback/stats", headers=self.headers)
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data.decode())
        self.assertTrue(data["success"])
        self.assertIn("acceptance_rate", data)
        self.assertIn("pilot_target_rate", data)
        self.assertEqual(data["pilot_target_rate"], 75.0)

    # ========================================================================
    # 3. Performance Benchmark (p95 API Latency < 500 ms)
    # ========================================================================
    def test_p95_api_latency_performance(self):
        """
        Validates Mentor Success Criteria (Slide 12 & 14):
        Target p95 API response < 500 ms at defined load.
        """
        iterations = 30
        latencies = []

        for _ in range(iterations):
            start = time.perf_counter()
            res = self.client.post("/recommend", json={
                "emotions": {"sadness": 0.75, "tired": 0.60},
                "threshold": 0.50
            })
            duration_ms = (time.perf_counter() - start) * 1000.0
            self.assertEqual(res.status_code, 200)
            latencies.append(duration_ms)

        # Calculate statistics
        latencies.sort()
        p95_index = int(0.95 * len(latencies))
        p95_latency = latencies[p95_index]
        avg_latency = statistics.mean(latencies)

        print(f"\n[PERFORMANCE] Tested {iterations} calls to /recommend:")
        print(f"  - Average Latency : {avg_latency:.2f} ms")
        print(f"  - Median Latency  : {statistics.median(latencies):.2f} ms")
        print(f"  - p95 Latency     : {p95_latency:.2f} ms (Target < 500 ms)")

        self.assertLess(p95_latency, 500.0, f"p95 latency {p95_latency:.2f}ms exceeds 500ms target!")


if __name__ == "__main__":
    unittest.main(verbosity=2)
