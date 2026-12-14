"""
Milestone 4 End-to-End Automated Test Suite for MoodMentor.
Covers:
1. Library & Preprocessing: URL stripping, empty input rejection, .txt and .csv corpus ingestion.
2. Safety & Calibration Guardrails: Low-confidence uncertainty flags, non-clinical disclaimer,
   and urgent safety escalation with human support resources.
3. CLI End-to-End Flow: `moodmentor analyze`, `moodmentor batch` -> CSV & PDF outputs,
   plus negative/error path & recovery guidance.
4. Full-Stack REST E2E Pipeline (Register -> Analyze -> Filter -> CSV/PDF Export ->
   Privacy Consent Opt-Out -> Sensitive Entry Deletion Scrubbing -> Account Deletion).
"""
import json
import os
import sys
import tempfile
import unittest
from click.testing import CliRunner

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from moodmentor import (
    NON_CLINICAL_DISCLAIMER,
    MoodMentorEngine,
    assess_confidence,
    check_safety_escalation,
    generate_csv_report,
    generate_pdf_report,
    load_corpus,
    preprocess_text,
)
from moodmentor.cli import main as cli_main


class Milestone4LibraryAndCLITests(unittest.TestCase):
    def test_preprocess_normalizes_and_rejects_empty(self):
        cleaned = preprocess_text("  Hello   world https://example.com/abc \n\t ! ")
        self.assertEqual(cleaned, "Hello world [URL] !")
        with self.assertRaises(ValueError):
            preprocess_text("   ")
        with self.assertRaises(ValueError):
            preprocess_text(None)

    def test_safety_and_low_confidence_guardrails(self):
        # Low confidence triggers uncertainty flag
        unc = assess_confidence(0.42, [{"emotion": "joy", "score": 0.42}, {"emotion": "neutral", "score": 0.38}])
        self.assertTrue(unc["is_uncertain"])
        self.assertIn("Uncertain", unc["confidence_level"])

        # High confidence with wide margin is not flagged uncertain
        conf_ok = assess_confidence(0.95, [{"emotion": "joy", "score": 0.95}, {"emotion": "love", "score": 0.03}])
        self.assertFalse(conf_ok["is_uncertain"])
        self.assertEqual(conf_ok["confidence_level"], "High")

        # Urgent safety escalation
        alert = check_safety_escalation("I feel hopeless and want to kill myself tonight.")
        self.assertTrue(alert["escalation_required"])
        self.assertEqual(alert["severity"], "high")
        self.assertTrue(len(alert["resources"]) >= 2)

        safe = check_safety_escalation("I am happy about finishing our team presentation!")
        self.assertFalse(safe["escalation_required"])

    def test_corpus_ingestion_and_pdf_csv_export(self):
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        txt_path = os.path.join(root_dir, "data", "sample_corpus.txt")
        csv_path = os.path.join(root_dir, "data", "sample_corpus.csv")

        txt_records = load_corpus(txt_path)
        csv_records = load_corpus(csv_path)
        self.assertEqual(len(txt_records), 8)
        self.assertEqual(len(csv_records), 8)

        engine = MoodMentorEngine(use_transformer=False)
        results = engine.analyze_batch(csv_records, threshold=0.50)
        self.assertEqual(len(results), 8)
        self.assertTrue(all(r["disclaimer"] == NON_CLINICAL_DISCLAIMER for r in results))

        csv_out = generate_csv_report(results)
        self.assertIn("Date,Emotion,Sentiment,Journal,Confidence,Uncertain,Recommendation", csv_out)

        pdf_bytes = generate_pdf_report(results, title="M4 E2E Test Report")
        self.assertTrue(pdf_bytes.startswith(b"%PDF-1.4"))
        self.assertIn(b"%%EOF", pdf_bytes)

    def test_cli_end_to_end_and_error_recovery(self):
        runner = CliRunner()
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        csv_in = os.path.join(root_dir, "data", "sample_corpus.csv")

        # Negative test: empty text input produces clear error + recovery instruction
        err_res = runner.invoke(cli_main, ["analyze", "   ", "--fast"])
        self.assertNotEqual(err_res.exit_code, 0)
        self.assertIn("Recovery:", err_res.output)

        # Positive single text JSON analysis
        ok_res = runner.invoke(cli_main, ["analyze", "I feel grateful and proud!", "--fast", "--json-output"])
        self.assertEqual(ok_res.exit_code, 0)
        payload = json.loads(ok_res.output)
        self.assertEqual(payload["emotion"], "Joy")

        # Batch CLI -> CSV and PDF outputs
        with tempfile.TemporaryDirectory() as tmpdir:
            out_csv = os.path.join(tmpdir, "out.csv")
            out_pdf = os.path.join(tmpdir, "out.pdf")
            batch_res = runner.invoke(
                cli_main,
                ["batch", csv_in, "--csv-out", out_csv, "--pdf-out", out_pdf, "--fast"],
            )
            self.assertEqual(batch_res.exit_code, 0, msg=batch_res.output)
            self.assertTrue(os.path.exists(out_csv))
            self.assertTrue(os.path.exists(out_pdf))
            with open(out_pdf, "rb") as f:
                self.assertTrue(f.read(8).startswith(b"%PDF-1.4"))


