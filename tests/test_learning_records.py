"""
Tests for the per-account practice-record store and the account-mode reports API.

The legacy fixture contract of GET /api/reports/summary and /trend is covered by
tests/test_reports.py; these tests focus on the new Learning Status account flow:
POST /api/reports/attempts storing attempts under one account and the GET
endpoints switching to real aggregates when ``account_id`` is supplied.
"""

from datetime import datetime, timedelta, timezone

import pytest

from backend.app.routers import reports as reports_router
from backend.app.services import learning_records as learning_store
from backend.app.services.learning_records import LearningRecordStore

ACCOUNT_A = "study-A"
ACCOUNT_B = "study-B"
DEMO_TOKEN = "sess_50106070_202612052330"


def _utc(days_ago: float = 0, seconds_ago: float = 0) -> str:
    """UTC ISO-8601 string with seconds precision, offset into the past."""
    moment = datetime.now(timezone.utc) - timedelta(days=days_ago, seconds=seconds_ago)
    return moment.isoformat(timespec="seconds")


@pytest.fixture(autouse=True)
def isolated_learning_records(tmp_path, monkeypatch, isolated_workspace):
    """Mirror conftest.py: never write attempts into the developer's real DB."""
    store = LearningRecordStore(tmp_path / "learning_records.sqlite3")
    monkeypatch.setattr(learning_store, "learning_records", store)
    # Token resolution goes through the same isolated workspace repository.
    monkeypatch.setattr(reports_router, "workspace_store", isolated_workspace)
    return store


