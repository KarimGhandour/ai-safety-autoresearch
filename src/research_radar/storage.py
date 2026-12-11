"""Persistent SQLite knowledge graph and append-only JSONL ledger storage."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Iterable, Optional

from .models import (
    BridgeEdge,
    MultiPaperSynthesis,
    OpportunityCard,
    PaperEvent,
    PaperRecord,
    QualificationScore,
    ScientificRepresentation,
    WorkshopRecord,
)


SCHEMA_SQL = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS papers (
    paper_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    norm_title TEXT NOT NULL,
    authors_json TEXT NOT NULL,
    affiliations_json TEXT NOT NULL,
    year INTEGER,
    venue TEXT,
    track TEXT,
    decision TEXT,
    domain TEXT,
    discovery_category TEXT,
    icml_track TEXT,
    abstract TEXT,
    doi TEXT,
    arxiv_id TEXT,
    arxiv_version TEXT,
    openreview_id TEXT,
    openalex_id TEXT,
    neurips_id TEXT,
    paper_url TEXT,
    code_url TEXT,
    dataset_url TEXT,
    discovery_source TEXT,
    acquired_at TEXT,
    evidence_level TEXT,
    citation_count INTEGER,
    keywords_json TEXT,
    themes_json TEXT,
    raw_metadata_json TEXT
);

CREATE INDEX IF NOT EXISTS idx_papers_norm_title ON papers(norm_title);
CREATE INDEX IF NOT EXISTS idx_papers_category ON papers(discovery_category);
CREATE INDEX IF NOT EXISTS idx_papers_year ON papers(year);

CREATE TABLE IF NOT EXISTS paper_events (
    event_id TEXT PRIMARY KEY,
    paper_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    event_timestamp TEXT NOT NULL,
    timestamp_precision TEXT NOT NULL,
    event_timestamp_end TEXT NOT NULL,
    observed_at TEXT NOT NULL,
    source_id TEXT NOT NULL,
    details_json TEXT,
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id)
);

CREATE INDEX IF NOT EXISTS idx_events_paper ON paper_events(paper_id);
CREATE INDEX IF NOT EXISTS idx_events_end ON paper_events(event_timestamp_end);

CREATE TABLE IF NOT EXISTS workshops (
    workshop_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    conference TEXT NOT NULL,
    year INTEGER NOT NULL,
    location TEXT,
    date TEXT,
    neurips_url TEXT,
    website_url TEXT,
    openreview_url TEXT,
    organizers_json TEXT,
    invited_speakers_json TEXT,
    scientific_scope TEXT,
    archival_status TEXT,
    accepted_paper_count INTEGER,
    related_editions_json TEXT,
    emerging_questions_json TEXT,
    relevance_notes TEXT,
    status TEXT,
    access_limitations TEXT
);

CREATE TABLE IF NOT EXISTS representations (
    paper_id TEXT PRIMARY KEY,
    research_question TEXT,
    scientific_uncertainty TEXT,
    hypothesis_tested TEXT,
    methodology TEXT,
    learning_objective TEXT,
    measurement_observed TEXT,
    measurement_latent TEXT,
    measurement_assumptions TEXT,
    independent_outcome_verification TEXT,
    failure_mechanism TEXT,
    failure_conditions TEXT,
    transferable_component TEXT,
    evidence_level TEXT,
    extractor_model TEXT,
    extracted_at TEXT,
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id)
);

CREATE TABLE IF NOT EXISTS qualifications (
    paper_id TEXT PRIMARY KEY,
    relevance INTEGER,
    transferability INTEGER,
    novelty_to_us INTEGER,
    scientific_usefulness INTEGER,
    feasibility INTEGER,
    evidence_confidence INTEGER,
    contradictory_value INTEGER,
    experimental_usefulness INTEGER,
    theoretical_usefulness INTEGER,
    justifications_json TEXT,
    pareto_optimal INTEGER,
    distractor_risk TEXT,
    recommended_action TEXT,
    qualified_at TEXT,
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id)
);

CREATE TABLE IF NOT EXISTS graph_nodes (
    node_id TEXT PRIMARY KEY,
    node_type TEXT NOT NULL,
    label TEXT NOT NULL,
    domain TEXT,
    metadata_json TEXT
);

CREATE TABLE IF NOT EXISTS graph_edges (
    edge_id TEXT PRIMARY KEY,
    source_node_id TEXT NOT NULL,
    target_node_id TEXT NOT NULL,
    relation_type TEXT NOT NULL,
    provenance TEXT NOT NULL, -- verified_citation, verified_authorship, verified_venue, agent_inferred_conceptual
    explanation TEXT,
    evidence_level TEXT,
    metadata_json TEXT
);

CREATE INDEX IF NOT EXISTS idx_edges_source ON graph_edges(source_node_id);
CREATE INDEX IF NOT EXISTS idx_edges_target ON graph_edges(target_node_id);

CREATE TABLE IF NOT EXISTS opportunities (
    opportunity_id TEXT PRIMARY KEY,
    paper_id TEXT NOT NULL,
    status TEXT NOT NULL,
    card_json TEXT NOT NULL,
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id)
);

CREATE TABLE IF NOT EXISTS syntheses (
    synthesis_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    plausibility_assessment TEXT,
    synthesis_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS feedback_events (
    feedback_id TEXT PRIMARY KEY,
    opportunity_id TEXT,
    paper_id TEXT,
    labels_json TEXT NOT NULL,
    delayed_outcome TEXT,
    reason TEXT,
    reviewer TEXT,
    recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS rejected_candidates (
    paper_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    source_id TEXT,
    reason TEXT NOT NULL,
    rejected_at TEXT NOT NULL
);
"""


