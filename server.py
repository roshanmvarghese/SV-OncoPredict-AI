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

from ai_assistant import generate_chat_response
from knowledge_base import CANCER_TYPES, PREVENTION_PLAYBOOK, TREATMENT_MODALITIES
from model_engine import apply_counterfactual_changes, predict_cancer_risk, simulate_prevention
from report_pdf import build_detailed_pdf_report

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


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
            self._send_json(HTTPStatus.OK, simulate_prevention(base_profile, modifications))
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

        if route == "/api/chat":
            result = generate_chat_response(payload)
            status = HTTPStatus.BAD_REQUEST if "error" in result else HTTPStatus.OK
            self._send_json(status, result)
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