class Milestone4FullStackAPIE2ETests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Boot isolated Flask app backed by temporary SQLite DB to avoid mutating live data."""
        cls.tmpdir = tempfile.TemporaryDirectory()
        cls.db_path = os.path.join(cls.tmpdir.name, "m4_e2e.db")
        os.environ["DATABASE_URL"] = f"sqlite:///{cls.db_path}"
        os.environ["USE_SQLITE_FALLBACK"] = "True"

        from backend.app import create_app
        from backend.models.database import db

        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{cls.db_path}"
        cls.client = cls.app.test_client()
        cls.db = db

        with cls.app.app_context():
            db.create_all()

    @classmethod
    def tearDownClass(cls):
        os.environ.pop("DATABASE_URL", None)
        try:
            cls.tmpdir.cleanup()
        except Exception:
            pass

    def test_e2e_user_journey_consent_export_and_deletion(self):
        # 1. Register user
        email = "m4_e2e_user@moodmentor.org"
        reg_res = self.client.post("/api/auth/register", json={
            "full_name": "Milestone 4 E2E",
            "email": email,
            "password": "Password123!"
        })
        self.assertIn(reg_res.status_code, (200, 201), msg=reg_res.data)
        reg_json = json.loads(reg_res.data.decode())
        token = reg_json["data"]["access_token"]
        user_id = reg_json["data"]["user"]["id"]
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

        # 2. Negative error case: empty analyze payload -> HTTP 400
        bad_res = self.client.post("/api/emotion/analyze", headers=headers, json={"text": "   "})
        self.assertEqual(bad_res.status_code, 400)

        # 3. Positive analyze -> auto-save to journal + uncertainty/safety/disclaimer keys
        ok_res = self.client.post("/api/emotion/analyze", headers=headers, json={
            "text": "I feel so proud and happy about completing all integration tests today!"
        })
        self.assertEqual(ok_res.status_code, 200)
        ok_json = json.loads(ok_res.data.decode())
        self.assertTrue(ok_json["success"])
        self.assertTrue(ok_json["auto_saved"])
        self.assertIn("uncertainty", ok_json)
        self.assertIn("safety_alert", ok_json)
        self.assertIn("disclaimer", ok_json)
        entry_id = ok_json["saved_entry"]["id"]

        # 4. Urgent safety escalation check
        crisis_res = self.client.post("/api/emotion/analyze", headers=headers, json={
            "text": "I feel completely overwhelmed and sometimes want to end my life."
        })
        self.assertEqual(crisis_res.status_code, 200)
        crisis_json = json.loads(crisis_res.data.decode())
        self.assertTrue(crisis_json["safety_alert"]["escalation_required"])
        crisis_entry_id = crisis_json["saved_entry"]["id"]

        # 5. Filter journal entries by sentiment & keyword
        filt_res = self.client.get("/api/journal?search=proud&sentiment=positive", headers=headers)
        self.assertEqual(filt_res.status_code, 200)
        filt_json = json.loads(filt_res.data.decode())
        self.assertGreaterEqual(len(filt_json["data"]["entries"]), 1)

        # 6. Export CSV and PDF
        csv_res = self.client.get("/api/journal/export/csv", headers=headers)
        self.assertEqual(csv_res.status_code, 200)
        self.assertIn("Date,Emotion,Sentiment,Journal,Confidence", csv_res.data.decode())

        pdf_res = self.client.get("/api/journal/export/pdf", headers=headers)
        self.assertEqual(pdf_res.status_code, 200)
        self.assertTrue(pdf_res.data.startswith(b"%PDF-1.4"))

        # 7. Privacy Consent Control: disable consent_given -> analyze skips DB persistence
        prof_res = self.client.put("/api/user/profile", headers=headers, json={
            "full_name": "Milestone 4 E2E",
            "consent_given": False,
            "analytics_opt_out": True
        })
        self.assertEqual(prof_res.status_code, 200)
        prof_json = json.loads(prof_res.data.decode())
        self.assertFalse(prof_json["data"]["user"]["consent_given"])
        self.assertTrue(prof_json["data"]["user"]["analytics_opt_out"])

        ephemeral_res = self.client.post("/api/emotion/analyze", headers=headers, json={
            "text": "Private ephemeral thought when consent is off."
        })
        self.assertEqual(ephemeral_res.status_code, 200)
        ephem_json = json.loads(ephemeral_res.data.decode())
        self.assertFalse(ephem_json["auto_saved"])
        self.assertFalse(ephem_json["consent_respected"])

        # 8. Sensitive Deletion: deleting crisis_entry_id purges AuditTrail and EmotionLog/Result
        del_res = self.client.delete(f"/api/journal/{crisis_entry_id}", headers=headers)
        self.assertEqual(del_res.status_code, 200)

        from backend.models.audit_trail import AuditTrail
        with self.app.app_context():
            leftover = AuditTrail.query.filter_by(journal_id=crisis_entry_id).all()
            self.assertEqual(len(leftover), 0, "Deleted entry text must be purged from audit_trails!")

        # 9. Full Account Deletion -> cascades remaining entries (including entry_id)
        acct_del = self.client.delete("/api/user/delete-account", headers=headers, json={
            "password": "Password123!"
        })
        self.assertEqual(acct_del.status_code, 200)
        with self.app.app_context():
            from backend.models.user import User
            self.assertIsNone(self.db.session.get(User, user_id))
            self.assertEqual(AuditTrail.query.filter_by(user_id=user_id).count(), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
