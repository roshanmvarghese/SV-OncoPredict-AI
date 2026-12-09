"""Vercel serverless endpoint: POST /api/simulate."""

from http import HTTPStatus
from pathlib import Path
import sys

ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from api._shared import VercelBaseHandler
from model_engine import simulate_prevention


class handler(VercelBaseHandler):
    def do_POST(self) -> None:
        try:
            payload = self._read_json_body()
        except (ValueError, UnicodeDecodeError) as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"Invalid JSON payload: {exc}"})
            return
        base_profile = payload.get("profile", {})
        modifications = payload.get("modifications", {})
        self._send_json(HTTPStatus.OK, simulate_prevention(base_profile, modifications))
