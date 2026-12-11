"""Multidimensional paper qualification, Pareto frontier selection, and distractor checks."""

from __future__ import annotations

from typing import Sequence

from .models import QualificationScore


PARETO_AXES = (
    "relevance",
    "transferability",
    "novelty_to_us",
    "scientific_usefulness",
    "feasibility",
    "contradictory_value",
    "experimental_usefulness",
    "theoretical_usefulness",
    "evidence_confidence",
)


def compute_pareto_frontier(scores: Sequence[QualificationScore]) -> set[str]:
    """Identify non-dominated papers across core qualification axes.

    Ensures a high-novelty, high-theory, or high-contradiction paper is never discarded simply
    because a weighted average favors immediately executable papers.
    """
    vectors = {
        s.paper_id: (
            s.relevance,
            s.transferability,
            s.novelty_to_us,
            s.scientific_usefulness,
            s.feasibility,
            s.contradictory_value,
            s.experimental_usefulness,
            s.theoretical_usefulness,
            s.evidence_confidence,
        )
        for s in scores
    }
    pareto_ids: set[str] = set()
    ids = list(vectors.keys())
    for pid in ids:
        v = vectors[pid]
        dominated = False
        for other_id in ids:
            if other_id == pid:
                continue
            ov = vectors[other_id]
            if all(o >= x for o, x in zip(ov, v)) and any(o > x for o, x in zip(ov, v)):
                dominated = True
                break
        if not dominated:
            pareto_ids.add(pid)
    return pareto_ids


def check_card_completeness(
    title: str,
    abstract: str,
    transferable_component: str,
    structural_connection: str,
) -> tuple[str, str]:
    """Lightweight, UNVALIDATED card-schema completeness check (NOT a scientific relevance classifier).

    Audited in RADAR-002: this function only inspects local field lengths and coarse title/abstract
    keywords ("survey", "overview", "benchmark leaderboard"). It does NOT independently measure
    scientific validity, Dr-CiK confounder risk, or true research usefulness, and must never be
    reported as a validated relevance or distractor metric.
    """
    text = f"{title} {abstract}".lower()
    has_method = len((transferable_component or "").strip()) >= 30
    has_structure = len((structural_connection or "").strip()) >= 40
    is_survey_or_leaderboard = any(
        k in text for k in ("survey", "overview", "benchmark leaderboard")
    )

    if not has_method or not has_structure:
        return "high", "Schema incomplete: lacks >=30-char transferable component or >=40-char structural connection."
    if is_survey_or_leaderboard:
        return "medium", "Unvalidated keyword flag: survey/overview/leaderboard framing; manually verify concrete transfer."
    return "low", "Schema fields populated (unvalidated prose-length check only; not a relevance proof)."


def assess_distractor_risk(
    title: str,
    abstract: str,
    transferable_component: str,
    structural_connection: str,
) -> tuple[str, str]:
    """Backward-compatible alias for `check_card_completeness` (unvalidated schema check)."""
    return check_card_completeness(title, abstract, transferable_component, structural_connection)

