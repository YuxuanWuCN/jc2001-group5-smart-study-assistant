"""Per-account practice-attempt records for the Learning Status report.

The Learning Status module (``#view-report``) used to render static fixture
data.  This module stores every practice attempt against the signed-in
account so the report endpoints can return that account's real aggregates.

Rows live in the same SQLite database as the personal workspace
(``<repo>/.local/workspace.sqlite3`` by default) — reusing
:attr:`workspace_store.path` keeps one data file per installation instead of
creating a stray second database.

All public functions return plain snake_case dicts; the FastAPI response
models add the camelCase aliases when serializing.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterator, List, Optional, Tuple

from backend.app.services.workspace_store import workspace_store

# Range keyword -> look-back window in days ("all" means no cutoff).
RANGE_DAYS = {"7d": 7, "30d": 30, "90d": 90, "all": None}

# Subject values that mean "no subject filter".
ALL_SUBJECTS = {"", "all", "global", "total", "全部"}

# One row per attempt.  ``created_at`` is an ISO-8601 UTC string so string
# comparison (substr/ordering) stays chronological.
SCHEMA = """
CREATE TABLE IF NOT EXISTS learning_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id TEXT NOT NULL,
    account_name TEXT,
    item_id TEXT NOT NULL,
    subject TEXT,
    correct INTEGER NOT NULL,
    chosen TEXT,
    source TEXT NOT NULL DEFAULT 'quiz',
    lang TEXT,
    duration_ms INTEGER,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_learning_attempts_account
    ON learning_attempts(account_id, created_at);
"""

ATTEMPT_COLUMNS = (
    "id, account_id, account_name, item_id, subject, correct, "
    "chosen, source, lang, duration_ms, created_at"
)


def _timestamp() -> str:
    """Current UTC time as ISO-8601 with seconds precision."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _normalize_range(value: Optional[str]) -> str:
    """Validate a range keyword and return it normalized (raises ValueError)."""
    key = (value or "all").strip().lower()
    if key not in RANGE_DAYS:
        raise ValueError("range must be one of: 7d, 30d, 90d, all")
    return key


def _subject_scope(subject: Optional[str]) -> Optional[str]:
    """Collapse 'all'-like subject values to ``None`` so no subject filter runs."""
    if not subject:
        return None
    cleaned = subject.strip()
    if cleaned.lower() in ALL_SUBJECTS:
        return None
    return cleaned


def _accuracy(correct: int, attempts: int) -> float:
    """Accuracy percentage rounded to one decimal (0.0 when no attempts)."""
    if not attempts:
        return 0.0
    return round((correct / attempts) * 100.0, 1)


def _row_to_attempt(row: sqlite3.Row) -> dict:
    """Convert an attempts row into a snake_case dict with a JSON bool."""
    return {
        "id": int(row["id"]),
        "account_id": row["account_id"],
        "account_name": row["account_name"],
        "item_id": row["item_id"],
        "subject": row["subject"],
        "correct": bool(row["correct"]),
        "chosen": row["chosen"],
        "source": row["source"],
        "lang": row["lang"],
        "duration_ms": row["duration_ms"],
        "created_at": row["created_at"],
    }


