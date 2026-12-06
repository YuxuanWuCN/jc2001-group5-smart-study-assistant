"""
Legacy report fixtures for development and API compatibility.
These values are not derived from a user session or personal learning records.
"""

from typing import Optional, List, Dict, Any
from datetime import datetime, timezone

from backend.app.models.report import (
    ReportSummaryResponse,
    ReportTrendResponse,
    WeakPointItem,
    TrapDistributionItem
)
from backend.app.services.quiz_service import quiz_service, SUBJECT_ALIASES
from backend.app.data.seed_questions import SEED_QUESTIONS


# Subject specific curriculum baselines (Domain Topics & Curated Diagnostic Recommendations)
DISCIPLINE_METADATA: Dict[str, Dict[str, Any]] = {
    "law": {
        "title": "Civil and Commercial Law",
        "radar": [88.0, 75.0, 82.0, 70.0, 80.0],
        "weak_points": [
            WeakPointItem(
                topic="Civil Code Art. 152 · Preclusive period of revocation right",
                trap_name="Preclusive period confused with limitation period interruption",
                fail_count=3,
                severity="high",
                recommendation="Distinguish the fixed preclusive period of formative rights from suspensible limitation periods."
            ),
            WeakPointItem(
                topic="Property Transfers · Elements of bona fide acquisition",
                trap_name="Entrusted property vs. lost property misattribution",
                fail_count=2,
                severity="medium",
                recommendation="Contrast legal remedies for lost goods versus items voluntarily entrusted via lease."
            )
        ]
    },
    "econ": {
        "title": "Econometrics and Intermediate Microeconomics",
        "radar": [85.0, 78.0, 90.0, 68.0, 84.0],
        "weak_points": [
            WeakPointItem(
                topic="Endogeneity · Omitted-variable bias (OVB)",
                trap_name="Conflating omitted-variable bias with multicollinearity",
                fail_count=3,
                severity="high",
                recommendation="Review Gauss-Markov exogeneity assumptions versus collinearity variance inflation."
            ),
            WeakPointItem(
                topic="Price elasticity of demand and total revenue",
                trap_name="Reversed sign between elasticity magnitude and price-cut revenue",
                fail_count=2,
                severity="medium",
                recommendation="Apply the marginal revenue identity MR = P(1 - 1/|Ed|)."
            )
        ]
    },
    "cs": {
        "title": "Computer Architecture",
        "radar": [92.0, 80.0, 85.0, 75.0, 88.0],
        "weak_points": [
            WeakPointItem(
                topic="Instruction-level parallelism · Tomasulo dynamic scheduling",
                trap_name="Reservation-station register renaming confused with ROB commit order",
                fail_count=2,
                severity="high",
                recommendation="Separate WAW/WAR renaming at reservation stations from in-order commit via the ROB."
            ),
            WeakPointItem(
                topic="Cache coherence · MESI protocol",
                trap_name="Omitted invalidate broadcasts and Shared transitions",
                fail_count=1,
                severity="low",
                recommendation="Trace the bus-snooping state transitions under read misses and write upgrades."
            )
        ]
    },
    "se": {
        "title": "Software Engineering & UML 2.5",
        "radar": [86.0, 82.0, 84.0, 78.0, 90.0],
        "weak_points": [
            WeakPointItem(
                topic="UML 2.5 Use-Case Modelling · Include and extend relationships",
                trap_name="Confusing <<include>> mandatory steps with <<extend>> optional increments",
                fail_count=3,
                severity="high",
                recommendation="Remember that <<include>> is required by the base flow whereas <<extend>> triggers conditionally at extension points."
            ),
            WeakPointItem(
                topic="Agile prioritisation and MoSCoW traceability",
                trap_name="Blurring Must-Have and Should-Have scope boundaries",
                fail_count=1,
                severity="low",
                recommendation="Anchor MVP commitments against verifiable acceptance criteria and Sommerville requirements validation checks."
            )
        ]
    }
}


