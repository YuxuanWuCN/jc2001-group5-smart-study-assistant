"""Bounded offline GraphRAG retrieval prototype for Cycle 4.

Owner: Hao Jiang (50106065)

This module builds a deterministic, in-memory concept graph directly from the
curated question bank (``backend.app.data.seed_questions.SEED_QUESTIONS``) and
exposes a bounded 1-hop / 2-hop retrieval path plus a baseline-versus-graph
comparison helper. It performs zero network calls and requires no Neo4j server
or LLM API key.
"""

from __future__ import annotations

import csv
import re
from collections import deque
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from backend.app.data.seed_questions import SEED_QUESTIONS
from backend.app.models.quiz import QuizItem


@dataclass(frozen=True)
class GraphTriple:
    """Single directed edge retrieved from the bounded local knowledge graph."""

    question_id: str
    subject: str
    source_id: str
    source_label: str
    source_type: str
    relation: str
    target_id: str
    target_label: str
    target_type: str
    hop: int

    def format_statement(self) -> str:
        return f"[{self.source_label}] --{self.relation}--> [{self.target_label}]"


@dataclass
class RetrievalResult:
    """Structured result returned by :meth:`BoundedGraphRetriever.retrieve`."""

    query: str
    subject_filter: Optional[str]
    max_hops: int
    matched_question_ids: List[str] = field(default_factory=list)
    matched_nodes: List[str] = field(default_factory=list)
    triples: List[GraphTriple] = field(default_factory=list)
    prerequisites: List[str] = field(default_factory=list)
    trap_titles: List[str] = field(default_factory=list)
    evidence_found: bool = False
    note: str = ""

    def to_dict(self) -> dict:
        data = asdict(self)
        data["statements"] = [t.format_statement() for t in self.triples]
        return data


@dataclass
class BaselineComparison:
    """Side-by-side output for baseline vs. graph-grounded response."""

    question_id: str
    subject: str
    selected_option: str
    is_correct: bool
    baseline_response: str
    graph_augmented_response: str
    retrieved_triple_count: int
    retrieved_statements: List[str]
    prerequisite_cited: str
    evidence_changed_response: bool

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class MmluSubjectRow:
    """One row from ``graphrag_final/final_systematic_report.csv``."""

    subject: str
    base_accuracy: float
    ours_accuracy: float
    delta: float
    outcome: str


def _tokenize(text: str) -> List[str]:
    """Extract lowercase ASCII words and CJK bi-grams/chunks for deterministic matching."""
    if not text:
        return []
    lowered = text.lower()
    ascii_tokens = re.findall(r"[a-z0-9_]{2,}", lowered)
    cjk_runs = re.findall(r"[\u4e00-\u9fff]{2,}", text)
    cjk_tokens: List[str] = []
    for run in cjk_runs:
        cjk_tokens.append(run)
        if len(run) > 2:
            for idx in range(len(run) - 1):
                cjk_tokens.append(run[idx : idx + 2])
    # Preserve order while deduplicating.
    seen: set[str] = set()
    ordered: List[str] = []
    for tok in ascii_tokens + cjk_tokens:
        if tok not in seen:
            seen.add(tok)
            ordered.append(tok)
    return ordered