class LearningRecordStore:
    """SQLite-backed store for one row per practice attempt.

    The schema is created lazily on the first query so importing the store
    never touches the filesystem; construction only prepares the directory.
    Schema creation is idempotent (``CREATE TABLE/INDEX IF NOT EXISTS``).
    """

    def __init__(self, path: Optional[Path] = None) -> None:
        # Default to the workspace database so personal data stays in one file.
        self.path = Path(path) if path is not None else workspace_store.path
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self._schema_ready = False

    # ------------------------------------------------------------------
    # Connection / schema helpers
    # ------------------------------------------------------------------
    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Yield a committed SQLite connection with the schema guaranteed."""
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        try:
            self._ensure_schema(db)
            with db:
                yield db
        finally:
            db.close()

    def _ensure_schema(self, db: sqlite3.Connection) -> None:
        """Create the table/index once per store instance (idempotent anyway)."""
        if self._schema_ready:
            return
        db.executescript(SCHEMA)
        self._schema_ready = True

    def _scope(
        self,
        account_id: str,
        subject: Optional[str],
        range_key: str,
    ) -> Tuple[str, List[object]]:
        """Build the shared ``WHERE`` clause; account id is always mandatory."""
        clauses = ["account_id = ?"]
        params: List[object] = [account_id]
        if subject is not None:
            clauses.append("lower(COALESCE(subject, '')) = lower(?)")
            params.append(subject)
        days = RANGE_DAYS[range_key]
        if days is not None:
            cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat(
                timespec="seconds"
            )
            clauses.append("created_at >= ?")
            params.append(cutoff)
        return " AND ".join(clauses), params

    # ------------------------------------------------------------------
    # Writes
    # ------------------------------------------------------------------
    def record_attempt(
        self,
        account_id: str,
        item_id: str,
        subject: Optional[str] = None,
        correct: bool = True,
        chosen: Optional[str] = None,
        source: str = "quiz",
        lang: str = "en",
        duration_ms: Optional[int] = None,
        account_name: Optional[str] = None,
    ) -> dict:
        """Insert one attempt and return the stored row as a snake_case dict.

        Raises ``ValueError`` when ``account_id`` or ``item_id`` is blank.
        """
        account_id = (account_id or "").strip()
        item_id = (item_id or "").strip()
        if not account_id or not item_id:
            raise ValueError("account_id and item_id are required")
        cleaned_name = (account_name or "").strip() or None
        cleaned_subject = (subject or "").strip() or None
        cleaned_chosen = (chosen or "").strip() or None
        cleaned_source = (source or "").strip() or "quiz"
        cleaned_lang = (lang or "").strip() or "en"
        created_at = _timestamp()
        with self.connect() as db:
            cursor = db.execute(
                """INSERT INTO learning_attempts
                       (account_id, account_name, item_id, subject, correct,
                        chosen, source, lang, duration_ms, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    account_id,
                    cleaned_name,
                    item_id,
                    cleaned_subject,
                    1 if correct else 0,
                    cleaned_chosen,
                    cleaned_source,
                    cleaned_lang,
                    duration_ms,
                    created_at,
                ),
            )
            attempt_id = int(cursor.lastrowid)
        return {
            "id": attempt_id,
            "account_id": account_id,
            "account_name": cleaned_name,
            "item_id": item_id,
            "subject": cleaned_subject,
            "correct": bool(correct),
            "chosen": cleaned_chosen,
            "source": cleaned_source,
            "lang": cleaned_lang,
            "duration_ms": duration_ms,
            "created_at": created_at,
        }

    def clear(self, account_id: Optional[str] = None) -> int:
        """Delete every attempt (or only one account's); return rows removed.

        Intended for tests and local resets, not for the public HTTP API.
        """
        with self.connect() as db:
            if account_id is None:
                cursor = db.execute("DELETE FROM learning_attempts")
            else:
                cleaned = (account_id or "").strip()
                if not cleaned:
                    raise ValueError("account_id must not be blank")
                cursor = db.execute(
                    "DELETE FROM learning_attempts WHERE account_id = ?",
                    (cleaned,),
                )
            return int(cursor.rowcount)

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------
    def summary(
        self,
        account_id: str,
        subject: Optional[str] = None,
        range: str = "all",
    ) -> dict:
        """Aggregate one account's attempts (optionally by subject/time range)."""
        account_id = (account_id or "").strip()
        if not account_id:
            raise ValueError("account_id is required")
        range_key = _normalize_range(range)
        scoped_subject = _subject_scope(subject)
        where, params = self._scope(account_id, scoped_subject, range_key)

        with self.connect() as db:
            totals = db.execute(
                f"""SELECT COUNT(*) AS attempt_count,
                           COALESCE(SUM(correct), 0) AS correct_count,
                           COUNT(DISTINCT substr(created_at, 1, 10)) AS study_days,
                           MIN(created_at) AS first_attempt_at,
                           MAX(created_at) AS last_attempt_at
                    FROM learning_attempts
                    WHERE {where}""",
                params,
            ).fetchone()
            subject_rows = db.execute(
                f"""SELECT subject,
                           COUNT(*) AS attempt_count,
                           COALESCE(SUM(correct), 0) AS correct_count,
                           MAX(created_at) AS last_attempt_at
                    FROM learning_attempts
                    WHERE {where}
                    GROUP BY subject""",
                params,
            ).fetchall()
            recent_rows = db.execute(
                f"""SELECT {ATTEMPT_COLUMNS}
                    FROM learning_attempts
                    WHERE {where}
                    ORDER BY created_at DESC, id DESC
                    LIMIT 10""",
                params,
            ).fetchall()
            # Reported as a convenience so the API/model can echo a name even
            # when the subject filter hides the newest attempt.
            name_row = db.execute(
                f"""SELECT account_name
                    FROM learning_attempts
                    WHERE {where} AND account_name IS NOT NULL AND account_name <> ''
                    ORDER BY created_at DESC, id DESC
                    LIMIT 1""",
                params,
            ).fetchone()

        attempt_count = int(totals["attempt_count"])
        correct_count = int(totals["correct_count"])
        subject_items = []
        for row in subject_rows:
            count = int(row["attempt_count"])
            row_correct = int(row["correct_count"])
            subject_items.append(
                {
                    "subject": row["subject"],
                    "attempt_count": count,
                    "correct_count": row_correct,
                    "accuracy_rate": _accuracy(row_correct, count),
                    "last_attempt_at": row["last_attempt_at"],
                }
            )
        # Python sort keeps cross-database behaviour explicit: most practised
        # subjects first, then alphabetical for stable ordering.
        subject_items.sort(
            key=lambda item: (-item["attempt_count"], item["subject"] or "")
        )
        return {
            "account_id": account_id,
            "account_name": name_row["account_name"] if name_row else None,
            "range": range_key,
            "attempt_count": attempt_count,
            "correct_count": correct_count,
            "accuracy_rate": _accuracy(correct_count, attempt_count),
            "study_days": int(totals["study_days"]),
            "first_attempt_at": totals["first_attempt_at"],
            "last_attempt_at": totals["last_attempt_at"],
            "subjects": subject_items,
            "recent_attempts": [_row_to_attempt(row) for row in recent_rows],
        }

    def trend(
        self,
        account_id: str,
        subject: Optional[str] = None,
        range: str = "all",
    ) -> dict:
        """Daily attempt buckets for one account, ascending by UTC date."""
        account_id = (account_id or "").strip()
        if not account_id:
            raise ValueError("account_id is required")
        range_key = _normalize_range(range)
        scoped_subject = _subject_scope(subject)
        where, params = self._scope(account_id, scoped_subject, range_key)

        with self.connect() as db:
            rows = db.execute(
                f"""SELECT substr(created_at, 1, 10) AS date,
                           COUNT(*) AS attempts,
                           COALESCE(SUM(correct), 0) AS correct_count
                    FROM learning_attempts
                    WHERE {where}
                    GROUP BY date
                    ORDER BY date ASC""",
                params,
            ).fetchall()

        points = []
        for row in rows:
            attempts = int(row["attempts"])
            correct = int(row["correct_count"])
            points.append(
                {
                    "date": row["date"],
                    "attempts": attempts,
                    "correct_count": correct,
                    "accuracy_rate": _accuracy(correct, attempts),
                }
            )
        # Keep the payload bounded for long histories: newest 60 day buckets.
        points = points[-60:]
        return {
            "account_id": account_id,
            "range": range_key,
            "attempt_count": sum(item["attempts"] for item in points),
            "correct_count": sum(item["correct_count"] for item in points),
            "points": points,
        }


