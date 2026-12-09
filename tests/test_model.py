"""Unit and integration tests for SV OncoPredict AI model engine and HTTP server."""

import json
import threading
import unittest
import urllib.request

from knowledge_base import CANCER_TYPES, PREVENTION_PLAYBOOK, TREATMENT_MODALITIES
from model_engine import predict_cancer_risk
from report_pdf import build_detailed_pdf_report
from server import OncoHandler, apply_counterfactual_changes
from http.server import ThreadingHTTPServer


class TestKnowledgeBase(unittest.TestCase):
    def test_cancer_types_complete(self):
        self.assertGreaterEqual(len(CANCER_TYPES), 12)
        for cancer in CANCER_TYPES:
            self.assertIn("how_it_comes", cancer)
            self.assertGreaterEqual(len(cancer["how_it_comes"]), 4)
            self.assertIn("common_causes", cancer)
            self.assertIn("symptoms", cancer)
            self.assertIn("treatments", cancer)
            for stage in ("localized", "locally_advanced", "metastatic"):
                self.assertGreaterEqual(len(cancer["treatments"][stage]), 1)

    def test_prevention_and_modalities(self):
        self.assertGreaterEqual(len(PREVENTION_PLAYBOOK["primary"]), 5)
        self.assertGreaterEqual(len(PREVENTION_PLAYBOOK["screening_schedule"]), 6)
        self.assertGreaterEqual(len(TREATMENT_MODALITIES), 6)


class TestModelEngine(unittest.TestCase):
    def test_low_vs_high_risk_monotonicity(self):
        low_profile = {
            "age": 30,
            "sex": "female",
            "height_cm": 165,
            "weight_kg": 58,
            "smoking_status": "never",
            "alcohol_units_week": 0,
            "exercise_minutes_week": 240,
            "diet_quality": "high_fiber",
            "vaccinations": ["hpv_vaccine", "hbv_vaccine"],
        }
        high_profile = {
            "age": 62,
            "sex": "male",
            "height_cm": 175,
            "weight_kg": 100,
            "smoking_status": "current",
            "pack_years": 35,
            "alcohol_units_week": 20,
            "exercise_minutes_week": 15,
            "diet_quality": "poor",
            "processed_meat_freq": "daily",
            "occupational_hazards": ["asbestos", "radon"],
        }
        low_res = predict_cancer_risk(low_profile)
        high_res = predict_cancer_risk(high_profile)

        self.assertLess(low_res["overall_risk_index"], 25)
        self.assertGreater(high_res["overall_risk_index"], 65)
        self.assertEqual(high_res["risk_tier"], "High Priority")
        self.assertGreaterEqual(len(high_res["interaction_alerts"]), 2)

    def test_sex_specific_filtering(self):
        male_res = predict_cancer_risk({"age": 52, "sex": "male"})
        male_ids = {c["id"] for c in male_res["cancer_breakdown"]}
        self.assertIn("prostate", male_ids)
        self.assertNotIn("cervical", male_ids)

        female_res = predict_cancer_risk({"age": 45, "sex": "female"})
        female_ids = {c["id"] for c in female_res["cancer_breakdown"]}
        self.assertIn("cervical", female_ids)
        self.assertNotIn("prostate", female_ids)

    def test_symptom_and_biomarker_triage(self):
        res = predict_cancer_risk({
            "age": 60,
            "sex": "male",
            "symptoms": ["rectal_bleeding", "weight_loss"],
            "biomarkers": {"psa": 7.2, "cea": 8.0},
        })
        self.assertEqual(res["triage_level"], "Prompt Diagnostic Evaluation Recommended")
        self.assertGreaterEqual(len(res["triage_flags"]), 3)

    def test_counterfactual_simulation_reduces_risk(self):
        base = {
            "age": 50,
            "sex": "female",
            "bmi": 32,
            "smoking_status": "current",
            "pack_years": 20,
            "alcohol_units_week": 15,
            "exercise_minutes_week": 20,
            "diet_quality": "poor",
        }
        base_res = predict_cancer_risk(base)
        sim_profile = apply_counterfactual_changes(
            base,
            {
                "quit_smoking": True,
                "zero_alcohol": True,
                "healthy_bmi": True,
                "regular_exercise": True,
                "high_fiber_diet": True,
            },
        )
        sim_res = predict_cancer_risk(sim_profile)
        self.assertLess(sim_res["overall_risk_index"], base_res["overall_risk_index"] - 20)

    def test_optimal_action_path_and_score_consistency(self):
        res = predict_cancer_risk({
            "age": 44,
            "sex": "female",
            "height_cm": 168,
            "weight_kg": 68,
        })
        # Score must remain consistent with 12.0 + sum(XAI attributions)
        expected = round(max(4.0, min(96.0, 12.0 + sum(a["points"] for a in res["feature_attributions"]))), 1)
        self.assertEqual(res["overall_risk_index"], expected)
        self.assertEqual(res["overall_risk_index"], 15.8)

        high = predict_cancer_risk({
            "age": 56,
            "sex": "male",
            "bmi": 31,
            "smoking_status": "current",
            "pack_years": 25,
            "alcohol_units_week": 16,
            "exercise_minutes_week": 20,
        })
        opt = high["optimal_action_path"]
        self.assertGreaterEqual(len(opt), 2)
        self.assertGreater(opt[0]["delta_pts"], 0)


class TestHttpServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), OncoHandler)
        cls.port = cls.server.server_port
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_get_index_and_api(self):
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        with opener.open(f"http://127.0.0.1:{self.port}/") as resp:
            self.assertEqual(resp.status, 200)
            html = resp.read().decode("utf-8")
            self.assertIn("SV OncoPredict AI", html)
            self.assertNotIn("Hybrid Ensemble v2.4", html)

        with opener.open(f"http://127.0.0.1:{self.port}/api/health") as resp:
            self.assertEqual(resp.status, 200)
            health = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(health["status"], "ok")

        with opener.open(f"http://127.0.0.1:{self.port}/api/knowledge") as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode("utf-8"))
            self.assertGreaterEqual(len(data["cancer_types"]), 12)

        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/predict",
            data=json.dumps({"age": 48, "sex": "female", "smoking_status": "never"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with opener.open(req) as resp:
            self.assertEqual(resp.status, 200)
            pred = json.loads(resp.read().decode("utf-8"))
            self.assertIn("overall_risk_index", pred)
            self.assertIn("cancer_breakdown", pred)

        sim_req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/simulate",
            data=json.dumps({
                "profile": {"age": 55, "sex": "male", "smoking_status": "current", "pack_years": 25},
                "modifications": {"quit_smoking": True},
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with opener.open(sim_req) as resp:
            self.assertEqual(resp.status, 200)
            sim = json.loads(resp.read().decode("utf-8"))
            self.assertGreater(sim["score_reduction"], 0)

        pdf_req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/export-pdf",
            data=json.dumps({
                "profile": {
                    "age": 56,
                    "sex": "male",
                    "smoking_status": "current",
                    "pack_years": 30,
                    "occupational_hazards": ["radon"],
                }
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with opener.open(pdf_req) as resp:
            self.assertEqual(resp.status, 200)
            self.assertEqual(resp.headers.get("Content-Type"), "application/pdf")
            self.assertIn("SV-OncoPredict-Detailed-Report", resp.headers.get("Content-Disposition", ""))
            pdf_bytes = resp.read()
            self.assertTrue(pdf_bytes.startswith(b"%PDF-1.4"))
            self.assertTrue(pdf_bytes.rstrip().endswith(b"%%EOF"))
            self.assertIn(b"SV OncoPredict AI", pdf_bytes)
            self.assertNotIn(b"Engine:", pdf_bytes)
            self.assertIn(b"Executive Risk Assessment", pdf_bytes)
            self.assertIn(b"Pathogenesis & Treatment Suggestions", pdf_bytes)

        chat_req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/chat",
            data=json.dumps({
                "message": "How can I lower my risk?",
                "profile": {"age": 50, "sex": "female", "smoking_status": "current", "pack_years": 15},
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with opener.open(chat_req) as resp:
            self.assertEqual(resp.status, 200)
            chat_data = json.loads(resp.read().decode("utf-8"))
            self.assertIn("reply", chat_data)
            self.assertIn("suggestions", chat_data)

    def test_pdf_generator_multi_page(self):
        profile = {
            "age": 60,
            "sex": "female",
            "smoking_status": "current",
            "pack_years": 25,
            "occupational_hazards": ["asbestos"],
            "family_history": ["breast", "colorectal"],
            "genetic_mutations": ["brca"],
            "symptoms": ["weight_loss"],
        }
        pred = predict_cancer_risk(profile)
        pdf_bytes = build_detailed_pdf_report(profile, pred)
        self.assertGreater(len(pdf_bytes), 4000)
        self.assertIn(b"Page 2 of", pdf_bytes)


class TestVercelHandlers(unittest.TestCase):
    def _call_handler(self, file_path, method="GET", body=None):
        import importlib.util
        from pathlib import Path

        spec = importlib.util.spec_from_file_location("vercel_ep", str(Path(file_path)))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        srv = ThreadingHTTPServer(("127.0.0.1", 0), mod.handler)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            data = json.dumps(body).encode("utf-8") if body is not None else None
            headers = {"Content-Type": "application/json"} if body is not None else {}
            req = urllib.request.Request(f"http://127.0.0.1:{srv.server_port}/", data=data, headers=headers, method=method)
            with opener.open(req) as resp:
                return resp.status, dict(resp.headers), resp.read()
        finally:
            srv.shutdown()
            srv.server_close()

    def test_vercel_python_endpoints(self):
        st, _, raw = self._call_handler("api/health.py", "GET")
        self.assertEqual(st, 200)
        self.assertEqual(json.loads(raw.decode("utf-8"))["status"], "ok")

        st, _, raw = self._call_handler("api/knowledge.py", "GET")
        self.assertEqual(st, 200)
        self.assertGreaterEqual(len(json.loads(raw.decode("utf-8"))["cancer_types"]), 12)

        st, _, raw = self._call_handler("api/predict.py", "POST", {"age": 50, "sex": "female"})
        self.assertEqual(st, 200)
        self.assertIn("overall_risk_index", json.loads(raw.decode("utf-8")))

        st, _, raw = self._call_handler("api/simulate.py", "POST", {"profile": {"age": 55, "sex": "male", "smoking_status": "current", "pack_years": 25}, "modifications": {"quit_smoking": True}})
        self.assertEqual(st, 200)
        self.assertGreater(json.loads(raw.decode("utf-8"))["score_reduction"], 0)

        st, hdrs, raw = self._call_handler("api/export-pdf.py", "POST", {"profile": {"age": 50, "sex": "male"}})
        self.assertEqual(st, 200)
        self.assertEqual(hdrs.get("Content-Type"), "application/pdf")
        self.assertTrue(raw.startswith(b"%PDF-1.4"))

        st, _, raw = self._call_handler(
            "api/chat.py",
            "POST",
            {"message": "Explain my current risk score", "profile": {"age": 58, "sex": "male", "smoking_status": "current", "pack_years": 25}},
        )
        self.assertEqual(st, 200)
        chat_res = json.loads(raw.decode("utf-8"))
        self.assertIn("reply", chat_res)
        self.assertIn("Risk Summary", chat_res["reply"])

        st, _, raw = self._call_handler(
            "api/chat.py",
            "POST",
            {"message": "How does lung cancer develop?", "profile": {"age": 40, "sex": "female"}},
        )
        self.assertEqual(st, 200)
        lung_res = json.loads(raw.decode("utf-8"))
        self.assertIn("Lung Cancer", lung_res["reply"])

        st, _, raw = self._call_handler(
            "api/chat.py",
            "POST",
            {"message": "What is BRCA?", "profile": {"age": 40, "sex": "female"}},
        )
        self.assertEqual(st, 200)
        self.assertIn("BRCA1", json.loads(raw.decode("utf-8"))["reply"])

        st, _, raw = self._call_handler(
            "api/chat.py",
            "POST",
            {"message": "Does sugar cause cancer?", "profile": {"age": 40, "sex": "female"}},
        )
        self.assertEqual(st, 200)
        self.assertIn("Sugar", json.loads(raw.decode("utf-8"))["reply"])

        st, _, raw = self._call_handler(
            "api/chat.py",
            "POST",
            {"message": "Generate doctor visit questions", "profile": {"age": 55, "sex": "male", "smoking_status": "current", "pack_years": 25}},
        )
        self.assertEqual(st, 200)
        doc_res = json.loads(raw.decode("utf-8"))
        self.assertIn("Key Questions for Your Doctor", doc_res["reply"])


if __name__ == "__main__":
    unittest.main()
