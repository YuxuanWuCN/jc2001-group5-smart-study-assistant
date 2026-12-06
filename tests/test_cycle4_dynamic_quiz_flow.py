"""Acceptance checks for Cycle 4 dynamic-quiz user flow prototype and backend states.

Owner: Yusai Xi (50105989)
"""

from __future__ import annotations

import re
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services.question_parser import RADAR_DIMENSIONS

REPO_ROOT = Path(__file__).resolve().parents[1]
PROTO_DIR = REPO_ROOT / "reports" / "final_report" / "ch05_xi_yusai" / "cycle4" / "prototype"
HTML_PATH = PROTO_DIR / "dynamic_quiz_flow.html"
JS_PATH = PROTO_DIR / "dynamic_quiz_flow.js"


def test_prototype_files_exist_and_have_zero_external_cdn_links():
    assert HTML_PATH.exists()
    assert JS_PATH.exists()
    html = HTML_PATH.read_text(encoding="utf-8")
    js = JS_PATH.read_text(encoding="utf-8")
    assert "http://" not in html and "https://" not in html
    assert "jsdelivr" not in html.lower() and "jsdelivr" not in js.lower()


def test_prototype_declares_all_required_flow_states_and_recovery_controls():
    html = HTML_PATH.read_text(encoding="utf-8")
    for required_id in (
        'id="state-loading"',
        'id="state-empty"',
        'id="state-error"',
        'id="state-ready"',
        'id="fallback-banner"',
        'id="btn-empty-reset"',
        'id="btn-error-retry"',
        'id="btn-error-fallback"',
        'id="diagnosis-drawer"',
        'aria-busy="false"',
    ):
        assert required_id in html, f"Missing required state element: {required_id}"


def test_prototype_radar_vocabulary_matches_question_parser_contract():
    js = JS_PATH.read_text(encoding="utf-8")
    match = re.search(r"const RADAR_DIMENSIONS = \[([^\]]+)\]", js)
    assert match is not None, "RADAR_DIMENSIONS declaration missing"
    dims = set(re.findall(r'"([^"]+)"', match.group(1)))
    assert dims == set(RADAR_DIMENSIONS)


def test_backend_endpoints_support_empty_error_ready_and_fallback_flow_states():
    client = TestClient(app, base_url="http://127.0.0.1:8000")

    # Empty state: unknown subject returns HTTP 200 with []
    empty_resp = client.get("/api/quiz?subject=unknown_dept")
    assert empty_resp.status_code == 200
    assert empty_resp.json() == []

    # Ready state: valid subject returns populated questions
    ready_resp = client.get("/api/quiz?subject=law")
    assert ready_resp.status_code == 200
    items = ready_resp.json()
    assert len(items) == 3

    # Diagnosis ready + offline fallback state (no QWEN_API_KEY configured)
    diag_resp = client.post("/api/diagnose", json={"question_id": "law_1", "selected_key": "A"})
    assert diag_resp.status_code == 200
    body = diag_resp.json()
    assert body["is_correct"] is False
    assert body["radar_dimension"] in RADAR_DIMENSIONS
    assert body["fallback_mode"] is True

    # Validation error state: non-JSON body or invalid type yields HTTP 422
    err_resp = client.post(
        "/api/diagnose",
        content="{not-valid-json",
        headers={"Content-Type": "application/json"},
    )
    assert err_resp.status_code == 422

    # Unknown question graceful fallback: HTTP 200 with fallback_mode=True, never 500
    unknown_resp = client.post("/api/diagnose", json={"question_id": "missing_q_99", "selected_key": "A"})
    assert unknown_resp.status_code == 200
    assert unknown_resp.json()["fallback_mode"] is True
