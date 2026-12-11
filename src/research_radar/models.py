"""Core data models for Research Radar."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Optional


EVIDENCE_LEVELS = (
    "title_and_metadata_only",
    "abstract_inspected",
    "intro_and_methodology_inspected",
    "full_paper_inspected",
    "supplementary_inspected",
    "code_inspected",
    "independent_reproduction_completed",
)

DISCOVERY_CATEGORIES = (
    "direct_safety_and_predictive",
    "adjacent_ml_methodologies",
    "cross_domain_transfer",
    "workshops_and_emerging",
    "contradictory_and_foundational",
)

TRACK_LABELS = (
    "track_a_manuscript_critical",
    "track_b_long_term",
    "both",
)

USEFULNESS_LABELS = (
    "not_relevant",
    "interesting_background",
    "useful_experimental_methodology",
    "useful_theoretical_connection",
    "worth_deep_reading",
    "worth_implementing",
    "directly_changed_research_direction",
)

DELAYED_OUTCOME_EVENTS = (
    "selected_for_reading",
    "method_added_to_protocol",
    "new_baseline_implemented",
    "experimental_design_changed",
    "research_hypothesis_revised",
    "mathematical_formulation_adopted",
    "cited_in_manuscript",
    "collaboration_initiated",
    "research_direction_abandoned_from_contradiction",
)


@dataclass
class PaperRecord:
    paper_id: str
    title: str
    authors: list[str] = field(default_factory=list)
    affiliations: list[str] = field(default_factory=list)
    year: Optional[int] = None
    venue: str = ""
    track: str = ""
    decision: str = ""
    domain: str = ""
    discovery_category: str = ""
    icml_track: str = "track_b_long_term"
    abstract: str = ""
    doi: Optional[str] = None
    arxiv_id: Optional[str] = None
    arxiv_version: Optional[str] = None
    openreview_id: Optional[str] = None
    openalex_id: Optional[str] = None
    neurips_id: Optional[str] = None
    paper_url: str = ""
    code_url: str = ""
    dataset_url: str = ""
    discovery_source: str = ""
    acquired_at: str = ""
    evidence_level: str = "title_and_metadata_only"
    citation_count: Optional[int] = None
    keywords: list[str] = field(default_factory=list)
    themes: list[str] = field(default_factory=list)
    raw_metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class PaperEvent:
    """Timestamped scholarly ecosystem event following Williams et al. (2026) temporal contract.

    An event is admissible at forecast boundary T only if:
      1) event_timestamp_end <= T (end of timestamp precision interval), AND
      2) observed_at <= T (snapshot collection time).
    """

    event_id: str
    paper_id: str
    event_type: str  # publication, revision, review, acceptance, code_release, dataset_release, workshop_presentation, radar_discovery, human_feedback, research_use
    event_timestamp: str  # ISO date or datetime
    timestamp_precision: str  # day, month, year, exact
    event_timestamp_end: str  # Upper bound of precision interval for strict admissibility
    observed_at: str  # ISO datetime when Research Radar observed/collected the event
    source_id: str
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class WorkshopRecord:
    workshop_id: str
    name: str
    conference: str
    year: int
    location: str = ""
    date: str = ""
    neurips_url: str = ""
    website_url: str = ""
    openreview_url: str = ""
    organizers: list[str] = field(default_factory=list)
    invited_speakers: list[str] = field(default_factory=list)
    scientific_scope: str = ""
    archival_status: str = "non-archival"
    accepted_paper_count: Optional[int] = None
    related_historical_editions: list[str] = field(default_factory=list)
    emerging_questions: list[str] = field(default_factory=list)
    relevance_to_icml2027_and_epistemic: str = ""
    status: str = "confirmed"  # confirmed or potential_future
    access_limitations: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ScientificRepresentation:
    """Multidimensional scientific representation (Prompt Section 7)."""

    paper_id: str
    research_question: str
    scientific_uncertainty: str = ""
    hypothesis_tested: str = ""
    methodology: str = ""
    learning_objective: str = ""
    measurement_observed: str = ""
    measurement_latent: str = ""
    measurement_assumptions: str = ""
    independent_outcome_verification: str = ""
    failure_mechanism: str = ""
    failure_conditions: str = ""
    transferable_component: str = ""
    evidence_level: str = "abstract_inspected"
    extractor_model: str = "gemini_neon_radar001"
    extracted_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class QualificationScore:
    """Transparent 0-4 multidimensional qualification (Prompt Section 10)."""

    paper_id: str
    relevance: int  # 0-4
    transferability: int  # 0-4
    novelty_to_us: int  # 0-4
    scientific_usefulness: int  # 0-4
    feasibility: int  # 0-4
    evidence_confidence: int  # 0-4
    contradictory_value: int = 0  # 0-4
    experimental_usefulness: int = 0  # 0-4
    theoretical_usefulness: int = 0  # 0-4
    justifications: dict[str, str] = field(default_factory=dict)
    pareto_optimal: bool = False
    distractor_risk: str = "low"  # low, medium, high (Dr-CiK confounder check)
    recommended_action: str = "background_reference"
    qualified_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class BridgeEdge:
    """Cross-domain structural bridge (Prompt Section 8.3)."""

    bridge_id: str
    source_paper_id: str
    target_concept_or_paper: str
    source_domain: str
    target_domain: str
    structural_isomorphism: str
    explanation: str
    provenance: str = "agent_inferred_conceptual"  # vs verified_citation / verified_authorship
    evidence_level: str = "abstract_inspected"
    epistemic_theme: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class OpportunityCard:
    """Structured Research Opportunity Card (Prompt Section 14)."""

    opportunity_id: str
    paper_id: str
    status: str  # new, under_review, selected_for_deep_reading, selected_for_experimentation, deferred, rejected, incorporated
    title: str
    authors: list[str]
    venue: str
    year: int
    paper_url: str
    code_url: str
    dataset_url: str
    discovery_source: str
    discovery_category: str
    icml_track: str
    original_domain: str
    epistemic_themes: list[str]
    scientific_problem: str
    method: str
    reported_contribution: str
    connection_to_our_research: str
    transfer_hypothesis: str
    proposed_minimal_experiment: str
    alternative_interpretation: str
    evidence_status: str
    implementation_feasibility: str  # low_effort, moderate_effort, substantial_research_effort, unknown
    scientific_priority: str  # deep_reading, methodological_investigation, experimental_transfer, background_reference, monitor
    scores: dict[str, int] = field(default_factory=dict)
    pareto_optimal: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class MultiPaperSynthesis:
    """Multi-paper research synthesis (Prompt Section 15)."""

    synthesis_id: str
    title: str
    scientific_problem: str
    contributing_paper_ids: list[str]
    contributing_papers_summary: list[dict[str, str]]
    proposed_combination: str
    compatibility_assumptions: list[str]
    potential_incompatibilities: list[str]
    minimal_falsifiable_experiment: str
    expected_value_if_successful: str
    what_we_learn_if_unsuccessful: str
    plausibility_assessment: str  # technically_plausible vs conceptually_interesting
    related_work_caveat: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
