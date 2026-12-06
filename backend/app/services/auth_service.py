"""
Student Authentication and Profile Management Service.
Handles student identification, demo account switching, and profile state.
"""

from datetime import datetime
from typing import Dict, List, Optional
from backend.app.models.auth import StudentProfile, AuthResponse, DemoUsersResponse
from backend.app.services.workspace_store import workspace_store
from fastapi import HTTPException


# One password-free sample; personal learners authenticate against SQLite.
DEMO_STUDENTS: List[StudentProfile] = [
    StudentProfile(id="50106070", name="Wu Yuxuan", role="BSc BMIS · Project Manager & Group Lead",
                   avatar="W", preferred_subject="se", subject_label="Software Engineering", streak_days=0)
]

SUBJECT_LABELS: Dict[str, str] = {
    "law": "Civil and Commercial Law",
    "cs": "Computer Architecture",
    "econ": "Econometrics",
    "se": "Software Engineering"
}


class AuthService:
    """Authentication and identity service implementation."""

    @classmethod
    def get_demo_users(cls) -> DemoUsersResponse:
        """Return the single sample account."""
        users = DEMO_STUDENTS
        return DemoUsersResponse(
            status="ok",
            total=len(users),
            data=users
        )

    @classmethod
    def login(cls, student_id: str, password: Optional[str] = None) -> AuthResponse:
        """
        Authenticate by student ID or name.
        Only the sample is password-free. Personal profiles must already exist and authenticate.
        """
        clean_id = student_id.strip() if student_id else ""
        if not clean_id:
            clean_id = "50106070"

        # 1. Match against pre-configured student roster (accepting legacy alias)
        legacy_aliases = {"\u5434\u5b87\u8f69"}
        matched = next(
            (
                s for s in DEMO_STUDENTS
                if s.id.lower() == clean_id.lower()
                or s.name.lower() == clean_id.lower()
                or clean_id in legacy_aliases
            ),
            None
        )

        if matched:
            user = matched
        else:
            row = workspace_store.find_profile(clean_id)
            if not row:
                raise HTTPException(401, "Personal profile not found. Please register a profile first; only the Wu Yuxuan sample supports password-free access.")
            profile = workspace_store.login(row, password or "")
            user = StudentProfile(**profile)
            return AuthResponse(status="ok", message=f"Welcome, {user.name}!", user=user,
                                session_token=workspace_store.issue_session(user.id))

        timestamp = datetime.now().strftime("%Y%m%d%H%M")
        token = f"sess_{user.id}_{timestamp}"

        return AuthResponse(
            status="ok",
            message=f"Welcome back, {user.name}!",
            session_token=token,
            user=user
        )

    @classmethod
    def register(
        cls,
        student_id: str,
        name: str,
        preferred_subject: str = "se",
        password: Optional[str] = None,
        major: str = "Self-directed Study",
        major_en: str = "",
        major_zh: str = "",
    ) -> AuthResponse:
        """Register a newly provisioned student profile."""
        clean_id = student_id.strip() if student_id else ""
        clean_name = name.strip() if name else "New Student"
        reserved = {value.casefold() for student in DEMO_STUDENTS for value in (student.id, student.name)}
        reserved.add("\u5434\u5b87\u8f69")
        if clean_id.casefold() in reserved or clean_name.casefold() in reserved:
            raise HTTPException(409, "This identity is reserved as the demonstration profile. Sign in directly or choose another name.")
        profile = workspace_store.register(clean_id, clean_name, major, password or "", preferred_subject,
                                           major_en=major_en, major_zh=major_zh)
        user = StudentProfile(**profile)
        token = workspace_store.issue_session(user.id)

        return AuthResponse(
            status="ok",
            message=f"Account created successfully for {user.name}.",
            session_token=token,
            user=user
        )