class ReportService:
    """Serve explicitly labeled sample summaries and radar values."""

    def get_summary(self, subject: Optional[str] = None) -> ReportSummaryResponse:
        """
        Generate aggregate learning summary report.
        Supports discipline filtering or overall aggregate.
        """
        now_iso = datetime.now(timezone.utc).isoformat()
        
        # 1. Handle case with no filter or "all"
        if not subject or subject.strip().lower() in ["all", "global", "total", "全部"]:
            all_weak_points: List[WeakPointItem] = []
            for meta in DISCIPLINE_METADATA.values():
                all_weak_points.extend(meta["weak_points"])

            return ReportSummaryResponse(
                subject="all",
                attempt_count=18,
                correct_count=14,
                accuracy_rate=77.8,
                diagnostic_count=4,
                traps_identified=9,
                cognitive_score=86.5,
                streak_days=5,
                data_source="seed_baseline",
                generated_at=now_iso,
                weak_points=all_weak_points[:4]
            )

        # 2. Normalize subject alias
        canonical = quiz_service.normalize_subject(subject)
        
        # 3. Known subject match
        if canonical in DISCIPLINE_METADATA:
            meta = DISCIPLINE_METADATA[canonical]
            return ReportSummaryResponse(
                subject=canonical,
                attempt_count=5,
                correct_count=4,
                accuracy_rate=80.0,
                diagnostic_count=1,
                traps_identified=len(meta["weak_points"]),
                cognitive_score=85.0,
                streak_days=5,
                data_source="seed_baseline",
                generated_at=now_iso,
                weak_points=meta["weak_points"]
            )

        # 4. Unknown/adversarial subject graceful zero-state fallback (Never throw 500)
        return ReportSummaryResponse(
            subject=canonical or str(subject),
            attempt_count=0,
            correct_count=0,
            accuracy_rate=0.0,
            diagnostic_count=0,
            traps_identified=0,
            cognitive_score=50.0,
            streak_days=0,
            data_source="seed_baseline",
            generated_at=now_iso,
            weak_points=[]
        )

    def get_trend(self, subject: Optional[str] = None) -> ReportTrendResponse:
        """
        Generate multi-dimensional radar scores and misconception distribution.
        """
        now_iso = datetime.now(timezone.utc).isoformat()
        dim_labels = [
            "Basic Recall",
            "Trap Defense",
            "Deductive Synthesis",
            "Boundary Migration",
            "Domain Breadth"
        ]

        # Case 1: Overall global
        if not subject or subject.strip().lower() in ["all", "global", "total", "overall"]:
            return ReportTrendResponse(
                subject="all",
                dimensions=dim_labels,
                scores=[86.0, 77.8, 85.5, 72.0, 85.0],
                trap_distribution=[
                    TrapDistributionItem(trap_name="Preclusive period vs. limitation period", subject="law", count=3),
                    TrapDistributionItem(trap_name="Omitted-variable bias vs. multicollinearity", subject="econ", count=3),
                    TrapDistributionItem(trap_name="UML <<include>> vs. <<extend>> confusion", subject="se", count=3),
                    TrapDistributionItem(trap_name="Reservation station vs. ROB responsibility", subject="cs", count=2),
                    TrapDistributionItem(trap_name="Entrusted vs. escaped goods acquisition", subject="law", count=2),
                ],
                data_source="seed_baseline",
                generated_at=now_iso
            )

        # Case 2: Specific subject
        canonical = quiz_service.normalize_subject(subject)
        if canonical in DISCIPLINE_METADATA:
            meta = DISCIPLINE_METADATA[canonical]
            traps = [
                TrapDistributionItem(trap_name=wp.trap_name, subject=canonical, count=wp.fail_count)
                for wp in meta["weak_points"]
            ]
            return ReportTrendResponse(
                subject=canonical,
                dimensions=dim_labels,
                scores=meta["radar"],
                trap_distribution=traps,
                data_source="seed_baseline",
                generated_at=now_iso
            )

        # Case 3: Unknown subject boundary handling (Neutral baseline 50.0 across all dimensions)
        return ReportTrendResponse(
            subject=canonical or str(subject),
            dimensions=dim_labels,
            scores=[50.0, 50.0, 50.0, 50.0, 50.0],
            trap_distribution=[],
            data_source="seed_baseline",
            generated_at=now_iso
        )


# Global singleton instance
report_service = ReportService()
