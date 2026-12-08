"""
SV OncoPredict AI - Web Server & REST API.
Serves the modern clinical frontend from ./static and provides real-time
prediction, counterfactual simulation, and oncology knowledge endpoints.
"""

from __future__ import annotations

import argparse
import datetime
import json
import mimetypes
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict
from urllib.parse import urlparse

from knowledge_base import CANCER_TYPES, PREVENTION_PLAYBOOK, TREATMENT_MODALITIES
from model_engine import predict_cancer_risk
from report_pdf import build_detailed_pdf_report

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


def apply_counterfactual_changes(
    base_profile: Dict[str, Any], modifications: Dict[str, Any]
) -> Dict[str, Any]:
    """Create a modified patient profile for 'What-If' prevention simulation."""
    sim = dict(base_profile)
    if modifications.get("quit_smoking"):
        if str(sim.get("smoking_status", "")).lower() == "current":
            sim["smoking_status"] = "former"
            sim["pack_years"] = max(0.0, float(sim.get("pack_years", 10) or 10) * 0.4)
        elif str(sim.get("smoking_status", "")).lower() == "secondhand":
            sim["smoking_status"] = "never"
    if modifications.get("zero_alcohol"):
        sim["alcohol_units_week"] = 0
    if modifications.get("healthy_bmi"):
        current_bmi = float(sim.get("bmi", 26) or 26)
        if current_bmi > 23.5:
            sim["bmi"] = 23.0
    if modifications.get("regular_exercise"):
        sim["exercise_minutes_week"] = max(180, float(sim.get("exercise_minutes_week", 0) or 0))
    if modifications.get("high_fiber_diet"):
        sim["diet_quality"] = "high_fiber"
        sim["processed_meat_freq"] = "rare"
    if modifications.get("vaccinations"):
        vax = set(sim.get("vaccinations", []) or [])
        vax.update(["hpv_vaccine", "hbv_vaccine"])
        sim["vaccinations"] = sorted(vax)
    if modifications.get("uv_protection"):
        sim["sun_exposure"] = "low"
    return sim


class OncoHandler(BaseHTTPRequestHandler):
    """HTTP request handler for SV OncoPredict AI API and static assets."""

    server_version = "SVOncoPredictAI"

    def log_message(self, format: str, *args: Any) -> None:
        # Clean concise logging
        print(f"[{self.log_date_time_string()}] {self.address_string()} - {format % args}")

    def _send_json(self, status: int, data: Any) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", 0) or 0)
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        route = parsed.path

        if route == "/api/health":
            self._send_json(HTTPStatus.OK, {"status": "ok", "service": "SV OncoPredict AI"})
            return

        if route == "/api/knowledge":
            self._send_json(
                HTTPStatus.OK,
                {
                    "cancer_types": CANCER_TYPES,
                    "prevention": PREVENTION_PLAYBOOK,
                    "treatment_modalities": TREATMENT_MODALITIES,
                },
            )
            return

        # Serve static files safely inside STATIC_DIR
        rel_path = "index.html" if route in ("/", "") else route.lstrip("/")
        candidate = (STATIC_DIR / rel_path).resolve()
        if not str(candidate).startswith(str(STATIC_DIR.resolve())) or not candidate.is_file():
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Resource not found"})
            return

        mime_type, _ = mimetypes.guess_type(str(candidate))
        content = candidate.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{mime_type or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        route = parsed.path

        try:
            payload = self._read_json_body()
        except (ValueError, UnicodeDecodeError) as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"Invalid JSON payload: {exc}"})
            return

        if route == "/api/predict":
            result = predict_cancer_risk(payload)
            self._send_json(HTTPStatus.OK, result)
            return

        if route == "/api/simulate":
            base_profile = payload.get("profile", {})
            modifications = payload.get("modifications", {})
            baseline = predict_cancer_risk(base_profile)
            sim_profile = apply_counterfactual_changes(base_profile, modifications)
            simulated = predict_cancer_risk(sim_profile)
            self._send_json(
                HTTPStatus.OK,
                {
                    "baseline_score": baseline["overall_risk_index"],
                    "baseline_tier": baseline["risk_tier"],
                    "simulated_score": simulated["overall_risk_index"],
                    "simulated_tier": simulated["risk_tier"],
                    "score_reduction": round(baseline["overall_risk_index"] - simulated["overall_risk_index"], 1),
                    "simulated_result": simulated,
                },
            )
            return

        if route == "/api/export-pdf":
            profile = payload.get("profile", payload)
            prediction = predict_cancer_risk(profile)
            pdf_bytes = build_detailed_pdf_report(profile, prediction)
            date_tag = datetime.date.today().isoformat()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/pdf")
            self.send_header(
                "Content-Disposition",
                f'attachment; filename="SV-OncoPredict-Detailed-Report-{date_tag}.pdf"',
            )
            self.send_header("Content-Length", str(len(pdf_bytes)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(pdf_bytes)
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found"})


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), OncoHandler)
    print(f"SV OncoPredict AI running at http://{host}:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down SV OncoPredict AI server.", flush=True)
        server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the SV OncoPredict AI cross-platform web server.")
    parser.add_argument("--host", default=os.environ.get("HOST", "127.0.0.1"), help="Bind host (use 0.0.0.0 for LAN access)")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8000")), help="Bind port (default: 8000)")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    run_server(host=args.host, port=args.port)