class RadarStore:
    """SQLite-backed store for papers, events, workshops, knowledge graph, and opportunities."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def upsert_paper(self, paper: PaperRecord, norm_title: str) -> None:
        self.conn.execute(
            """
            INSERT INTO papers (
                paper_id, title, norm_title, authors_json, affiliations_json, year,
                venue, track, decision, domain, discovery_category, icml_track,
                abstract, doi, arxiv_id, arxiv_version, openreview_id, openalex_id,
                neurips_id, paper_url, code_url, dataset_url, discovery_source,
                acquired_at, evidence_level, citation_count, keywords_json,
                themes_json, raw_metadata_json
            ) VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
            ON CONFLICT(paper_id) DO UPDATE SET
                abstract = CASE WHEN length(excluded.abstract) > length(COALESCE(papers.abstract, '')) THEN excluded.abstract ELSE papers.abstract END,
                code_url = CASE WHEN excluded.code_url != '' THEN excluded.code_url ELSE papers.code_url END,
                dataset_url = CASE WHEN excluded.dataset_url != '' THEN excluded.dataset_url ELSE papers.dataset_url END,
                citation_count = COALESCE(excluded.citation_count, papers.citation_count),
                domain = CASE WHEN excluded.domain != '' THEN excluded.domain ELSE papers.domain END,
                discovery_category = CASE WHEN excluded.discovery_category != '' THEN excluded.discovery_category ELSE papers.discovery_category END,
                icml_track = CASE WHEN excluded.icml_track != '' THEN excluded.icml_track ELSE papers.icml_track END,
                evidence_level = excluded.evidence_level,
                themes_json = excluded.themes_json
            """,
            (
                paper.paper_id,
                paper.title,
                norm_title,
                json.dumps(paper.authors),
                json.dumps(paper.affiliations),
                paper.year,
                paper.venue,
                paper.track,
                paper.decision,
                paper.domain,
                paper.discovery_category,
                paper.icml_track,
                paper.abstract,
                paper.doi,
                paper.arxiv_id,
                paper.arxiv_version,
                paper.openreview_id,
                paper.openalex_id,
                paper.neurips_id,
                paper.paper_url,
                paper.code_url,
                paper.dataset_url,
                paper.discovery_source,
                paper.acquired_at,
                paper.evidence_level,
                paper.citation_count,
                json.dumps(paper.keywords),
                json.dumps(paper.themes),
                json.dumps(paper.raw_metadata),
            ),
        )

    def add_event(self, event: PaperEvent) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO paper_events (
                event_id, paper_id, event_type, event_timestamp, timestamp_precision,
                event_timestamp_end, observed_at, source_id, details_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event.event_id,
                event.paper_id,
                event.event_type,
                event.event_timestamp,
                event.timestamp_precision,
                event.event_timestamp_end,
                event.observed_at,
                event.source_id,
                json.dumps(event.details),
            ),
        )

    def admissible_events_at(self, boundary_iso: str, paper_id: Optional[str] = None) -> list[dict[str, Any]]:
        """Return only events admissible at forecast boundary T (no future leakage)."""
        if paper_id:
            rows = self.conn.execute(
                """
                SELECT * FROM paper_events
                WHERE paper_id = ? AND event_timestamp_end <= ? AND observed_at <= ?
                ORDER BY event_timestamp_end ASC
                """,
                (paper_id, boundary_iso, boundary_iso),
            ).fetchall()
        else:
            rows = self.conn.execute(
                """
                SELECT * FROM paper_events
                WHERE event_timestamp_end <= ? AND observed_at <= ?
                ORDER BY event_timestamp_end ASC
                """,
                (boundary_iso, boundary_iso),
            ).fetchall()
        return [dict(r) for r in rows]

    def upsert_workshop(self, ws: WorkshopRecord) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO workshops (
                workshop_id, name, conference, year, location, date, neurips_url,
                website_url, openreview_url, organizers_json, invited_speakers_json,
                scientific_scope, archival_status, accepted_paper_count,
                related_editions_json, emerging_questions_json, relevance_notes,
                status, access_limitations
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ws.workshop_id,
                ws.name,
                ws.conference,
                ws.year,
                ws.location,
                ws.date,
                ws.neurips_url,
                ws.website_url,
                ws.openreview_url,
                json.dumps(ws.organizers),
                json.dumps(ws.invited_speakers),
                ws.scientific_scope,
                ws.archival_status,
                ws.accepted_paper_count,
                json.dumps(ws.related_historical_editions),
                json.dumps(ws.emerging_questions),
                ws.relevance_to_icml2027_and_epistemic,
                ws.status,
                ws.access_limitations,
            ),
        )

    def upsert_representation(self, rep: ScientificRepresentation) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO representations (
                paper_id, research_question, scientific_uncertainty, hypothesis_tested,
                methodology, learning_objective, measurement_observed, measurement_latent,
                measurement_assumptions, independent_outcome_verification, failure_mechanism,
                failure_conditions, transferable_component, evidence_level,
                extractor_model, extracted_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rep.paper_id,
                rep.research_question,
                rep.scientific_uncertainty,
                rep.hypothesis_tested,
                rep.methodology,
                rep.learning_objective,
                rep.measurement_observed,
                rep.measurement_latent,
                rep.measurement_assumptions,
                rep.independent_outcome_verification,
                rep.failure_mechanism,
                rep.failure_conditions,
                rep.transferable_component,
                rep.evidence_level,
                rep.extractor_model,
                rep.extracted_at,
            ),
        )

    def upsert_qualification(self, qual: QualificationScore) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO qualifications (
                paper_id, relevance, transferability, novelty_to_us,
                scientific_usefulness, feasibility, evidence_confidence,
                contradictory_value, experimental_usefulness, theoretical_usefulness,
                justifications_json, pareto_optimal, distractor_risk,
                recommended_action, qualified_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                qual.paper_id,
                qual.relevance,
                qual.transferability,
                qual.novelty_to_us,
                qual.scientific_usefulness,
                qual.feasibility,
                qual.evidence_confidence,
                qual.contradictory_value,
                qual.experimental_usefulness,
                qual.theoretical_usefulness,
                json.dumps(qual.justifications),
                1 if qual.pareto_optimal else 0,
                qual.distractor_risk,
                qual.recommended_action,
                qual.qualified_at,
            ),
        )

    def upsert_node(self, node_id: str, node_type: str, label: str, domain: str = "", metadata: Optional[dict] = None) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO graph_nodes (node_id, node_type, label, domain, metadata_json)
            VALUES (?, ?, ?, ?, ?)
            """,
            (node_id, node_type, label, domain, json.dumps(metadata or {})),
        )

    def upsert_edge(
        self,
        edge_id: str,
        source_node_id: str,
        target_node_id: str,
        relation_type: str,
        provenance: str,
        explanation: str = "",
        evidence_level: str = "abstract_inspected",
        metadata: Optional[dict] = None,
    ) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO graph_edges (
                edge_id, source_node_id, target_node_id, relation_type,
                provenance, explanation, evidence_level, metadata_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                edge_id,
                source_node_id,
                target_node_id,
                relation_type,
                provenance,
                explanation,
                evidence_level,
                json.dumps(metadata or {}),
            ),
        )

    def upsert_opportunity(self, card: OpportunityCard) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO opportunities (opportunity_id, paper_id, status, card_json)
            VALUES (?, ?, ?, ?)
            """,
            (card.opportunity_id, card.paper_id, card.status, json.dumps(card.to_dict())),
        )

    def upsert_synthesis(self, syn: MultiPaperSynthesis) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO syntheses (synthesis_id, title, plausibility_assessment, synthesis_json)
            VALUES (?, ?, ?, ?)
            """,
            (syn.synthesis_id, syn.title, syn.plausibility_assessment, json.dumps(syn.to_dict())),
        )

    def add_feedback(
        self,
        feedback_id: str,
        opportunity_id: Optional[str],
        paper_id: Optional[str],
        labels: list[str],
        reason: str,
        reviewer: str,
        recorded_at: str,
        delayed_outcome: Optional[str] = None,
    ) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO feedback_events (
                feedback_id, opportunity_id, paper_id, labels_json,
                delayed_outcome, reason, reviewer, recorded_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                feedback_id,
                opportunity_id,
                paper_id,
                json.dumps(labels),
                delayed_outcome,
                reason,
                reviewer,
                recorded_at,
            ),
        )

    def add_rejected(self, paper_id: str, title: str, source_id: str, reason: str, rejected_at: str) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO rejected_candidates (paper_id, title, source_id, reason, rejected_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (paper_id, title, source_id, reason, rejected_at),
        )

    def commit(self) -> None:
        self.conn.commit()

    def stats(self) -> dict[str, int]:
        tables = [
            "papers",
            "paper_events",
            "workshops",
            "representations",
            "qualifications",
            "graph_nodes",
            "graph_edges",
            "opportunities",
            "syntheses",
            "feedback_events",
            "rejected_candidates",
        ]
        out: dict[str, int] = {}
        for t in tables:
            out[t] = self.conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        return out


def append_jsonl(path: str | Path, records: Iterable[dict[str, Any]]) -> int:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with p.open("a", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n += 1
    return n


def write_jsonl(path: str | Path, records: Iterable[dict[str, Any]]) -> int:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with p.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n += 1
    return n
