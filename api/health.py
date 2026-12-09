"""Vercel serverless endpoint: GET /api/health."""

from http import HTTPStatus
from pathlib import Path
import sys

ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from api._shared import VercelBaseHandler


class handler(VercelBaseHandler):
    def do_GET(self) -> None:
        self._send_json(HTTPStatus.OK, {"status": "ok", "service": "SV OncoPredict AI"})
