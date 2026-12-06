"""
Reports & Learning Telemetry Router
Provides GET /api/reports/summary, GET /api/reports/trend and
POST /api/reports/attempts.

Dual-mode contract
------------------
* Legacy mode (no ``account_id`` query parameter): the GET endpoints keep
  returning the ``seed_baseline`` fixture payload exactly as before
  (existing consumers/tests depend on those numbers).
* Account mode (``account_id`` supplied, e.g. via ``accountId`` too): the
  payload is switched to the account's real practice records from
  ``learning_records``, with ``data_source`` = ``account_records`` when at
  least one attempt exists, else ``no_records``.  Account mode also echoes
  ``subject``/``range`` and the aggregate fields (studyDays, subjects,
  recentAttempts, points, ...).

Attempts are always written for one account id: either the id carried by the
bearer token (workspace personal session or the stateless demo token) or an
explicit ``accountId`` in the request body.  A body id that contradicts the
token is rejected with 403.
"""

import re
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from fastapi import APIRouter, Header, HTTPException, Query
from fastapi import status as http_status

from backend.app.models.report import (
    RecordAttemptRequest,
    RecordAttemptResponse,
    ReportSummaryResponse,
    ReportTrendResponse,
)
from backend.app.services import learning_records as learning_store
from backend.app.services.auth_service import DEMO_STUDENTS
from backend.app.services.quiz_service import quiz_service
from backend.app.services.report_service import report_service
from backend.app.services.workspace_store import workspace_store

router = APIRouter(tags=["Reports & Analytics"])

#: Accepted look-back windows for account-mode reports.
VALID_RANGES = ("7d", "30d", "90d", "all")

#: Stateless demo login token: ``sess_<student_id>_<YYYYmmddHHMM>``.  Demo
#: tokens are not persisted in the sessions table (see auth_service.login), so
#: they need a local fallback that mirrors the same format check.
_DEMO_TOKEN_RE = re.compile(r"^sess_(?P<account_id>[A-Za-z0-9.\-]+)_(?P<stamp>\d{12})$")
_DEMO_ACCOUNTS: Dict[str, str] = {student.id: student.name for student in DEMO_STUDENTS}

LOGIN_EXPIRED_MESSAGE = "个人档案登录已失效，请重新登录。"


def _bearer_token(authorization: str) -> Optional[str]:
    """Extract the raw token from an ``Authorization: Bearer ...`` header."""
    if not authorization:
        return None
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        return None
    return token.strip()


def _resolve_signed_in_account(authorization: str) -> Optional[Dict[str, str]]:
    """
    Resolve the account behind a bearer token.

    Reuses ``workspace_store.authenticate`` (same SQLite session validation as
    the workspace router), with a fallback for the password-free demo token,
    which is stateless by design.  Returns ``{"id", "name"}`` or ``None`` when
    the request is anonymous (no bearer token); an invalid token raises 401.
    """
    token = _bearer_token(authorization)
    if not token:
        return None
    try:
        profile = workspace_store.authenticate(token)
        return {"id": profile["id"], "name": profile.get("name") or ""}
    except HTTPException:
        match = _DEMO_TOKEN_RE.match(token)
        account_id = match.group("account_id") if match else None
        if account_id and account_id in _DEMO_ACCOUNTS:
            return {"id": account_id, "name": _DEMO_ACCOUNTS[account_id]}
        raise HTTPException(status_code=401, detail=LOGIN_EXPIRED_MESSAGE)


def _validated_range(value: str) -> str:
    """Normalize a ``range`` query value or reject it with 422."""
    key = (value or "all").strip().lower()
    if key not in VALID_RANGES:
        raise HTTPException(
            status_code=422,
            detail="range must be one of: 7d, 30d, 90d, all",
        )
    return key


def _effective_account_id(account_id: Optional[str], account_id_camel: Optional[str]) -> str:
    """Accept both ``account_id`` and ``accountId`` query spellings."""
    return (account_id or "").strip() or (account_id_camel or "").strip()