def _inject_attempt(store, account_id, created_at, *, correct=True, item_id="injected",
                    subject="law", account_name=None):
    """Insert a row with an explicit timestamp (store API only writes 'now')."""
    with store.connect() as db:
        db.execute(
            """INSERT INTO learning_attempts
                   (account_id, account_name, item_id, subject, correct, chosen,
                    source, lang, duration_ms, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (account_id, account_name, item_id, subject, 1 if correct else 0,
             None, "quiz", "en", None, created_at),
        )


# ---------------------------------------------------------------------------
# Store-level behaviour
# ---------------------------------------------------------------------------
def test_record_attempt_persists_and_summarizes(isolated_learning_records):
    store = isolated_learning_records
    attempt = store.record_attempt(
        ACCOUNT_A, "q_law_1", subject="law", correct=True, chosen="C",
        duration_ms=1234, account_name="Alice",
    )

    assert attempt["id"] > 0
    assert attempt["account_id"] == ACCOUNT_A
    assert attempt["account_name"] == "Alice"
    assert attempt["item_id"] == "q_law_1"
    assert attempt["subject"] == "law"
    assert attempt["correct"] is True
    assert attempt["chosen"] == "C"
    assert attempt["source"] == "quiz"
    assert attempt["lang"] == "en"
    assert attempt["duration_ms"] == 1234
    assert attempt["created_at"].endswith("+00:00")

    summary = store.summary(ACCOUNT_A)
    assert summary["attempt_count"] == 1
    assert summary["correct_count"] == 1
    assert summary["accuracy_rate"] == 100.0
    assert summary["study_days"] == 1
    assert summary["first_attempt_at"] == summary["last_attempt_at"] == attempt["created_at"]
    assert [item["subject"] for item in summary["subjects"]] == ["law"]
    assert [item["id"] for item in summary["recent_attempts"]] == [attempt["id"]]


def test_summary_aggregates_accuracy_subjects_and_recent_order(isolated_learning_records):
    store = isolated_learning_records
    store.record_attempt(ACCOUNT_A, "q1", subject="law", correct=True)
    store.record_attempt(ACCOUNT_A, "q2", subject="law", correct=False)
    store.record_attempt(ACCOUNT_A, "q3", subject="econ", correct=True)

    summary = store.summary(ACCOUNT_A)
    assert summary["attempt_count"] == 3
    assert summary["correct_count"] == 2
    assert summary["accuracy_rate"] == 66.7
    assert summary["study_days"] == 1

    subjects = summary["subjects"]
    # Sorted by attempt_count desc then subject name.
    assert [(item["subject"], item["attempt_count"], item["correct_count"],
             item["accuracy_rate"]) for item in subjects] == [
        ("law", 2, 1, 50.0),
        ("econ", 1, 1, 100.0),
    ]
    # Newest first (same-second inserts are tie-broken by id).
    assert [item["item_id"] for item in summary["recent_attempts"]] == ["q3", "q2", "q1"]
    assert summary["recent_attempts"][0]["correct"] is True


def test_recent_attempts_capped_at_ten(isolated_learning_records):
    store = isolated_learning_records
    for index in range(12):
        store.record_attempt(ACCOUNT_A, f"q{index}", subject="law", correct=index % 2 == 0)

    summary = store.summary(ACCOUNT_A)
    assert summary["attempt_count"] == 12
    recent = summary["recent_attempts"]
    assert len(recent) == 10
    assert [item["item_id"] for item in recent] == [f"q{i}" for i in range(11, 1, -1)]


def test_two_accounts_are_isolated(isolated_learning_records):
    store = isolated_learning_records
    store.record_attempt(ACCOUNT_A, "a1", subject="law", correct=True)
    store.record_attempt(ACCOUNT_A, "a2", subject="law", correct=True)
    store.record_attempt(ACCOUNT_B, "b1", subject="econ", correct=False)

    summary_a = store.summary(ACCOUNT_A)
    summary_b = store.summary(ACCOUNT_B)
    assert (summary_a["attempt_count"], summary_a["correct_count"]) == (2, 2)
    assert (summary_b["attempt_count"], summary_b["correct_count"]) == (1, 0)
    assert [item["subject"] for item in summary_b["subjects"]] == ["econ"]
    assert [item["item_id"] for item in summary_b["recent_attempts"]] == ["b1"]

    trend_b = store.trend(ACCOUNT_B)
    assert trend_b["attempt_count"] == 1
    assert sum(point["attempts"] for point in trend_b["points"]) == 1


def test_summary_subject_filter(isolated_learning_records):
    store = isolated_learning_records
    store.record_attempt(ACCOUNT_A, "law1", subject="law", correct=True)
    store.record_attempt(ACCOUNT_A, "law2", subject="law", correct=False)
    store.record_attempt(ACCOUNT_A, "econ1", subject="econ", correct=True)

    law = store.summary(ACCOUNT_A, subject="law")
    assert (law["attempt_count"], law["correct_count"], law["accuracy_rate"]) == (2, 1, 50.0)
    assert [item["subject"] for item in law["subjects"]] == ["law"]
    assert {item["item_id"] for item in law["recent_attempts"]} == {"law1", "law2"}

    # "all"-like values and blanks mean no subject filter.
    for value in (None, "", "all", "ALL"):
        assert store.summary(ACCOUNT_A, subject=value)["attempt_count"] == 3

    assert store.trend(ACCOUNT_A, subject="econ")["attempt_count"] == 1


def test_summary_range_filter_uses_utc_cutoff(isolated_learning_records):
    store = isolated_learning_records
    store.record_attempt(ACCOUNT_A, "recent", subject="law", correct=True)
    _inject_attempt(store, ACCOUNT_A, _utc(days_ago=40), correct=False, item_id="old")

    assert store.summary(ACCOUNT_A, range="all")["attempt_count"] == 2
    assert store.summary(ACCOUNT_A, range="90d")["attempt_count"] == 2
    assert store.summary(ACCOUNT_A, range="30d")["attempt_count"] == 1
    assert store.summary(ACCOUNT_A, range="7d")["attempt_count"] == 1
    assert store.summary(ACCOUNT_A, range="30d")["correct_count"] == 1

    assert len(store.trend(ACCOUNT_A, range="30d")["points"]) == 1
    assert len(store.trend(ACCOUNT_A, range="all")["points"]) == 2

    with pytest.raises(ValueError):
        store.summary(ACCOUNT_A, range="1d")
    with pytest.raises(ValueError):
        store.trend(ACCOUNT_A, range="last-week")


def test_trend_points_are_ascending_with_accuracy(isolated_learning_records):
    store = isolated_learning_records
    # Two attempts on the older day (1 correct), one correct attempt today.
    _inject_attempt(store, ACCOUNT_A, _utc(days_ago=2, seconds_ago=5), correct=True, item_id="d2a")
    _inject_attempt(store, ACCOUNT_A, _utc(days_ago=2), correct=False, item_id="d2b")
    _inject_attempt(store, ACCOUNT_A, _utc(days_ago=1), correct=True, item_id="d1a")

    trend = store.trend(ACCOUNT_A)
    points = trend["points"]
    assert [point["attempts"] for point in points] == [2, 1]
    assert [point["correct_count"] for point in points] == [1, 1]
    assert [point["accuracy_rate"] for point in points] == [50.0, 100.0]
    dates = [point["date"] for point in points]
    assert dates == sorted(dates)
    assert trend["attempt_count"] == 3
    assert trend["correct_count"] == 2
    assert trend["range"] == "all"


def test_trend_caps_history_to_newest_sixty_days(isolated_learning_records):
    store = isolated_learning_records
    for days_ago in range(65):
        _inject_attempt(store, ACCOUNT_A, _utc(days_ago=days_ago), correct=True,
                        item_id=f"day-{days_ago}")

    points = store.trend(ACCOUNT_A)["points"]
    assert len(points) == 60
    assert points[0]["date"] == (datetime.now(timezone.utc) - timedelta(days=59)).date().isoformat()
    assert points[-1]["date"] == datetime.now(timezone.utc).date().isoformat()


def test_empty_account_returns_zero_state(isolated_learning_records):
    summary = isolated_learning_records.summary("nobody")
    assert summary["attempt_count"] == 0
    assert summary["correct_count"] == 0
    assert summary["accuracy_rate"] == 0.0
    assert summary["study_days"] == 0
    assert summary["first_attempt_at"] is None
    assert summary["last_attempt_at"] is None
    assert summary["subjects"] == []
    assert summary["recent_attempts"] == []

    trend = isolated_learning_records.trend("nobody")
    assert trend["points"] == []
    assert trend["attempt_count"] == 0


def test_store_validates_required_ids_and_clears_per_account(isolated_learning_records):
    store = isolated_learning_records
    with pytest.raises(ValueError):
        store.record_attempt("", "q1")
    with pytest.raises(ValueError):
        store.record_attempt(ACCOUNT_A, "   ")
    with pytest.raises(ValueError):
        store.summary("")
    with pytest.raises(ValueError):
        store.trend("")

    store.record_attempt(ACCOUNT_A, "a1")
    store.record_attempt(ACCOUNT_B, "b1")
    assert store.clear(ACCOUNT_A) == 1
    assert store.summary(ACCOUNT_A)["attempt_count"] == 0
    assert store.summary(ACCOUNT_B)["attempt_count"] == 1
    assert store.clear() == 1
    assert store.summary(ACCOUNT_B)["attempt_count"] == 0


# ---------------------------------------------------------------------------
# POST /api/reports/attempts
# ---------------------------------------------------------------------------
def test_post_attempt_camelcase_body_returns_both_key_styles(client):
    response = client.post(
        "/api/reports/attempts",
        json={
            "accountId": ACCOUNT_A,
            "accountName": "Alice",
            "itemId": "q_law_9",
            "subject": "law",
            "correct": False,
            "chosen": "B",
            "source": "quiz",
            "lang": "en",
            "durationMs": 4321,
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["status"] == "ok"
    attempt = payload["attempt"]
    assert attempt["accountId"] == attempt["account_id"] == ACCOUNT_A
    assert attempt["accountName"] == attempt["account_name"] == "Alice"
    assert attempt["itemId"] == attempt["item_id"] == "q_law_9"
    assert attempt["durationMs"] == attempt["duration_ms"] == 4321
    assert attempt["createdAt"] == attempt["created_at"]
    assert attempt["correct"] is False
    assert attempt["source"] == "quiz"


def test_post_attempt_accepts_snake_case_body(client):
    response = client.post(
        "/api/reports/attempts",
        json={"account_id": ACCOUNT_B, "item_id": "q1", "subject": "econ", "correct": True},
    )
    assert response.status_code == 201
    assert response.json()["attempt"]["accountId"] == ACCOUNT_B


def test_post_attempt_requires_account_id(client):
    response = client.post("/api/reports/attempts", json={"itemId": "q1", "correct": True})
    assert response.status_code == 422
    assert response.json()["detail"] == "accountId is required."

    blank = client.post("/api/reports/attempts",
                        json={"accountId": "  ", "itemId": "q1", "correct": True})
    assert blank.status_code == 422
    assert blank.json()["detail"] == "accountId is required."


def test_post_attempt_rejects_blank_item_id(client):
    response = client.post(
        "/api/reports/attempts",
        json={"accountId": ACCOUNT_A, "itemId": "   ", "correct": True},
    )
    assert response.status_code == 422
    assert response.json()["detail"] == "itemId is required."


def test_post_attempt_rejects_token_account_mismatch(client, isolated_workspace):
    profile = isolated_workspace.register("S900", "Sam Study", "Computer Science", "secret123")
    token = isolated_workspace.issue_session(profile["id"])

    response = client.post(
        "/api/reports/attempts",
        headers={"Authorization": f"Bearer {token}"},
        json={"accountId": ACCOUNT_A, "itemId": "q1", "correct": True},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Token does not match accountId."

    matching = client.post(
        "/api/reports/attempts",
        headers={"Authorization": f"Bearer {token}"},
        json={"itemId": "q2", "correct": True},
    )
    assert matching.status_code == 201
    assert matching.json()["attempt"]["accountId"] == "S900"
    assert matching.json()["attempt"]["accountName"] == "Sam Study"


def test_post_attempt_resolves_stateless_demo_token(client):
    response = client.post(
        "/api/reports/attempts",
        headers={"Authorization": f"Bearer {DEMO_TOKEN}"},
        json={"itemId": "q_demo", "correct": True},
    )
    assert response.status_code == 201
    attempt = response.json()["attempt"]
    assert attempt["accountId"] == "50106070"
    assert attempt["accountName"] == "Wu Yuxuan"


def test_post_attempt_rejects_invalid_token(client):
    response = client.post(
        "/api/reports/attempts",
        headers={"Authorization": "Bearer sess_deadbeef_202612052330"},
        json={"itemId": "q1", "correct": True},
    )
    assert response.status_code == 401


# ---------------------------------------------------------------------------
# GET account mode
# ---------------------------------------------------------------------------
def test_get_summary_account_mode_returns_real_aggregates(client):
    client.post("/api/reports/attempts",
                json={"accountId": ACCOUNT_A, "itemId": "q1", "subject": "law", "correct": True})
    client.post("/api/reports/attempts",
                json={"accountId": ACCOUNT_A, "itemId": "q2", "subject": "law", "correct": False})

    response = client.get(f"/api/reports/summary?account_id={ACCOUNT_A}")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["accountId"] == data["account_id"] == ACCOUNT_A
    assert data["data_source"] == data["dataSource"] == "account_records"
    assert data["attemptCount"] == data["attempt_count"] == 2
    assert data["correctCount"] == data["correct_count"] == 1
    assert data["accuracyRate"] == data["accuracy_rate"] == 50.0
    assert data["studyDays"] == data["study_days"] == 1
    assert data["range"] == "all"
    assert data["subject"] == "all"
    assert data["firstAttemptAt"] == data["first_attempt_at"]
    assert data["lastAttemptAt"] == data["last_attempt_at"]
    assert data["subjects"][0]["subject"] == "law"
    assert data["subjects"][0]["attemptCount"] == 2
    assert [item["itemId"] for item in data["recentAttempts"]] == ["q2", "q1"]


def test_get_summary_account_mode_filters_and_aliases(client):
    client.post("/api/reports/attempts",
                json={"accountId": ACCOUNT_A, "itemId": "q1", "subject": "law", "correct": True})
    client.post("/api/reports/attempts",
                json={"accountId": ACCOUNT_A, "itemId": "q2", "subject": "econ", "correct": False})

    # CamelCase query alias must behave like account_id.
    response = client.get(f"/api/reports/summary?accountId={ACCOUNT_A}&subject=econ&range=7d")
    assert response.status_code == 200
    data = response.json()
    assert data["subject"] == "econ"
    assert data["range"] == "7d"
    assert (data["attemptCount"], data["correctCount"], data["accuracyRate"]) == (1, 0, 0.0)

    invalid = client.get(f"/api/reports/summary?account_id={ACCOUNT_A}&range=1d")
    assert invalid.status_code == 422
    assert "range" in invalid.json()["detail"]


def test_get_trend_account_mode_returns_points(client):
    client.post("/api/reports/attempts",
                json={"accountId": ACCOUNT_A, "itemId": "q1", "subject": "law", "correct": True})
    client.post("/api/reports/attempts",
                json={"accountId": ACCOUNT_A, "itemId": "q2", "subject": "law", "correct": False})

    response = client.get(f"/api/reports/trend?account_id={ACCOUNT_A}")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["accountId"] == data["account_id"] == ACCOUNT_A
    assert data["dataSource"] == data["data_source"] == "account_records"
    assert data["range"] == "all"
    assert data["dimensions"] == [] and data["scores"] == []
    assert data["trapDistribution"] == data["trap_distribution"] == []
    point = data["points"][0]
    assert point["date"] == datetime.now(timezone.utc).date().isoformat()
    assert point["attempts"] == 2
    assert point["correctCount"] == point["correct_count"] == 1
    assert point["accuracyRate"] == point["accuracy_rate"] == 50.0

    invalid = client.get(f"/api/reports/trend?account_id={ACCOUNT_A}&range=1d")
    assert invalid.status_code == 422


def test_get_empty_account_mode_reports_no_records(client):
    summary = client.get("/api/reports/summary?account_id=ghost-account").json()
    assert summary["status"] == "ok"
    assert summary["dataSource"] == summary["data_source"] == "no_records"
    assert summary["attemptCount"] == summary["attempt_count"] == 0
    assert summary["accuracyRate"] == summary["accuracy_rate"] == 0.0
    assert summary["studyDays"] == summary["study_days"] == 0
    assert summary["firstAttemptAt"] is None
    assert summary["subjects"] == []
    assert summary["recentAttempts"] == []
    # Legacy fixture metrics must not leak into account mode.
    assert "cognitive_score" not in summary
    assert "diagnosticCount" not in summary

    trend = client.get("/api/reports/trend?account_id=ghost-account").json()
    assert trend["status"] == "ok"
    assert trend["dataSource"] == "no_records"
    assert trend["points"] == []
    assert trend["dimensions"] == [] and trend["scores"] == []


# ---------------------------------------------------------------------------
# Legacy fixture mode must stay intact
# ---------------------------------------------------------------------------
def test_legacy_get_without_account_id_still_returns_seed_baseline(client, isolated_learning_records):
    isolated_learning_records.record_attempt(ACCOUNT_A, "q1", subject="law", correct=True)

    summary = client.get("/api/reports/summary")
    assert summary.status_code == 200
    data = summary.json()
    assert data["data_source"] == data["dataSource"] == "seed_baseline"
    assert data["attempt_count"] == data["attemptCount"] == 18
    assert data["accuracy_rate"] == data["accuracyRate"] == 77.8
    assert len(data["weak_points"]) == 4
    assert "accountId" not in data

    trend = client.get("/api/reports/trend")
    assert trend.status_code == 200
    trend_data = trend.json()
    assert trend_data["dataSource"] == "seed_baseline"
    assert len(trend_data["dimensions"]) == 5
    assert len(trend_data["trapDistribution"]) == 5
    assert "points" not in trend_data


def test_workspace_practice_submission_records_learning_attempt_and_isolates_accounts(client):
    reg_a = client.post("/api/auth/register", json={
        "student_id": "",
        "name": "Alice Practice",
        "major": "Software Engineering",
        "password": "practice-pass-a",
    })
    reg_b = client.post("/api/auth/register", json={
        "student_id": "",
        "name": "Bob Practice",
        "major": "Software Engineering",
        "password": "practice-pass-b",
    })
    assert reg_a.status_code == 200 and reg_b.status_code == 200
    user_a = reg_a.json()["user"]
    user_b = reg_b.json()["user"]
    headers_a = {"Authorization": f"Bearer {reg_a.json()['session_token']}"}

    course_resp = client.post("/api/workspace/courses", headers=headers_a, json={
        "name": "Probability Theory",
        "name_en": "Probability Theory",
        "goal": "Practice Bayes rule",
    })
    assert course_resp.status_code == 201
    course_id = course_resp.json()["id"]

    material_text = (
        "Relational Keys\n"
        "Primary keys uniquely identify rows.\n"
        "Example 1\n"
        "Which column is the primary key in students?\n"
        "Answer: student_id\n\n"
        "Exercise 2\n"
        "Explain referential integrity without a preset answer.\n"
    ).encode("utf-8")
    upload_resp = client.post(
        f"/api/workspace/courses/{course_id}/materials",
        headers=headers_a,
        params={"filename": "keys.txt"},
        content=material_text,
    )
    assert upload_resp.status_code == 201
    exercises = upload_resp.json()["exercises"]
    graded_ex = next(item for item in exercises if item.get("has_reference_answer"))
    ungraded_ex = next(item for item in exercises if not item.get("has_reference_answer"))

    submit_graded = client.post(
        f"/api/workspace/courses/{course_id}/practice",
        headers=headers_a,
        json={"exercise_id": graded_ex["id"], "answer": "student_id"},
    )
    assert submit_graded.status_code == 200
    assert submit_graded.json()["verdict"] == "correct"

    submit_ungraded = client.post(
        f"/api/workspace/courses/{course_id}/practice",
        headers=headers_a,
        json={"exercise_id": ungraded_ex["id"], "answer": "My open reasoning"},
    )
    assert submit_ungraded.status_code == 200
    assert submit_ungraded.json()["verdict"] == "insufficient_evidence"

    summary_a = client.get(f"/api/reports/summary?account_id={user_a['id']}").json()
    assert summary_a["dataSource"] == "account_records"
    assert summary_a["attemptCount"] == 1
    assert summary_a["correctCount"] == 1
    assert summary_a["accuracyRate"] == 100.0
    assert summary_a["recentAttempts"][0]["source"] == "practice"
    assert summary_a["recentAttempts"][0]["subject"] == "Probability Theory"
    assert summary_a["recentAttempts"][0]["itemId"] == graded_ex["id"]

    summary_b = client.get(f"/api/reports/summary?account_id={user_b['id']}").json()
    assert summary_b["dataSource"] == "no_records"
    assert summary_b["attemptCount"] == 0