class BoundedGraphRetriever:
    """Deterministic offline retriever over the shipped StudyGraph subgraphs."""

    def __init__(self, questions: Optional[Sequence[QuizItem]] = None) -> None:
        self._questions: List[QuizItem] = list(
            questions if questions is not None else SEED_QUESTIONS
        )
        self._by_id: Dict[str, QuizItem] = {q.id: q for q in self._questions}
        self._node_index: Dict[str, Dict[str, Tuple[str, str]]] = {}
        self._adj: Dict[str, Dict[str, List[Tuple[str, str]]]] = {}
        self._build_index()

    @property
    def question_count(self) -> int:
        return len(self._questions)

    @property
    def subject_codes(self) -> List[str]:
        return sorted({q.subject for q in self._questions})

    @property
    def total_graph_nodes(self) -> int:
        return sum(len(nodes) for nodes in self._node_index.values())

    @property
    def total_graph_edges(self) -> int:
        return sum(
            len(edges)
            for q_adj in self._adj.values()
            for edges in q_adj.values()
        )

    def _build_index(self) -> None:
        for q in self._questions:
            nodes: Dict[str, Tuple[str, str]] = {}
            adj: Dict[str, List[Tuple[str, str]]] = {}
            if q.graph is not None:
                for node in q.graph.nodes:
                    nodes[node.id] = (node.label, node.type)
                    adj.setdefault(node.id, [])
                for edge in q.graph.edges:
                    if edge.from_node in nodes and edge.to_node in nodes:
                        adj.setdefault(edge.from_node, []).append(
                            (edge.to_node, edge.label)
                        )
            self._node_index[q.id] = nodes
            self._adj[q.id] = adj

    def _score_question(self, q: QuizItem, query_lower: str, tokens: Sequence[str]) -> int:
        parts = [q.id, q.subject, q.tag, q.stem]
        if q.graph is not None:
            parts.append(q.graph.title)
            parts.extend(n.label for n in q.graph.nodes)
        for trap in q.traps.values():
            parts.append(trap.title)
            parts.append(trap.prereq)
        haystack = " ".join(p for p in parts if p).lower()

        score = 0
        if query_lower and query_lower in haystack:
            score += 6
        for tok in tokens:
            if tok in haystack:
                score += 2 if len(tok) >= 3 else 1
        return score

    def retrieve(
        self,
        query: str,
        subject: Optional[str] = None,
        max_hops: int = 1,
        top_k: int = 3,
    ) -> RetrievalResult:
        """Retrieve bounded subgraph triples matching *query*.

        ``max_hops`` is clamped to ``[1, 2]`` to mirror the bounded neighbourhood
        evaluated in the offline GraphRAG pipeline without unbounded expansion.
        """
        clean_query = (query or "").strip()
        bounded_hops = max(1, min(2, int(max_hops)))
        bounded_k = max(1, min(10, int(top_k)))
        norm_subject = subject.strip().lower() if subject else None

        if not clean_query:
            return RetrievalResult(
                query=clean_query,
                subject_filter=norm_subject,
                max_hops=bounded_hops,
                evidence_found=False,
                note="Empty query; no graph evidence retrieved.",
            )

        tokens = _tokenize(clean_query)
        query_lower = clean_query.lower()

        candidates: List[Tuple[int, QuizItem]] = []
        for q in self._questions:
            if norm_subject and q.subject.lower() != norm_subject:
                continue
            score = self._score_question(q, query_lower, tokens)
            if score > 0:
                candidates.append((score, q))

        candidates.sort(key=lambda item: (-item[0], item[1].id))
        selected = [q for _, q in candidates[:bounded_k]]

        if not selected:
            return RetrievalResult(
                query=clean_query,
                subject_filter=norm_subject,
                max_hops=bounded_hops,
                evidence_found=False,
                note=(
                    "No matching concept nodes found in the bounded 17-question graph. "
                    "Retrieval adds no evidence; caller should fall back to non-graph response."
                ),
            )

        matched_nodes: List[str] = []
        triples: List[GraphTriple] = []
        prerequisites: List[str] = []
        trap_titles: List[str] = []

        for q in selected:
            nodes = self._node_index.get(q.id, {})
            adj = self._adj.get(q.id, {})

            # Pick seed nodes whose label matches query tokens; fall back to core nodes.
            seed_ids: List[str] = []
            for nid, (label, ntype) in nodes.items():
                low_label = label.lower()
                if query_lower in low_label or any(tok in low_label for tok in tokens):
                    seed_ids.append(nid)
            if not seed_ids:
                seed_ids = [nid for nid, (_, ntype) in nodes.items() if ntype == "core"]
            if not seed_ids and nodes:
                seed_ids = [next(iter(nodes))]

            for nid in seed_ids:
                label = nodes[nid][0]
                if label not in matched_nodes:
                    matched_nodes.append(label)

            # Bounded BFS across directed (and reverse 1-hop) edges.
            undirected: Dict[str, List[Tuple[str, str, str, str]]] = {}
            for src, edges in adj.items():
                for dst, rel in edges:
                    undirected.setdefault(src, []).append((src, dst, rel, dst))
                    undirected.setdefault(dst, []).append((src, dst, rel, src))

            visited_edges: set[Tuple[str, str, str]] = set()
            queue: deque[Tuple[str, int]] = deque((nid, 0) for nid in seed_ids)
            visited_nodes: set[str] = set(seed_ids)

            while queue:
                curr, depth = queue.popleft()
                if depth >= bounded_hops:
                    continue
                for src, dst, rel, nxt in undirected.get(curr, []):
                    edge_key = (src, rel, dst)
                    if edge_key not in visited_edges:
                        visited_edges.add(edge_key)
                        s_label, s_type = nodes[src]
                        t_label, t_type = nodes[dst]
                        triples.append(
                            GraphTriple(
                                question_id=q.id,
                                subject=q.subject,
                                source_id=src,
                                source_label=s_label,
                                source_type=s_type,
                                relation=rel,
                                target_id=dst,
                                target_label=t_label,
                                target_type=t_type,
                                hop=depth + 1,
                            )
                        )
                    if nxt not in visited_nodes:
                        visited_nodes.add(nxt)
                        queue.append((nxt, depth + 1))

            for trap in q.traps.values():
                if trap.prereq and trap.prereq not in prerequisites:
                    prerequisites.append(trap.prereq)
                if trap.title and trap.title not in trap_titles:
                    trap_titles.append(trap.title)

        return RetrievalResult(
            query=clean_query,
            subject_filter=norm_subject,
            max_hops=bounded_hops,
            matched_question_ids=[q.id for q in selected],
            matched_nodes=matched_nodes,
            triples=triples,
            prerequisites=prerequisites,
            trap_titles=trap_titles,
            evidence_found=len(triples) > 0,
            note=(
                f"Retrieved {len(triples)} directed graph triple(s) across "
                f"{len(selected)} matched question subgraph(s) within {bounded_hops} hop(s)."
            ),
        )

    def compare_baseline_vs_graph(
        self,
        question_id: str,
        selected_option: str,
        max_hops: int = 1,
    ) -> BaselineComparison:
        """Compare a plain baseline answer check against graph-grounded feedback."""
        question = self._by_id.get(question_id)
        if question is None:
            raise KeyError(f"Unknown question_id: {question_id}")

        norm_key = selected_option.strip().upper()
        chosen = next((opt for opt in question.options if opt.key == norm_key), None)
        if chosen is None:
            raise ValueError(f"Unknown option key '{selected_option}' for question '{question_id}'")

        correct_opt = next((opt for opt in question.options if opt.is_correct), None)
        correct_key = correct_opt.key if correct_opt else "?"

        if chosen.is_correct:
            baseline = (
                f"Correct: option {norm_key} matches the keyed answer ({correct_key}). "
                "No graph evidence was required to mark the response."
            )
            retrieval = self.retrieve(question.tag or question.id, subject=question.subject, max_hops=max_hops, top_k=1)
            statements = [t.format_statement() for t in retrieval.triples]
            graph_resp = (
                f"Correct ({norm_key}). Supporting subgraph confirms {len(statements)} relation(s): "
                + ("; ".join(statements[:3]) if statements else "none indexed.")
            )
            return BaselineComparison(
                question_id=question.id,
                subject=question.subject,
                selected_option=norm_key,
                is_correct=True,
                baseline_response=baseline,
                graph_augmented_response=graph_resp,
                retrieved_triple_count=len(statements),
                retrieved_statements=statements,
                prerequisite_cited="",
                evidence_changed_response=len(statements) > 0,
            )

        trap = question.traps.get(chosen.trap_id or "")
        baseline = (
            f"Incorrect: option {norm_key} is wrong (expected {correct_key}). "
            "Without retrieved graph context, feedback stops at binary correctness."
        )

        query = trap.prereq if trap and trap.prereq else (question.tag or question.id)
        retrieval = self.retrieve(query, subject=question.subject, max_hops=max_hops, top_k=1)
        if not retrieval.evidence_found:
            retrieval = self.retrieve(question.id, subject=question.subject, max_hops=max_hops, top_k=1)

        statements = [t.format_statement() for t in retrieval.triples]
        prereq = trap.prereq if trap else ""
        trap_title = trap.title if trap else "Unmapped distractor"

        if statements:
            graph_resp = (
                f"Incorrect ({norm_key}). Distractor maps to '{trap_title}'. "
                f"Prerequisite: {prereq}. "
                f"Retrieved graph evidence ({len(statements)} triple(s)): "
                + "; ".join(statements[:4])
            )
            changed = True
        else:
            graph_resp = (
                f"Incorrect ({norm_key}). Distractor maps to '{trap_title}', "
                "but no graph triples were retrieved for this item; falling back to plain trap note."
            )
            changed = False

        return BaselineComparison(
            question_id=question.id,
            subject=question.subject,
            selected_option=norm_key,
            is_correct=False,
            baseline_response=baseline,
            graph_augmented_response=graph_resp,
            retrieved_triple_count=len(statements),
            retrieved_statements=statements,
            prerequisite_cited=prereq,
            evidence_changed_response=changed,
        )


