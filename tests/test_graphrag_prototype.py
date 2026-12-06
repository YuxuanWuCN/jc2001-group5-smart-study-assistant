"""Automated tests for the Cycle 4 bounded offline GraphRAG retrieval prototype.

Owner: Hao Jiang (50106065)
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from backend.app.services.graphrag_prototype import (
    BoundedGraphRetriever,
    load_mmlu_benchmark_summary,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_bounded_graph_index_matches_shipped_bank():
    retriever = BoundedGraphRetriever()
    assert retriever.question_count == 17
    assert len(retriever.subject_codes) == 9
    assert retriever.total_graph_nodes > 0
    assert retriever.total_graph_edges > 0


def test_retrieve_returns_directed_triples_for_known_concept():
    retriever = BoundedGraphRetriever()
    res = retriever.retrieve("revocation", subject="law", max_hops=1)
    assert res.evidence_found is True
    assert "law_1" in res.matched_question_ids
    assert len(res.triples) >= 2
    assert all(t.hop == 1 for t in res.triples)
    assert all(t.subject == "law" for t in res.triples)


def test_retrieve_hop_limit_is_clamped_and_deterministic():
    retriever = BoundedGraphRetriever()
    first = retriever.retrieve("TLB", subject="cs", max_hops=5)
    second = retriever.retrieve("TLB", subject="cs", max_hops=2)
    assert first.max_hops == 2
    assert first.to_dict() == second.to_dict()


def test_retrieve_empty_and_out_of_domain_queries_degrade_cleanly():
    retriever = BoundedGraphRetriever()
    empty_res = retriever.retrieve("   ")
    assert empty_res.evidence_found is False
    assert empty_res.triples == []

    miss_res = retriever.retrieve("quantum_mechanics_hamiltonian_eigenvalue")
    assert miss_res.evidence_found is False
    assert miss_res.matched_question_ids == []

    mismatch_subject = retriever.retrieve("revocation", subject="cs")
    assert mismatch_subject.evidence_found is False


def test_baseline_vs_graph_comparison_shows_evidence_delta_on_distractor():
    retriever = BoundedGraphRetriever()
    comp = retriever.compare_baseline_vs_graph("law_1", "A")
    assert comp.is_correct is False
    assert comp.evidence_changed_response is True
    assert comp.retrieved_triple_count >= 1
    assert comp.prerequisite_cited != ""
    assert "binary correctness" in comp.baseline_response
    assert "Retrieved graph evidence" in comp.graph_augmented_response


def test_baseline_vs_graph_handles_correct_option_and_invalid_inputs():
    retriever = BoundedGraphRetriever()
    correct = retriever.compare_baseline_vs_graph("law_1", "B")
    assert correct.is_correct is True
    assert "Correct" in correct.baseline_response

    with pytest.raises(KeyError):
        retriever.compare_baseline_vs_graph("nonexistent_q", "A")
    with pytest.raises(ValueError):
        retriever.compare_baseline_vs_graph("law_1", "Z")


def test_mmlu_benchmark_summary_matches_csv_ground_truth():
    summary = load_mmlu_benchmark_summary()
    assert summary["subject_count"] == 12
    assert summary["wins"] == 7
    assert summary["ties"] == 3
    assert summary["losses"] == 2
    assert summary["best_subject"] == "Professional Law"
    assert summary["worst_subject"] == "High School Physics"
    neg_names = {item["subject"] for item in summary["negative_subjects"]}
    assert neg_names == {"High School Physics", "High School Us History"}


def test_cli_script_runs_offline_and_outputs_valid_json():
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "run_graphrag_prototype.py"), "--demo", "--json"],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["graph_stats"]["questions"] == 17
    assert len(data["demo_comparisons"]) == 3
    assert data["mmlu_summary"]["wins"] == 7
    assert all(case["evidence_found"] is False for case in data["non_helpful_cases"])
