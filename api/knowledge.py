"""Vercel serverless endpoint: GET /api/knowledge."""

from http import HTTPStatus
from pathlib import Path
import sys

ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from api._shared import VercelBaseHandler
from knowledge_base import CANCER_TYPES, PREVENTION_PLAYBOOK, TREATMENT_MODALITIES


class handler(VercelBaseHandler):
    def do_GET(self) -> None:
        self._send_json(
            HTTPStatus.OK,
            {
                "cancer_types": CANCER_TYPES,
                "prevention": PREVENTION_PLAYBOOK,
                "treatment_modalities": TREATMENT_MODALITIES,
            },
        )