def load_mmlu_benchmark_summary(csv_path: Optional[Path] = None) -> dict:
    """Parse ``graphrag_final/final_systematic_report.csv`` deterministically."""
    if csv_path is None:
        repo_root = Path(__file__).resolve().parents[3]
        candidate = repo_root / "graphrag_final" / "final_systematic_report.csv"
        csv_path = candidate if candidate.exists() else repo_root / "graphrag（终）" / "final_systematic_report.csv"

    rows: List[MmluSubjectRow] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)  # skip header
        for raw in reader:
            if not raw or len(raw) < 4:
                continue
            subject = raw[0].strip()
            base_acc = float(raw[1])
            ours_acc = float(raw[2])
            delta = float(raw[3])
            if delta > 1e-12:
                outcome = "win"
            elif delta < -1e-12:
                outcome = "loss"
            else:
                outcome = "tie"
            rows.append(
                MmluSubjectRow(
                    subject=subject,
                    base_accuracy=base_acc,
                    ours_accuracy=ours_acc,
                    delta=delta,
                    outcome=outcome,
                )
            )

    wins = [r for r in rows if r.outcome == "win"]
    ties = [r for r in rows if r.outcome == "tie"]
    losses = [r for r in rows if r.outcome == "loss"]
    mean_base = sum(r.base_accuracy for r in rows) / len(rows) if rows else 0.0
    mean_ours = sum(r.ours_accuracy for r in rows) / len(rows) if rows else 0.0
    mean_delta = sum(r.delta for r in rows) / len(rows) if rows else 0.0

    return {
        "source_csv": str(csv_path.name),
        "subject_count": len(rows),
        "wins": len(wins),
        "ties": len(ties),
        "losses": len(losses),
        "mean_base": round(mean_base, 4),
        "mean_ours": round(mean_ours, 4),
        "mean_delta_pp": round(mean_delta * 100.0, 2),
        "best_subject": max(rows, key=lambda r: r.delta).subject if rows else "",
        "worst_subject": min(rows, key=lambda r: r.delta).subject if rows else "",
        "negative_subjects": [
            {"subject": r.subject, "delta_pp": round(r.delta * 100.0, 2)}
            for r in sorted(losses, key=lambda r: r.delta)
        ],
        "rows": [asdict(r) for r in rows],
    }