# Module-level singleton: the router calls these functions so tests can swap
# the store instance wholesale (mirrors ``report_service`` / ``workspace_store``).
learning_records = LearningRecordStore()


def record_attempt(
    account_id: str,
    item_id: str,
    subject: Optional[str] = None,
    correct: bool = True,
    chosen: Optional[str] = None,
    source: str = "quiz",
    lang: str = "en",
    duration_ms: Optional[int] = None,
    account_name: Optional[str] = None,
) -> dict:
    """Module-level wrapper around :meth:`LearningRecordStore.record_attempt`."""
    return learning_records.record_attempt(
        account_id,
        item_id,
        subject=subject,
        correct=correct,
        chosen=chosen,
        source=source,
        lang=lang,
        duration_ms=duration_ms,
        account_name=account_name,
    )


def summary(
    account_id: str,
    subject: Optional[str] = None,
    range: str = "all",
) -> dict:
    """Module-level wrapper around :meth:`LearningRecordStore.summary`."""
    return learning_records.summary(account_id, subject=subject, range=range)


def trend(
    account_id: str,
    subject: Optional[str] = None,
    range: str = "all",
) -> dict:
    """Module-level wrapper around :meth:`LearningRecordStore.trend`."""
    return learning_records.trend(account_id, subject=subject, range=range)


def clear(account_id: Optional[str] = None) -> int:
    """Module-level wrapper around :meth:`LearningRecordStore.clear`."""
    return learning_records.clear(account_id)
