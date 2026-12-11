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


def assess_distractor_risk(
    title: str,
    abstract: str,
    transferable_component: str,
    structural_connection: str,
) -> tuple[str, str]:
    """Dr-CiK-inspired confounder check: detect superficial keyword matches lacking transfer structure."""
    text = f"{title} {abstract}".lower()
    has_method = len((transferable_component or "").strip()) >= 30
    has_structure = len((structural_connection or "").strip()) >= 40
    buzzword_only = any(k in text for k in ("survey", "overview", "benchmark leaderboard")) and not has_method

    if not has_method or not has_structure:
        return "high", "Lacks concrete transferable mechanism or specific structural mapping."
    if buzzword_only:
        return "medium", "Broad survey/leaderboard framing; verify concrete methodological transfer."
    return "low", "Concrete transferable component and structural connection identified."
