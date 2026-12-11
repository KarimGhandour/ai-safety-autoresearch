"""Human feedback logging and chronological validation utilities (Prompt Section 11)."""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Any, Optional

from .models import DELAYED_OUTCOME_EVENTS, USEFULNESS_LABELS
from .storage import RadarStore, append_jsonl


def record_human_feedback(
    store: RadarStore,
    decision_log_path: str,
    labels: list[str],
    reason: str,
    opportunity_id: Optional[str] = None,
    paper_id: Optional[str] = None,
    delayed_outcome: Optional[str] = None,
    reviewer: str = "Karim Ghandour",
) -> dict[str, Any]:
    """Persist structured usefulness labels and optional delayed research outcomes."""
    invalid_labels = [lb for lb in labels if lb not in USEFULNESS_LABELS]
    if invalid_labels:
        raise ValueError(f"Unknown usefulness labels: {invalid_labels}. Valid: {USEFULNESS_LABELS}")
    if delayed_outcome and delayed_outcome not in DELAYED_OUTCOME_EVENTS:
        raise ValueError(f"Unknown delayed outcome: {delayed_outcome}. Valid: {DELAYED_OUTCOME_EVENTS}")

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    fid = "FB-" + hashlib.sha1(f"{opportunity_id}|{paper_id}|{now_iso}|{reason}".encode()).hexdigest()[:10]
    store.add_feedback(
        feedback_id=fid,
        opportunity_id=opportunity_id,
        paper_id=paper_id,
        labels=labels,
        reason=reason,
        reviewer=reviewer,
        recorded_at=now_iso,
        delayed_outcome=delayed_outcome,
    )
    # Update opportunity status when actionable label is applied
    if opportunity_id:
        if "worth_implementing" in labels:
            store.conn.execute("UPDATE opportunities SET status = ? WHERE opportunity_id = ?", ("selected_for_experimentation", opportunity_id))
        elif "worth_deep_reading" in labels:
            store.conn.execute("UPDATE opportunities SET status = ? WHERE opportunity_id = ?", ("selected_for_deep_reading", opportunity_id))
        elif "not_relevant" in labels:
            store.conn.execute("UPDATE opportunities SET status = ? WHERE opportunity_id = ?", ("rejected", opportunity_id))
    store.commit()

    record = {
        "feedback_id": fid,
        "opportunity_id": opportunity_id,
        "paper_id": paper_id,
        "labels": labels,
        "delayed_outcome": delayed_outcome,
        "reason": reason,
        "reviewer": reviewer,
        "recorded_at": now_iso,
    }
    append_jsonl(decision_log_path, [record])
    return record


def build_chronological_snapshot(store: RadarStore, boundary_iso: str) -> dict[str, Any]:
    """Export leakage-free feature snapshot admissible at timestamp boundary_iso."""
    events = store.admissible_events_at(boundary_iso)
    by_paper: dict[str, list[dict[str, Any]]] = {}
    for ev in events:
        by_paper.setdefault(ev["paper_id"], []).append(ev)
    return {
        "boundary_iso": boundary_iso,
        "total_admissible_events": len(events),
        "papers_with_events": len(by_paper),
        "events_by_paper": by_paper,
    }
