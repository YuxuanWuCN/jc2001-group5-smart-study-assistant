"""
Report & Learning Telemetry Models
Defines Pydantic schemas for GET /api/reports/summary and GET /api/reports/trend.
Full camelCase / snake_case interoperability via CamelModel.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from pydantic import Field, model_validator
from backend.app.models.common import CamelModel


class WeakPointItem(CamelModel):
    """Represents a diagnosed fragile concept or frequent misconception trap."""
    topic: str = Field(..., description="Core concept or theorem name")
    trap_name: str = Field(..., description="Cognitive distractor trap title")
    trapName: Optional[str] = Field(None, description="CamelCase alias for trap_name")
    fail_count: int = Field(default=1, description="Number of times student fell into this trap")
    failCount: Optional[int] = Field(1, description="CamelCase alias for fail_count")
    severity: str = Field(default="medium", description="Severity level: low, medium, high")
    recommendation: str = Field(default="", description="Targeted revision guidance")

    @model_validator(mode="before")
    @classmethod
    def normalize_aliases(cls, data: Any) -> Any:
        if isinstance(data, dict):
            tn = data.get("trap_name") or data.get("trapName") or ""
            data["trap_name"] = tn
            data["trapName"] = tn

            fc = data.get("fail_count") if "fail_count" in data else data.get("failCount", 1)
            data["fail_count"] = fc
            data["failCount"] = fc
        return data

    @model_validator(mode="after")
    def sync_aliases(self) -> "WeakPointItem":
        self.trapName = self.trap_name
        self.failCount = self.fail_count
        return self


class RecordAttemptRequest(CamelModel):
    """
    Request payload for POST /api/reports/attempts.

    ``CamelModel`` deserializes both spellings, so ``accountId``/``account_id``
    and ``durationMs``/``duration_ms`` are accepted interchangeably.
    """
    account_id: Optional[str] = Field(default=None, description="Owning account id; defaults to the bearer token's account")
    account_name: Optional[str] = Field(default=None, description="Display name stored alongside the attempt")
    item_id: str = Field(..., description="Quiz item / question identifier")
    subject: Optional[str] = Field(default=None, description="Canonical subject code (law, econ, cs, se)")
    correct: bool = Field(..., description="Whether the chosen answer was correct")
    chosen: Optional[str] = Field(default=None, description="Selected option key or answer text")
    source: str = Field(default="quiz", description="Attempt provenance: quiz, review, diagnostic...")
    lang: str = Field(default="en", description="Content language used for the attempt")
    duration_ms: Optional[int] = Field(default=None, description="Time spent on the item in milliseconds")


class RecordedAttemptItem(CamelModel):
    """One persisted practice attempt with snake_case and camelCase keys."""
    id: int = Field(..., description="Auto-increment attempt id")
    account_id: str = Field(..., description="Owning account id")
    accountId: Optional[str] = Field(None, description="CamelCase alias for account_id")
    account_name: Optional[str] = Field(None, description="Display name captured with the attempt")
    accountName: Optional[str] = Field(None, description="CamelCase alias for account_name")
    item_id: str = Field(..., description="Quiz item / question identifier")
    itemId: Optional[str] = Field(None, description="CamelCase alias for item_id")
    subject: Optional[str] = Field(None, description="Canonical subject code")
    correct: bool = Field(..., description="Whether the answer was correct")
    chosen: Optional[str] = Field(None, description="Selected option key or answer text")
    source: str = Field(default="quiz", description="Attempt provenance")
    lang: Optional[str] = Field(None, description="Content language of the attempt")
    duration_ms: Optional[int] = Field(None, description="Time spent on the item in milliseconds")
    durationMs: Optional[int] = Field(None, description="CamelCase alias for duration_ms")
    created_at: str = Field(..., description="UTC ISO-8601 timestamp with seconds precision")
    createdAt: Optional[str] = Field(None, description="CamelCase alias for created_at")

    @model_validator(mode="before")
    @classmethod
    def normalize_aliases(cls, data: Any) -> Any:
        if isinstance(data, dict):
            for snake, camel in [
                ("account_id", "accountId"),
                ("account_name", "accountName"),
                ("item_id", "itemId"),
                ("duration_ms", "durationMs"),
                ("created_at", "createdAt"),
            ]:
                val = data.get(snake) if snake in data else data.get(camel)
                if val is not None:
                    data[snake] = val
                    data[camel] = val
        return data

    @model_validator(mode="after")
    def sync_aliases(self) -> "RecordedAttemptItem":
        self.accountId = self.account_id
        self.accountName = self.account_name
        self.itemId = self.item_id
        self.durationMs = self.duration_ms
        self.createdAt = self.created_at
        return self


class SubjectSummaryItem(CamelModel):
    """Per-subject aggregate inside a Learning Status summary."""
    subject: Optional[str] = Field(None, description="Subject code (null for unattributed attempts)")
    attempt_count: int = Field(default=0, description="Attempts recorded for this subject")
    attemptCount: Optional[int] = Field(None, description="CamelCase alias for attempt_count")
    correct_count: int = Field(default=0, description="Correct attempts for this subject")
    correctCount: Optional[int] = Field(None, description="CamelCase alias for correct_count")
    accuracy_rate: float = Field(default=0.0, description="Accuracy percentage: 0.0 - 100.0")
    accuracyRate: Optional[float] = Field(None, description="CamelCase alias for accuracy_rate")
    last_attempt_at: Optional[str] = Field(None, description="Newest attempt timestamp for this subject")
    lastAttemptAt: Optional[str] = Field(None, description="CamelCase alias for last_attempt_at")

    @model_validator(mode="before")
    @classmethod
    def normalize_aliases(cls, data: Any) -> Any:
        if isinstance(data, dict):
            for snake, camel in [
                ("attempt_count", "attemptCount"),
                ("correct_count", "correctCount"),
                ("accuracy_rate", "accuracyRate"),
                ("last_attempt_at", "lastAttemptAt"),
            ]:
                val = data.get(snake) if snake in data else data.get(camel)
                if val is not None:
                    data[snake] = val
                    data[camel] = val
        return data

    @model_validator(mode="after")
    def sync_aliases(self) -> "SubjectSummaryItem":
        self.attemptCount = self.attempt_count
        self.correctCount = self.correct_count
        self.accuracyRate = self.accuracy_rate
        self.lastAttemptAt = self.last_attempt_at
        return self


class TrendPointItem(CamelModel):
    """One daily bucket of a per-account accuracy trend."""
    date: str = Field(..., description="UTC calendar date (YYYY-MM-DD)")
    attempts: int = Field(default=0, description="Attempts recorded on that date")
    correct_count: int = Field(default=0, description="Correct attempts on that date")
    correctCount: Optional[int] = Field(None, description="CamelCase alias for correct_count")
    accuracy_rate: float = Field(default=0.0, description="Accuracy percentage: 0.0 - 100.0")
    accuracyRate: Optional[float] = Field(None, description="CamelCase alias for accuracy_rate")

    @model_validator(mode="before")
    @classmethod
    def normalize_aliases(cls, data: Any) -> Any:
        if isinstance(data, dict):
            for snake, camel in [
                ("correct_count", "correctCount"),
                ("accuracy_rate", "accuracyRate"),
            ]:
                val = data.get(snake) if snake in data else data.get(camel)
                if val is not None:
                    data[snake] = val
                    data[camel] = val
        return data

    @model_validator(mode="after")
    def sync_aliases(self) -> "TrendPointItem":
        self.correctCount = self.correct_count
        self.accuracyRate = self.accuracy_rate
        return self


class RecordAttemptResponse(CamelModel):
    """Response payload for POST /api/reports/attempts."""
    status: str = Field(default="ok", description="Write status marker")
    attempt: RecordedAttemptItem = Field(..., description="The persisted attempt row")


class ReportSummaryResponse(CamelModel):
    """
    Response payload for GET /api/reports/summary.
    Aggregates overall diagnostic metrics and mastery scores.

    Dual mode: without ``account_id`` the legacy ``seed_baseline`` fixture
    payload is returned; with ``account_id`` the account-record fields (status,
    accountId, range, studyDays, subjects, recentAttempts, ...) are populated.
    """
    subject: Optional[str] = Field(default="all", description="Discipline filter applied (all, econ, cs, law, se)")
    attempt_count: int = Field(default=0, description="Total questions attempted in session")
    attemptCount: Optional[int] = Field(0, description="CamelCase alias for attempt_count")
    correct_count: int = Field(default=0, description="Total correctly answered questions")
    correctCount: Optional[int] = Field(0, description="CamelCase alias for correct_count")
    accuracy_rate: float = Field(default=0.0, description="Accuracy percentage: 0.0 - 100.0")
    accuracyRate: Optional[float] = Field(0.0, description="CamelCase alias for accuracy_rate")
    diagnostic_count: int = Field(default=0, description="Total times misconception diagnosis was triggered")
    diagnosticCount: Optional[int] = Field(0, description="CamelCase alias for diagnostic_count")
    traps_identified: int = Field(default=0, description="Unique distinct distractor traps recognized")
    trapsIdentified: Optional[int] = Field(0, description="CamelCase alias for traps_identified")
    cognitive_score: float = Field(default=50.0, description="Overall evaluated cognitive defense score: 0 - 100")
    cognitiveScore: Optional[float] = Field(50.0, description="CamelCase alias for cognitive_score")
    streak_days: int = Field(default=1, description="Active study streak in days")
    streakDays: Optional[int] = Field(1, description="CamelCase alias for streak_days")
    data_source: str = Field(default="seed_baseline", description="Provenance marker; legacy fixtures use seed_baseline")
    dataSource: Optional[str] = Field("seed_baseline", description="CamelCase alias for data_source")
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat(), description="ISO 8601 generation timestamp")
    generatedAt: Optional[str] = Field(None, description="CamelCase alias for generated_at")
    weak_points: List[WeakPointItem] = Field(default_factory=list, description="Top diagnosed misconception bottlenecks")
    weakPoints: Optional[List[WeakPointItem]] = Field(default_factory=list, description="CamelCase alias for weak_points")
    # --- Account-record mode fields (only present when ?account_id= is supplied) ---
    status: str = Field(default="ok", description="Account-record response status marker")
    account_id: Optional[str] = Field(None, description="Account id whose records were aggregated")
    accountId: Optional[str] = Field(None, description="CamelCase alias for account_id")
    account_name: Optional[str] = Field(None, description="Display name of the account")
    accountName: Optional[str] = Field(None, description="CamelCase alias for account_name")
    range: str = Field(default="all", description="Look-back window applied: 7d, 30d, 90d, all")
    study_days: int = Field(default=0, description="Distinct UTC days with at least one attempt")
    studyDays: Optional[int] = Field(None, description="CamelCase alias for study_days")
    first_attempt_at: Optional[str] = Field(None, description="Oldest attempt timestamp in scope")
    firstAttemptAt: Optional[str] = Field(None, description="CamelCase alias for first_attempt_at")
    last_attempt_at: Optional[str] = Field(None, description="Newest attempt timestamp in scope")
    lastAttemptAt: Optional[str] = Field(None, description="CamelCase alias for last_attempt_at")
    subjects: List[SubjectSummaryItem] = Field(default_factory=list, description="Per-subject aggregates")
    recent_attempts: List[RecordedAttemptItem] = Field(default_factory=list, description="Newest 10 attempts")
    recentAttempts: Optional[List[RecordedAttemptItem]] = Field(default_factory=list, description="CamelCase alias for recent_attempts")

    @model_validator(mode="before")
    @classmethod
    def normalize_summary(cls, data: Any) -> Any:
        if isinstance(data, dict):
            # Sync snake_case & camelCase aliases
            for snake, camel in [
                ("attempt_count", "attemptCount"),
                ("correct_count", "correctCount"),
                ("accuracy_rate", "accuracyRate"),
                ("diagnostic_count", "diagnosticCount"),
                ("traps_identified", "trapsIdentified"),
                ("cognitive_score", "cognitiveScore"),
                ("streak_days", "streakDays"),
                ("data_source", "dataSource"),
                ("generated_at", "generatedAt"),
                ("weak_points", "weakPoints"),
                ("account_id", "accountId"),
                ("account_name", "accountName"),
                ("study_days", "studyDays"),
                ("first_attempt_at", "firstAttemptAt"),
                ("last_attempt_at", "lastAttemptAt"),
                ("recent_attempts", "recentAttempts")
            ]:
                val = data.get(snake) if snake in data else data.get(camel)
                if val is not None:
                    data[snake] = val
                    data[camel] = val
        return data

    @model_validator(mode="after")
    def sync_all(self) -> "ReportSummaryResponse":
        # Mirror each camelCase alias only for fields that were actually
        # supplied.  The GET routes serialize with ``exclude_unset`` so the
        # legacy fixture payload keeps its exact shape while account mode only
        # exposes the account-record fields (no null/zero legacy metrics).
        for snake, camel in [
            ("attempt_count", "attemptCount"),
            ("correct_count", "correctCount"),
            ("accuracy_rate", "accuracyRate"),
            ("diagnostic_count", "diagnosticCount"),
            ("traps_identified", "trapsIdentified"),
            ("cognitive_score", "cognitiveScore"),
            ("streak_days", "streakDays"),
            ("data_source", "dataSource"),
            ("weak_points", "weakPoints"),
            ("account_id", "accountId"),
            ("account_name", "accountName"),
            ("study_days", "studyDays"),
            ("first_attempt_at", "firstAttemptAt"),
            ("last_attempt_at", "lastAttemptAt"),
            ("recent_attempts", "recentAttempts"),
        ]:
            if snake in self.model_fields_set:
                setattr(self, camel, getattr(self, snake))
        if "generated_at" in self.model_fields_set:
            self.generatedAt = self.generated_at or datetime.now(timezone.utc).isoformat()
        return self


class TrapDistributionItem(CamelModel):
    """Distribution of errors across misconception categories."""
    trap_name: str = Field(..., description="Trap name")
    trapName: Optional[str] = Field(None, description="CamelCase alias for trap_name")
    subject: str = Field(..., description="Subject code")
    count: int = Field(default=1, description="Trigger count")

    @model_validator(mode="before")
    @classmethod
    def normalize_aliases(cls, data: Any) -> Any:
        if isinstance(data, dict):
            tn = data.get("trap_name") or data.get("trapName") or ""
            data["trap_name"] = tn
            data["trapName"] = tn
        return data

    @model_validator(mode="after")
    def sync_aliases(self) -> "TrapDistributionItem":
        self.trapName = self.trap_name
        return self


class ReportTrendResponse(CamelModel):
    """
    Response payload for GET /api/reports/trend.
    Provides multi-dimensional radar scores and misconception frequency distribution.
    """
    subject: Optional[str] = Field(default="all", description="Discipline filter applied")
    dimensions: List[str] = Field(
        default_factory=lambda: [
            "Basic Recall",
            "Trap Defense",
            "Deductive Synthesis",
            "Boundary Migration",
            "Domain Breadth"
        ],
        description="Radar dimension labels"
    )
    scores: List[float] = Field(
        default_factory=lambda: [75.0, 68.0, 82.0, 70.0, 85.0],
        description="Radar scores corresponding to each dimension (0 - 100)"
    )
    trap_distribution: List[TrapDistributionItem] = Field(
        default_factory=list,
        description="Frequency breakdown across cognitive traps"
    )
    trapDistribution: Optional[List[TrapDistributionItem]] = Field(
        default_factory=list,
        description="CamelCase alias for trap_distribution"
    )
    data_source: str = Field(default="seed_baseline", description="Data provenance marker")
    dataSource: Optional[str] = Field("seed_baseline", description="CamelCase alias for data_source")
    generated_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 generation timestamp"
    )
    generatedAt: Optional[str] = Field(None, description="CamelCase alias for generated_at")
    # --- Account-record mode fields (only present when ?account_id= is supplied) ---
    status: str = Field(default="ok", description="Account-record response status marker")
    account_id: Optional[str] = Field(None, description="Account id whose records were aggregated")
    accountId: Optional[str] = Field(None, description="CamelCase alias for account_id")
    range: str = Field(default="all", description="Look-back window applied: 7d, 30d, 90d, all")
    points: List[TrendPointItem] = Field(
        default_factory=list,
        description="Daily accuracy buckets ascending by UTC date (newest 60 max)"
    )

    @model_validator(mode="before")
    @classmethod
    def normalize_trend(cls, data: Any) -> Any:
        if isinstance(data, dict):
            for snake, camel in [
                ("account_id", "accountId"),
            ]:
                val = data.get(snake) if snake in data else data.get(camel)
                if val is not None:
                    data[snake] = val
                    data[camel] = val

            td = data.get("trap_distribution") if "trap_distribution" in data else data.get("trapDistribution", [])
            data["trap_distribution"] = td
            data["trapDistribution"] = td

            ds = data.get("data_source") if "data_source" in data else data.get("dataSource", "seed_baseline")
            data["data_source"] = ds
            data["dataSource"] = ds

            ga = data.get("generated_at") or data.get("generatedAt") or datetime.now(timezone.utc).isoformat()
            data["generated_at"] = ga
            data["generatedAt"] = ga
        return data

    @model_validator(mode="after")
    def sync_trend(self) -> "ReportTrendResponse":
        self.trapDistribution = self.trap_distribution
        self.dataSource = self.data_source
        self.generatedAt = self.generated_at
        # Mirror the account alias only when supplied, preserving the legacy
        # fixture payload shape for ?account_id-less requests.
        if "account_id" in self.model_fields_set:
            self.accountId = self.account_id
        return self