@router.post(
    "/reports/attempts",
    response_model=RecordAttemptResponse,
    status_code=http_status.HTTP_201_CREATED,
)
def record_report_attempt(
    payload: RecordAttemptRequest,
    authorization: str = Header(default=""),
) -> dict:
    """
    Persist one practice attempt for the signed-in account.

    The account id comes from the bearer token when one is supplied; an explicit
    body ``accountId`` must agree with it (403 otherwise).  Anonymous requests
    must carry ``accountId`` in the body (422 when missing).  Blank ``itemId``
    is rejected with 422.  Returns the stored row under ``attempt``.
    """
    signed_in = _resolve_signed_in_account(authorization)
    body_account_id = (payload.account_id or "").strip()
    if signed_in is not None:
        if body_account_id and body_account_id != signed_in["id"]:
            raise HTTPException(
                status_code=http_status.HTTP_403_FORBIDDEN,
                detail="Token does not match accountId.",
            )
        account_id = signed_in["id"]
        account_name = payload.account_name or signed_in["name"] or None
    else:
        if not body_account_id:
            raise HTTPException(
                status_code=422,
                detail="accountId is required.",
            )
        account_id = body_account_id
        account_name = payload.account_name

    item_id = (payload.item_id or "").strip()
    if not item_id:
        raise HTTPException(
            status_code=422,
            detail="itemId is required.",
        )

    subject = quiz_service.normalize_subject(payload.subject) if payload.subject else None
    attempt = learning_store.record_attempt(
        account_id,
        item_id,
        subject=subject,
        correct=payload.correct,
        chosen=payload.chosen,
        source=payload.source,
        lang=payload.lang,
        duration_ms=payload.duration_ms,
        account_name=account_name,
    )
    return {"status": "ok", "attempt": attempt}


@router.get(
    "/reports/summary",
    response_model=ReportSummaryResponse,
    response_model_exclude_unset=True,
)
def get_report_summary(
    subject: Optional[str] = Query(
        None,
        description="Optional discipline code (law, econ, cs, se) or 'all'",
    ),
    range: str = Query(
        "all",
        description="Account-mode look-back window: 7d, 30d, 90d or all",
    ),
    account_id: Optional[str] = Query(
        None,
        description="Account id; when present the response uses that account's real records",
    ),
    account_id_camel: Optional[str] = Query(
        None,
        alias="accountId",
        include_in_schema=False,
        description="CamelCase alias for account_id",
    ),
) -> Any:
    """
    Retrieve the Learning Status summary.

    Without ``account_id``: legacy fixture payload (``seed_baseline``), returns
    legacy metrics distinct from personal telemetry.
    With ``account_id``: real aggregates for that account (attempt/correct
    counts, accuracy, study days, first/last attempt, per-subject breakdown and
    the 10 newest attempts), scoped by the optional ``subject``/``range``.
    """
    effective_account = _effective_account_id(account_id, account_id_camel)
    if not effective_account:
        # Legacy mode: payload and accepted inputs stay exactly as before.
        return report_service.get_summary(subject=subject)

    range_key = _validated_range(range)
    canonical_subject = quiz_service.normalize_subject(subject) if subject else None
    data = learning_store.summary(effective_account, subject=canonical_subject, range=range_key)
    attempt_count = data["attempt_count"]
    return {
        "status": "ok",
        "data_source": "account_records" if attempt_count > 0 else "no_records",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "account_id": data["account_id"],
        "account_name": data["account_name"],
        "subject": canonical_subject or "all",
        "range": data["range"],
        "attempt_count": attempt_count,
        "correct_count": data["correct_count"],
        "accuracy_rate": data["accuracy_rate"],
        "study_days": data["study_days"],
        "first_attempt_at": data["first_attempt_at"],
        "last_attempt_at": data["last_attempt_at"],
        "subjects": data["subjects"],
        "recent_attempts": data["recent_attempts"],
        # Account mode has no misconception-diagnosis data yet; keep the legacy
        # field present (empty) so consumers can read it unconditionally.
        "weak_points": [],
    }


@router.get(
    "/reports/trend",
    response_model=ReportTrendResponse,
    response_model_exclude_unset=True,
)
def get_report_trend(
    subject: Optional[str] = Query(
        None,
        description="Optional discipline code (law, econ, cs, se) or 'all'",
    ),
    range: str = Query(
        "all",
        description="Account-mode look-back window: 7d, 30d, 90d or all",
    ),
    account_id: Optional[str] = Query(
        None,
        description="Account id; when present the response uses that account's real records",
    ),
    account_id_camel: Optional[str] = Query(
        None,
        alias="accountId",
        include_in_schema=False,
        description="CamelCase alias for account_id",
    ),
) -> Any:
    """
    Retrieve the Learning Status trend.

    Without ``account_id``: legacy fixture radar/misconception payload
    (``seed_baseline``).
    With ``account_id``: daily accuracy buckets for that account (ascending by
    UTC date, newest 60 days), with empty radar dimensions/scores and
    trap distribution because the account-store does not track them yet.
    """
    effective_account = _effective_account_id(account_id, account_id_camel)
    if not effective_account:
        return report_service.get_trend(subject=subject)

    range_key = _validated_range(range)
    canonical_subject = quiz_service.normalize_subject(subject) if subject else None
    data = learning_store.trend(effective_account, subject=canonical_subject, range=range_key)
    attempt_count = data["attempt_count"]
    return {
        "status": "ok",
        "data_source": "account_records" if attempt_count > 0 else "no_records",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "account_id": data["account_id"],
        "subject": canonical_subject or "all",
        "range": data["range"],
        "dimensions": [],
        "scores": [],
        "trap_distribution": [],
        "points": data["points"],
    }
