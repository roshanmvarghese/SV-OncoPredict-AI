"""Vercel serverless endpoint: POST /api/export-pdf."""

import datetime
from http import HTTPStatus
from pathlib import Path
import sys

ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from api._shared import VercelBaseHandler
from model_engine import predict_cancer_risk
from report_pdf import build_detailed_pdf_report


class handler(VercelBaseHandler):
    def do_POST(self) -> None:
        try:
            payload = self._read_json_body()
        except (ValueError, UnicodeDecodeError) as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"Invalid JSON payload: {exc}"})
            return
        profile = payload.get("profile", payload)
        prediction = predict_cancer_risk(profile)
        pdf_bytes = build_detailed_pdf_report(profile, prediction)
        date_tag = datetime.date.today().isoformat()
        self._send_pdf(pdf_bytes, f"SV-OncoPredict-Detailed-Report-{date_tag}.pdf")
