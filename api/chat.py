"""Vercel serverless endpoint: POST /api/chat."""

from http import HTTPStatus
from pathlib import Path
import sys

ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from ai_assistant import generate_chat_response
from api._shared import VercelBaseHandler


class handler(VercelBaseHandler):
    def do_POST(self) -> None:
        try:
            payload = self._read_json_body()
        except (ValueError, UnicodeDecodeError) as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"Invalid JSON payload: {exc}"})
            return
        result = generate_chat_response(payload)
        status = HTTPStatus.BAD_REQUEST if "error" in result else HTTPStatus.OK
        self._send_json(status, result)
