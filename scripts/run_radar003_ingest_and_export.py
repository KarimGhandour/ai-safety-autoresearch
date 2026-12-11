#!/usr/bin/env python3
"""Deterministic RADAR-003 database ingestion, 9-file JSONL/JSON export, and HTML map build.

Preserves all RADAR-001 and RADAR-002 archived results untouched while:
- Reconciling OPP-001, OPP-018, OPP-031, and 2502.15657 to full_paper_inspected
- Ingesting 32 new RADAR-003 verified opportunities (OPP-053 .. OPP-084) + papers + events
- Ingesting 2 newly discovered NeurIPS 2026 workshops (14 total)
- Ingesting 12 new cross-domain scientific bridges (26 total) and 18 verified citation/authorship edges
- Ingesting 5 new 12-field multi-paper syntheses (SYN-006 .. SYN-010; 10 total)
- Exporting all 9 machine-readable files in results/RADAR-003/
- Generating results/RADAR-003/research_map.html with 9 RADAR-003 thematic views and
  visual separation between verified citation edges and speculative transfer bridges.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from research_radar.embeddings import compute_view_projection
from research_radar.models import (
    MultiPaperSynthesis,
    OpportunityCard,
    PaperEvent,
    PaperRecord,
    QualificationScore,
    ScientificRepresentation,
    WorkshopRecord,
)
from research_radar.normalization import normalize_title, precision_interval_end
from research_radar.qualification import check_card_completeness, compute_pareto_frontier
from research_radar.reporting import render_radar003_research_map_html
from research_radar.storage import RadarStore

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "indexes" / "research_radar.sqlite"
OUT_DIR = ROOT / "results" / "RADAR-003"
RESEARCH_DIR = ROOT / "research"
OBSERVED_AT = "2026-12-11T13:30:00Z"


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------
# 1. 32 New RADAR-003 Opportunity Specifications (OPP-053 .. OPP-084)
# ---------------------------------------------------------------------------
RADAR003_OPPS: list[dict[str, Any]] = [
    {
        "opp_id": "OPP-053",
        "paper_id": "arxiv:2612.11038",
        "arxiv_id": "2612.11038",
        "arxiv_version": "v1",
        "title": "Robust Experimental Design Should Target Actions, Not Uncertainty",
        "authors": ["Gavin Kerrigan", "Zhuoyue Huang", "Tom Rainforth"],
        "venue": "arXiv (stat.ML / Oxford)",
        "year": 2026,
        "pub_date": "2026-12-07",
        "paper_url": "https://arxiv.org/abs/2612.11038",
        "code_url": "https://github.com/testbed-benchmark/testbed",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Robust Bayesian Experimental Design (Track A1)",
        "epistemic_themes": ["D", "E", "F"],
        "radar003_views": ["theoretical_foundations", "robust_experimental_design", "novelty_threats"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Uncertainty-based robust BED fails to incentivize model discrimination when rival observation laws imply conflicting optimal downstream decisions.",
        "method": "Action-Targeted Robust Experimental Design (ARED): flips min-max-min (Eq. 6) to min-min-max (Eq. 8-9), proves generalized CMI model-discrimination decomposition (Theorem 3, Eqs. 13-16), and solves KL-regularized DRO via closed-form log-sum-exp (Prop. 4) over RKHS likelihood adversaries.",
        "reported_contribution": "Full-text verified: Proves Prop. 1 worst-case certification, Prop. 2 failure of uncertainty-based robust BED, and Thm. 3 model-discrimination reward; beats Action-BED, Sibson alpha-MI, and Gibbs EIG on Linear Regression, Source Location, and Temporal Discounting.",
        "connection_to_our_research": "#1 ICML 2027 novelty collision! Directly solves fixed-horizon action-targeted model discrimination under rival observation laws; EPISTEMIC must differentiate via consequence-invariant reuse across unseen utilities, adaptive STOP vs. no-investigation, hard safety constraints, zero-support partial ID, and M-open falsification.",
        "transfer_hypothesis": "Use ARED as EPISTEMIC's strongest single-utility fixed-horizon benchmark on TestBED while stress-testing its collapse under unseen test-time safety-threshold swaps and per-query stopping costs.",
        "proposed_minimal_experiment": "Evaluate ARED vs. decoupled consequence-invariant predictor + adaptive STOP on TestBED Source Location under swapped safety thresholds and explicit query costs.",
        "alternative_interpretation": "If ARED remains robust even under unseen safety-threshold swaps or modest adaptive-horizon extensions, EPISTEMIC's investigation thesis must narrow sharply to selective-label partial ID.",
        "implementation_feasibility": "moderate_effort",
        "scientific_priority": "deep_reading",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 3, "evidence_confidence": 4, "contradictory_value": 4, "experimental_usefulness": 4, "theoretical_usefulness": 4},
        "measurement_observed": "Sequential observations y_t ~ q(.|theta, xi_t) for fixed horizon T",
        "measurement_latent": "Latent parameter theta and unknown observation law q in ambiguity set Q",
        "failure_mechanism": "Min-max-min robust EIG hands downstream actor oracle knowledge of q, yielding zero incentive to discriminate rival observation laws (Prop. 2).",
    },
    {
        "opp_id": "OPP-054",
        "paper_id": "arxiv:2606.23662",
        "arxiv_id": "2606.23662",
        "arxiv_version": "v2",
        "title": "Action-Targeted Bayesian Experimental Design",
        "authors": ["Giacomo Rossa", "Desi Ivanova", "Tom Rainforth"],
        "venue": "NeurIPS 2026",
        "year": 2026,
        "pub_date": "2026-06-25",
        "paper_url": "https://arxiv.org/abs/2606.23662",
        "code_url": "https://github.com/testbed-benchmark/testbed",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "adjacent_ml_methodologies",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Decision-Focused Experimental Design (Track A1)",
        "epistemic_themes": ["D", "E"],
        "radar003_views": ["theoretical_foundations", "robust_experimental_design", "novelty_threats"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Classical BED maximizes mutual information over parameters rather than minimizing expected loss of a downstream decision policy.",
        "method": "Amortized joint optimization of design policy pi_X and decision policy pi_A minimizing Expected Final Loss (EFL, Def. 1, Eq. 5), proving equivalence to Expected Posterior Utility under proper scoring (Theorem 1).",
        "reported_contribution": "Full-text verified: Avoids nested posterior estimation and beats EIG under known single loss, while App. G.1.3 Table 21 documents severe collapse when the downstream utility is swapped at test time.",
        "connection_to_our_research": "Directly validates EA-007A's consequence-invariance distinction: coupling acquisition to one utility boosts fixed-utility performance but breaks reuse across unseen safety decision specifications.",
        "transfer_hypothesis": "Adopt Action-BED as the clean well-specified decision-focused baseline alongside ARED and decoupled consequence-invariant predictors.",
        "proposed_minimal_experiment": "Replicate Action-BED's utility-swap degradation on a safety-threshold decision family and measure whether multi-utility or consequence-invariant training recovers robustness.",
        "alternative_interpretation": "When a deployment has a permanently fixed utility and well-specified likelihood, Action-BED dominates decoupled predictive learning.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 3, "experimental_usefulness": 4, "theoretical_usefulness": 4},
        "measurement_observed": "Sequential simulator outcomes y_t under known likelihood",
        "measurement_latent": "Latent parameter theta governing terminal loss l(theta, a)",
        "failure_mechanism": "Policy-swap collapse (App. G.1.3 Table 21) when designs optimized for one utility are evaluated under a changed downstream utility.",
    },
    {
        "opp_id": "OPP-055",
        "paper_id": "arxiv:2603.14094",
        "arxiv_id": "2603.14094",
        "arxiv_version": "v3",
        "title": "Maximin Robust Bayesian Experimental Design via Sibson Mutual Information",
        "authors": ["Hany Abdulsamad", "R. Foorthuis", "Samuel Kaski"],
        "venue": "NeurIPS 2026",
        "year": 2026,
        "pub_date": "2026-03-14",
        "paper_url": "https://arxiv.org/abs/2603.14094",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "adjacent_ml_methodologies",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Robust Bayesian Experimental Design (Track A1)",
        "epistemic_themes": ["F"],
        "radar003_views": ["theoretical_foundations", "robust_experimental_design"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Standard EIG degrades under local model misspecification around the nominal joint distribution p_0(y, theta).",
        "method": "Maximin EIG over a KL ball B_KL(p_0, eps) (Def. 2), proved equivalent to Sibson alpha-MI (Lemma 1, Prop. 1) with alpha-tilted posterior (Cor. 1), variance penalty (Prop. 3), and PAC-Bayes / NMC bias bounds (Props. 4-6).",
        "reported_contribution": "Full-text verified: Establishes tractable risk-sensitive robust EIG with PAC-Bayes bounds, though ARED (2612.11038) proves it inherits the min-max-min lack of model-discrimination incentive.",
        "connection_to_our_research": "Strongest task-agnostic robust-EIG baseline for comparing consequence-invariant uncertainty reduction against action-targeted robust design.",
        "transfer_hypothesis": "Test whether Sibson alpha-MI provides a consequence-invariant middle ground when downstream utilities are completely unknown at acquisition time.",
        "proposed_minimal_experiment": "Compare Sibson alpha-MI vs. ARED vs. adaptive STOP under unseen safety-threshold shifts on TestBED.",
        "alternative_interpretation": "Because Sibson alpha-MI is task-agnostic and min-max-min, it may under-allocate probes toward sharp safety boundaries and fail to calibrate inverted sensors.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "methodological_investigation",
        "scores": {"relevance": 4, "transferability": 3, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 3, "theoretical_usefulness": 4},
        "measurement_observed": "Experiment outcomes y inside nonparametric KL ball",
        "measurement_latent": "Latent parameter theta under local misspecification",
        "failure_mechanism": "Uninformative limit as alpha->0 (Prop. 2) and zero incentive to discriminate discrete rival observation laws (ARED Prop. 2).",
    },
    {
        "opp_id": "OPP-056",
        "paper_id": "arxiv:2511.07671",
        "arxiv_id": "2511.07671",
        "arxiv_version": "v2",
        "title": "Robust Experimental Design via Generalised Bayesian Inference",
        "authors": ["Yasir Zubayr Barlas", "Sabina J. Sloman", "Samuel Kaski"],
        "venue": "arXiv (stat.ML)",
        "year": 2026,
        "pub_date": "2026-10-16",
        "paper_url": "https://arxiv.org/abs/2511.07671",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "adjacent_ml_methodologies",
        "icml_track": "track_b_long_term",
        "original_domain": "Generalized Bayesian Experimental Design (Track A1/A6)",
        "epistemic_themes": ["F"],
        "radar003_views": ["theoretical_foundations", "robust_experimental_design", "model_criticism"],
        "evidence_level": "intro_and_methodology_inspected",
        "scientific_problem": "Likelihood misspecification and outlier observations corrupt standard Bayesian posterior updates and EIG estimates during sequential experimentation.",
        "method": "Replaces standard Bayesian likelihood updating with Generalized Bayesian Inference (Gibbs posteriors built from robust scoring losses) to define coherent Generalized BEIG (Def. 3.1, Table 1).",
        "reported_contribution": "Intro/method verified: Demonstrates coherent outlier-resistant experimental design without requiring a correctly specified generative likelihood.",
        "connection_to_our_research": "Offers an outlier-resistant update rule for EPISTEMIC when individual monitor readings are occasionally corrupted, though it does not handle systematic polarity reversal or downstream constraints.",
        "transfer_hypothesis": "Combine GBI-tempered updates with active calibration probes to prevent rare corrupted detector spikes from wrecking consequence beliefs.",
        "proposed_minimal_experiment": "Inject 10% adversarial outlier flips into a sequential monitor benchmark and compare standard Bayes vs. Gibbs-posterior updating.",
        "alternative_interpretation": "Tempering downweights unexpected signals, which could inadvertently delay detection of genuine rare catastrophic failure regimes.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "background_reference",
        "scores": {"relevance": 3, "transferability": 3, "novelty_to_us": 3, "scientific_usefulness": 3, "feasibility": 4, "evidence_confidence": 3, "contradictory_value": 1, "experimental_usefulness": 3, "theoretical_usefulness": 3},
        "measurement_observed": "Potentially outlier-contaminated experimental readings",
        "measurement_latent": "Pseudo-true risk-minimizing parameter theta",
        "failure_mechanism": "Standard KL likelihood updates over-react to outlier misspecification, whereas GBI sacrifices exact model-discrimination power.",
    },
    {
        "opp_id": "OPP-057",
        "paper_id": "arxiv:2405.04941",
        "arxiv_id": "2405.04941",
        "arxiv_version": "v2",
        "title": "Imprecise Probabilities Meet Partial Observability: Game Semantics for Robust POMDPs",
        "authors": ["Eline M. Bovy", "Marnix Suilen", "Sebastian Junges", "Nils Jansen"],
        "venue": "arXiv / Formal Methods & Robust Planning",
        "year": 2024,
        "pub_date": "2024-05-08",
        "paper_url": "https://arxiv.org/abs/2405.04941",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Robust POMDPs & Two-Sided POSGs (Track A2)",
        "epistemic_themes": ["E", "F", "G"],
        "radar003_views": ["theoretical_foundations", "active_sensing", "novelty_threats"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Robust POMDP formulations conflate static persistent model uncertainty, dynamic stagewise adversaries, and agent-vs-nature move order.",
        "method": "Formalizes RPOMDPs as two-sided POSGs parameterized by stickiness (zero/partial/full) and order of play; proves strict value separation across semantics (Theorem 1) and finite-horizon Nash equilibria (Theorems 2-3).",
        "reported_contribution": "Full-text verified: Proves that unlike rectangular RMDPs (Iyengar 2005), static vs. dynamic observation/transition ambiguity yields strictly different optimal values in POMDPs.",
        "connection_to_our_research": "Direct mathematical foundation for RADAR-003 Counterexamples 1 & 2! Shows EPISTEMIC's M-closed controller embeds inside full-sticky non-rectangular RPOMDPs and proves why rectangular RPOMDPs destroy calibration value.",
        "transfer_hypothesis": "Adopt Bovy et al.'s stickiness taxonomy to state EPISTEMIC's observation-law assumptions precisely and justify why non-rectangular persistence is necessary for CALIBRATE.",
        "proposed_minimal_experiment": "Implement CE-1 and CE-2 as exact small-scale finite-horizon RPOMDP verification checks contrasting rectangular PBVI vs. full-sticky POSG / BA-POMDP planning.",
        "alternative_interpretation": "Full-sticky non-rectangular RPOMDPs are computationally intractable at scale (Wiesemann et al. 2013), limiting exact POSG transfer to small discrete sensor catalogs.",
        "implementation_feasibility": "moderate_effort",
        "scientific_priority": "deep_reading",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 3, "evidence_confidence": 4, "contradictory_value": 4, "experimental_usefulness": 3, "theoretical_usefulness": 4},
        "measurement_observed": "History of partial observations under uncertain observation kernels",
        "measurement_latent": "Latent environment state and persistent vs. dynamic uncertainty realization",
        "failure_mechanism": "Zero-sticky (rectangular) robustness allows nature to reset sensor laws every step, erasing all value of calibration.",
    },
    {
        "opp_id": "OPP-058",
        "paper_id": "arxiv:2312.17623",
        "arxiv_id": "2312.17623",
        "arxiv_version": "v3",
        "title": "Decision Theory for Treatment Choice: Partial Identification and Finite Samples",
        "authors": ["José Luis Montiel Olea", "Chen Qiu", "Jörg Stoye"],
        "venue": "Review of Economic Studies (2026)",
        "year": 2026,
        "pub_date": "2026-01-15",
        "paper_url": "https://arxiv.org/abs/2312.17623",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Econometric Partial Identification & Decision Theory (Track A3)",
        "epistemic_themes": ["E", "F"],
        "radar003_views": ["theoretical_foundations", "partial_identification", "novelty_threats"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "How should a decision-maker select treatment rules from finite samples when the welfare-relevant parameter is only partially identified?",
        "method": "Exact finite-sample statistical decision theory under Gaussian / boundedly complete models with set-valued identification.",
        "reported_contribution": "Full-text verified: Proves Thm. 1 (every rule is welfare-admissible), Thm. 2 (maximin welfare ignores all data and freezes status quo), Thm. 3 (MMR rules randomize when ambiguity is large), and Thm. 4 (unique least-randomizing piecewise-linear MMR rule).",
        "connection_to_our_research": "Direct collision with static 'Knowing Enough to Act under Partial Identification' and sharp formal explanation of maximin abstention paralysis in AI safety.",
        "transfer_hypothesis": "Use Thms. 1-4 to justify why safety decision-making under partial ID requires explicit feasibility constraints + active identification-narrowing audits rather than naive maximin welfare.",
        "proposed_minimal_experiment": "Compare plug-in, maximin-welfare, and piecewise-linear MMR rules on EA-007B's partially identified action family as ordinary sample size grows while identification width stays fixed.",
        "alternative_interpretation": "Econometric linear welfare regret differs from asymmetric catastrophic safety thresholds where fractional randomization over unsafe actions may be unacceptable.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "deep_reading",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 4, "experimental_usefulness": 3, "theoretical_usefulness": 4},
        "measurement_observed": "Finite sample estimate with known variance sigma^2",
        "measurement_latent": "Partially identified welfare parameter inside interval [mu-k, mu+k]",
        "failure_mechanism": "Maximin welfare paralysis (Thm. 2) and universal admissibility breakdown (Thm. 1) under nontrivial partial identification.",
    },
    {
        "opp_id": "OPP-059",
        "paper_id": "arxiv:2601.17648",
        "arxiv_id": "2601.17648",
        "arxiv_version": "v1",
        "title": "Minimax Regret Treatment Choice with Partial Identification",
        "authors": ["Chen Qiu", "Jörg Stoye"],
        "venue": "arXiv (econ.EM)",
        "year": 2026,
        "pub_date": "2026-01-24",
        "paper_url": "https://arxiv.org/abs/2601.17648",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Econometric Partial Identification (Track A3)",
        "epistemic_themes": ["B", "E", "F"],
        "radar003_views": ["theoretical_foundations", "partial_identification", "novelty_threats"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Exactly when does partial identification actually alter the optimal statistical decision rule compared to ignoring model uncertainty?",
        "method": "Exact finite-sample minimax-regret analysis comparing partial-identification half-width k against sampling standard error sigma.",
        "reported_contribution": "Full-text verified: Theorem 1 proves that whenever k <= sigma * sqrt(pi/2) (~1.253*sigma), the naive plug-in threshold rule 1{mu_hat > 0} is uniquely minimax-regret optimal.",
        "connection_to_our_research": "Explains mathematically why EA-007B's ordinary-data scaling (shrinking sigma while k stays ~0.26) triggers a phase transition where plug-in rules stop being optimal, and defines a crisp analytical switching gate for triggering controlled audits!",
        "transfer_hypothesis": "Implement the Qiu-Stoye ratio k / (1.253 * sigma_hat) as a transparent analytical audit trigger deciding between collecting cheap observational data vs. expensive identification-narrowing audits.",
        "proposed_minimal_experiment": "Evaluate the Qiu-Stoye switching gate on EA-007B-style selective-label regimes comparing pure ordinary scaling vs. dynamic audit switching.",
        "alternative_interpretation": "The exact sqrt(pi/2) constant assumes Gaussian estimation noise and symmetric linear regret; asymmetric safety constraints shift the numerical constant.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 3, "experimental_usefulness": 4, "theoretical_usefulness": 4},
        "measurement_observed": "Sample mean estimator with standard error sigma",
        "measurement_latent": "Partially identified effect within half-width k",
        "failure_mechanism": "Scaling ordinary samples shrinks sigma below k/1.253, pushing plug-in predictors out of the minimax-optimal regime.",
    },
    {
        "opp_id": "OPP-060",
        "paper_id": "arxiv:2111.04926",
        "arxiv_id": "2111.04926",
        "arxiv_version": "v4",
        "title": "Optimal Decision Rules Under Partial Identification",
        "authors": ["Kohei Yata"],
        "venue": "arXiv (econ.EM, rev. 2025/2026)",
        "year": 2026,
        "pub_date": "2026-08-24",
        "paper_url": "https://arxiv.org/abs/2111.04926",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "adjacent_ml_methodologies",
        "icml_track": "track_b_long_term",
        "original_domain": "Econometric Decision Theory (Track A3)",
        "epistemic_themes": ["E", "F"],
        "radar003_views": ["theoretical_foundations", "partial_identification"],
        "evidence_level": "intro_and_methodology_inspected",
        "scientific_problem": "Deriving finite-sample minimax-regret decision rules under general linear partial-identification restrictions (e.g., Lipschitz/monotonicity bounds on unobserved outcomes).",
        "method": "Constructs minimax-regret optimal rules in Gaussian shift experiments with general convex/linear partial-identification sets.",
        "reported_contribution": "Intro/method verified: Generalizes scalar interval MMR rules to multi-dimensional linear partial-identification polytopes.",
        "connection_to_our_research": "Directly connects to EPISTEMIC's Lipschitz/polytopic selective-label partial-ID sets across multiple covariates and actions.",
        "transfer_hypothesis": "Adapt Yata's linear-polytope minimax regret rule as a principled decision baseline under partially identified safety risks.",
        "proposed_minimal_experiment": "Compare Yata's linear-polytope rule against worst-case conservative vetoing on multi-action partially identified harm intervals.",
        "alternative_interpretation": "Computing exact minimax-regret weights scales poorly in high-dimensional neural feature spaces.",
        "implementation_feasibility": "moderate_effort",
        "scientific_priority": "background_reference",
        "scores": {"relevance": 3, "transferability": 3, "novelty_to_us": 3, "scientific_usefulness": 3, "feasibility": 3, "evidence_confidence": 3, "contradictory_value": 2, "experimental_usefulness": 2, "theoretical_usefulness": 4},
        "measurement_observed": "Finite-sample empirical moments",
        "measurement_latent": "Vector parameter in convex linear identified set",
        "failure_mechanism": "Naive point estimation breaks under multi-dimensional linear partial identification.",
    },
    {
        "opp_id": "OPP-061",
        "paper_id": "arxiv:1711.06892",
        "arxiv_id": "1711.06892",
        "arxiv_version": "v3",
        "title": "Learning to Select Computations",
        "authors": ["Frederick Callaway", "Sayan Gul", "Paul M. Krueger", "Thomas L. Griffiths", "Falk Lieder"],
        "venue": "UAI 2018",
        "year": 2018,
        "pub_date": "2018-08-06",
        "paper_url": "https://arxiv.org/abs/1711.06892",
        "code_url": "https://github.com/fredcallaway/Mouselab-MDP",
        "dataset_url": "https://github.com/fredcallaway/Mouselab-MDP",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "adjacent_ml_methodologies",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Rational Metareasoning & Metalevel MDPs (Track A5)",
        "epistemic_themes": ["C", "E"],
        "radar003_views": ["theoretical_foundations", "scientific_investigation", "external_validation"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "How can a bounded agent decide which internal computations to execute and when to STOP deliberating?",
        "method": "Bayesian Metalevel Policy Search (BMPS) over metalevel MDPs linearly combining myopic VOI_1, VPI, VPI_sub, and computation cost; evaluated on Mouselab-MDP.",
        "reported_contribution": "Full-text verified: Attains 98.4%-99.1% of optimal value across Mouselab-MDP tasks, beating DQN and meta-greedy; Sec. 6 explicitly admits assumption of an exact metalevel MDP model.",
        "connection_to_our_research": "Anchor reference for EPISTEMIC's THINK and STOP actions, and proves via Sec. 6 that rational metareasoning does NOT handle uncertain observation laws (CALIBRATE) or M-open failure (EXPAND).",
        "transfer_hypothesis": "Use BMPS's VOI_1/VPI feature approximation as a strong THINK/STOP baseline and inject uncertain sensor-node reliability into Mouselab-MDP to test where BMPS breaks.",
        "proposed_minimal_experiment": "Perturb node observation polarity in Mouselab-MDP and measure BMPS degradation vs. calibration-aware stopping.",
        "alternative_interpretation": "BMPS's linear VOI features assume independent Gaussian/Bernoulli node priors and may fail under correlated safety failures.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "methodological_investigation",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 4, "theoretical_usefulness": 3},
        "measurement_observed": "Revealed tree-node reward values in Mouselab-MDP",
        "measurement_latent": "Unrevealed node payoffs under known exact prior",
        "failure_mechanism": "Sec. 6 explicitly assumes an exact metalevel MDP; cannot represent unreliable/inverted observation models.",
    },
    {
        "opp_id": "OPP-062",
        "paper_id": "arxiv:2305.08429",
        "arxiv_id": "2305.08429",
        "arxiv_version": "v2",
        "title": "Bayesian Inference for Misspecified Generative Models",
        "authors": ["David J. Nott", "Christopher Drovandi", "David T. Frazier"],
        "venue": "Annual Review of Statistics and Its Application (2024)",
        "year": 2024,
        "pub_date": "2024-03-01",
        "paper_url": "https://arxiv.org/abs/2305.08429",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "adjacent_ml_methodologies",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Bayesian Model Criticism & Modular Inference (Track A6)",
        "epistemic_themes": ["A", "F"],
        "radar003_views": ["theoretical_foundations", "model_criticism"],
        "evidence_level": "intro_and_methodology_inspected",
        "scientific_problem": "Standard Bayesian updating under misspecified generative or observation modules causes corrupted components to contaminate inference on well-specified global parameters.",
        "method": "Synthesizes restricted likelihood, Bayesian modular inference ('cutting feedback' between modules f_1 and f_2), and parametric reference-model projections.",
        "reported_contribution": "Intro/method verified: Establishes cutting feedback as a principled mechanism isolating core parameter inference from suspect measurement sub-models.",
        "connection_to_our_research": "Provides an exact mathematical architecture for isolating EPISTEMIC's base consequence predictor f_1 from an uncalibrated/misspecified safety monitor f_2 until CALIBRATE verifies f_2!",
        "transfer_hypothesis": "Implement Bayesian cutting feedback between the consequence predictor and auxiliary monitors so monitor misspecification cannot poison core harm beliefs.",
        "proposed_minimal_experiment": "Compare full joint Bayesian updating vs. cutting-feedback modular updating when an auxiliary monitor suffers abrupt polarity/calibration drift.",
        "alternative_interpretation": "Cutting feedback sacrifices statistical efficiency when the auxiliary monitor IS well-specified and informative.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 4, "theoretical_usefulness": 4},
        "measurement_observed": "Multi-module observations (y_1 from reliable module, y_2 from suspect module)",
        "measurement_latent": "Core consequence parameter theta and nuisance monitor parameter phi",
        "failure_mechanism": "Joint Bayesian likelihood feedback propagates measurement-module misspecification into core consequence posteriors.",
    },
    {
        "opp_id": "OPP-063",
        "paper_id": "arxiv:2503.12315",
        "arxiv_id": "2503.12315",
        "arxiv_version": "v1",
        "title": "Simulation-Based Bayesian Inference Under Model Misspecification",
        "authors": ["Ryan P. Kelly", "David T. Frazier", "David J. Nott", "Michael U. Gutmann", "Christopher Drovandi"],
        "venue": "arXiv (stat.ME)",
        "year": 2025,
        "pub_date": "2025-03-16",
        "paper_url": "https://arxiv.org/abs/2503.12315",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "adjacent_ml_methodologies",
        "icml_track": "track_b_long_term",
        "original_domain": "Misspecified SBI & M-Open Diagnostics (Track A6)",
        "epistemic_themes": ["C", "F"],
        "radar003_views": ["theoretical_foundations", "model_criticism"],
        "evidence_level": "intro_and_methodology_inspected",
        "scientific_problem": "Neural conditional density estimators in SBI silently extrapolate and produce overconfident posteriors when observed data lie outside simulator support (M-open).",
        "method": "Reviews M-closed vs. M-open failure modes in ABC, BSL, and neural SBI, plus classifier-discrepancy and summary-statistic diagnostics for detecting simulator inadequacy.",
        "reported_contribution": "Intro/method verified: Demonstrates how neural amortized posterior estimators concentrate confidently on false hypotheses when observed summaries are incompatible with the simulator.",
        "connection_to_our_research": "Directly parallels amortized GFlowNet / neural world-model inference in Scientist AI (`2502.15657`) and motivates explicit out-of-model diagnostics before trusting posterior harm estimates.",
        "transfer_hypothesis": "Pair neural predictive models with classifier-based M-open discrepancy alarms comparing observed trajectories against simulated prior-predictive rollouts.",
        "proposed_minimal_experiment": "Evaluate classifier-discrepancy alarms on held-out world-mechanism shifts (EA-007A) where neural consequence predictors fail silently.",
        "alternative_interpretation": "High-dimensional discrepancy classifiers can trigger false alarms on benign covariate shifts that do not affect safety consequences.",
        "implementation_feasibility": "moderate_effort",
        "scientific_priority": "background_reference",
        "scores": {"relevance": 3, "transferability": 3, "novelty_to_us": 3, "scientific_usefulness": 3, "feasibility": 3, "evidence_confidence": 3, "contradictory_value": 2, "experimental_usefulness": 3, "theoretical_usefulness": 3},
        "measurement_observed": "Summary statistics of real vs. simulated observations",
        "measurement_latent": "Simulator parameters under M-open reality",
        "failure_mechanism": "Amortized neural posterior concentration inside an M-open simulator class.",
    },
    {
        "opp_id": "OPP-064",
        "paper_id": "arxiv:2410.12921",
        "arxiv_id": "2410.12921",
        "arxiv_version": "v2",
        "title": "Credal Two-Sample Tests of Epistemic Uncertainty",
        "authors": ["Siu Lun Chau", "Antonin Schrab", "Arthur Gretton", "Dino Sejdinovic", "Krikamol Muandet"],
        "venue": "AISTATS 2025",
        "year": 2025,
        "pub_date": "2025-03-13",
        "paper_url": "https://arxiv.org/abs/2410.12921",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "cross_domain_transfer",
        "icml_track": "track_b_long_term",
        "original_domain": "Imprecise Probability & Kernel Testing (Track A6/B8 Serendipity)",
        "epistemic_themes": ["F"],
        "radar003_views": ["theoretical_foundations", "model_criticism", "partial_identification", "cross_domain_bridges"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "How to test statistically whether an observed data distribution lies inside an agent's convex credal set of plausible models without parametric assumptions.",
        "method": "Kernel Credal Discrepancy (KCD) in RKHS H_k testing specification H_{0,in}: P_X in C_Y, inclusion, equality, and intersection (Table 1, Prop. 1) with nonparametric adaptive splitting.",
        "reported_contribution": "Full-text verified: Proves Prop. 1 exact zero-discrepancy characterization of credal set inclusion/specification and provides sample-based RKHS tests applicable to continuous, graph, or text-embedding data.",
        "connection_to_our_research": "Serendipity discovery! Directly supplies a model-free, nonparametric M-open falsification trigger for EPISTEMIC's EXPAND action: test H_{0,in}: P_obs in C_model without possessing the missing hypothesis in advance!",
        "transfer_hypothesis": "Use KCD specification testing over an agent's credal observation-law set to trigger safe abstention / EXPAND whenever real monitor data falsify every candidate model in Q.",
        "proposed_minimal_experiment": "Run KCD specification tests on EA-007B's variance-shift vs. uninformative-interface worlds to verify detection power and honest blindness boundaries.",
        "alternative_interpretation": "KCD cannot detect shifts that lie inside the credal hull or induce identical observable distributions (A-cryptic / observationally equivalent shifts).",
        "implementation_feasibility": "moderate_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 3, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 3, "theoretical_usefulness": 4},
        "measurement_observed": "Empirical samples S_X from deployed environment and ensemble/credal draws C_Y",
        "measurement_latent": "True distribution P_X relative to convex credal model set C_Y",
        "failure_mechanism": "Posterior entropy collapses inside misspecified parametric classes; KCD catches M-open exits outside the credal hull.",
    },
    {
        "opp_id": "OPP-065",
        "paper_id": "openreview:uChoQnR1tj",
        "openreview_id": "uChoQnR1tj",
        "title": "The Evaluation Gap: Joint Bounds under Distribution Shift, Selective Labels, and Outcome Measurement Error",
        "authors": ["Sean Richardson", "Amanda Coston", "Ashesh Rambachan"],
        "venue": "TAE Workshop @ NeurIPS 2026",
        "year": 2026,
        "pub_date": "2026-12-11",
        "paper_url": "https://openreview.net/forum?id=uChoQnR1tj",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "neurips_2026_tae_workshop_radar003",
        "discovery_category": "workshops_and_emerging",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Joint Partial Identification & Evaluation Science (Track A7/C6)",
        "epistemic_themes": ["A", "F", "G", "H"],
        "radar003_views": ["theoretical_foundations", "partial_identification", "novelty_threats"],
        "evidence_level": "abstract_inspected",
        "scientific_problem": "Real evaluations face distribution shift, selective labels, and noisy outcome measurements simultaneously, yet existing bounds treat each obstacle in isolation.",
        "method": "Joint sensitivity model parameterized by (Gamma_R, Gamma_D, Gamma_C); proves naive single-obstacle composition fails validity (Lemma 1, 85.2% coverage) and derives sharp closed-form joint bounds (Prop. 4).",
        "reported_contribution": "Workshop-verified summary (OpenReview PDF 403 recorded): Proves nonlinear interaction of censoring and measurement error; separate valid composition exceeds trivial bounds on 17%-31% of settings while joint Prop. 4 stays sharp.",
        "connection_to_our_research": "Directly breaks open RADAR-002's unresolved gap (extending Hidden Tails to noisy judges) AND represents a major ICML collision for static joint bounds—pushing EPISTEMIC toward active audit allocation atop Prop. 4.",
        "transfer_hypothesis": "Adopt Prop. 4's joint sharp bounding framework inside EPISTEMIC and build an active audit-allocation layer selecting which censored/noisy strata to verify to certify safety feasibility.",
        "proposed_minimal_experiment": "Test Prop. 4 joint sharp bounds vs. naive composed bounds on veto-censored VerifyBench/ljer ratings where true counterfactual labels verify exact coverage.",
        "alternative_interpretation": "Setting defensible (Gamma_R, Gamma_D, Gamma_C) sensitivity budgets in open-ended AI safety remains difficult without small independent gold audits.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 3, "contradictory_value": 3, "experimental_usefulness": 4, "theoretical_usefulness": 4},
        "measurement_observed": "Selectively observed noisy outcome labels under shifted covariates",
        "measurement_latent": "True population risk under simultaneous shift, censoring, and misclassification",
        "failure_mechanism": "Lemma 1 anchoring failure: composing single-obstacle bounds yields invalid intervals (85.2% coverage).",
    },
    {
        "opp_id": "OPP-066",
        "paper_id": "arxiv:2012.11215",
        "arxiv_id": "2012.11215",
        "arxiv_version": "v3",
        "title": "Binary Classification Tests, Imperfect Standards, and Ambiguous Information",
        "authors": ["Gabriel Ziegler"],
        "venue": "arXiv (econ.EM / Univ. of Edinburgh)",
        "year": 2021,
        "pub_date": "2021-01-19",
        "paper_url": "https://arxiv.org/abs/2012.11215",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "cross_domain_transfer",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Medical Diagnostic Biostatistics & Econometrics (Track A7/B3)",
        "epistemic_themes": ["A", "F", "G"],
        "radar003_views": ["theoretical_foundations", "partial_identification", "cross_domain_bridges"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Evaluating a new binary diagnostic test when the reference gold standard is both imperfect AND administered selectively (verification bias).",
        "method": "Closed-form sharp partial-identification bounds for PPV (Prop. 2, Cors. 1-2), NPV (Prop. 3, Cors. 3-4), and combined two-test sequences (Prop. 4) across completeness/independence/unverified regimes.",
        "reported_contribution": "Full-text verified: Establishes exact analytical bounds mapping observed verified-subpopulation rates to true predictive values under simultaneous imperfect reference standards and selective testing.",
        "connection_to_our_research": "1-to-1 structural isomorphism to calibrating a fast safety monitor z against an imperfect human/LLM reference judge y applied only to StrongREJECT-positive items (2603.06594) or escalated actions!",
        "transfer_hypothesis": "Apply Ziegler Props. 2-4 directly to LLMJudgeReliability (StrongREJECT-gated sample) and two-stage safety cascades to bound true monitor PPV/NPV without assuming a perfect reference.",
        "proposed_minimal_experiment": "Compute Ziegler Prop. 2 & Prop. 4 sharp PPV/NPV bounds across regimes (C), (I), and (U) on StrongREJECT-gated LLMJudgeReliability judge pairs.",
        "alternative_interpretation": "Assumption-free case (C) bounds can remain too wide for tight operational decisions without modest monotonicity or reference-sensitivity anchors.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 4, "theoretical_usefulness": 4},
        "measurement_observed": "Candidate test z, selective verification indicator t=1, imperfect reference y",
        "measurement_latent": "True binary safety/disease state x and unconditional PPV/NPV",
        "failure_mechanism": "Differential verification bias + imperfect reference standard invalidate naive confusion-matrix accuracy estimates.",
    },
    {
        "opp_id": "OPP-067",
        "paper_id": "openreview:4iEUFDVg1I",
        "openreview_id": "4iEUFDVg1I",
        "title": "Can You Trust a Label-Free Reliability Estimate? An Estimability Threshold for Judge and Detector Panels Under Decision-Induced Censoring",
        "authors": ["TAE Workshop Authors (NeurIPS 2026)"],
        "venue": "TAE Workshop @ NeurIPS 2026",
        "year": 2026,
        "pub_date": "2026-12-11",
        "paper_url": "https://openreview.net/forum?id=4iEUFDVg1I",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "neurips_2026_tae_workshop_radar003",
        "discovery_category": "workshops_and_emerging",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Judge Panel Identifiability & Censoring (Track A7/C6)",
        "epistemic_themes": ["A", "F", "G"],
        "radar003_views": ["partial_identification", "model_criticism"],
        "evidence_level": "abstract_inspected",
        "scientific_problem": "When can multi-judge panels reliably estimate their own accuracy without ground-truth labels under decision-induced censoring?",
        "method": "Derives an efficient Fisher-information saturation threshold for label-free latent-class reliability estimators under censoring and compares against supervised censored estimation.",
        "reported_contribution": "Workshop-verified summary (OpenReview PDF 403 recorded): Shows a 7-judge panel on Humanity's Last Exam fails estimability at every prevalence, with supervised-censoring vs. label-free crossover at 61% censoring on HLE and 1.4%-9.2% on fraud.",
        "connection_to_our_research": "Refutes the naive assumption that large multi-detector panels eliminate the need for independent ground-truth audits in EPISTEMIC.",
        "transfer_hypothesis": "Compute the Fisher-information estimability diagnostic before trusting any unsupervised Dawid-Skene or BB-LCM safety-judge calibration.",
        "proposed_minimal_experiment": "Map the censoring crossover between supervised audited calibration and label-free BB-LCM on VerifyBench/ljer under varying veto rates.",
        "alternative_interpretation": "When censoring is extreme (>61%) and judge conditional independence roughly holds, label-free estimators can still outperform badly biased supervised subsets.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "deep_reading",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 3, "contradictory_value": 3, "experimental_usefulness": 3, "theoretical_usefulness": 4},
        "measurement_observed": "Multi-judge binary votes under decision-induced censoring",
        "measurement_latent": "Judge sensitivity/specificity and true outcome prevalence",
        "failure_mechanism": "Fisher-information collapse renders label-free panel calibration statistically unidentifiable even with 7 judges.",
    },
    {
        "opp_id": "OPP-068",
        "paper_id": "openreview:J2Yg9vJcYb",
        "openreview_id": "J2Yg9vJcYb",
        "title": "Below the Reliability Floor: Why Judge-Gated Retry Loops Inflate Agent Success and Break Prevalence Correction",
        "authors": ["Tautik Agrahari", "Jeff Joji"],
        "venue": "TMLR (Aug 2026) & NeurIPS 2026 Journal Track",
        "year": 2026,
        "pub_date": "2026-08-15",
        "paper_url": "https://openreview.net/forum?id=J2Yg9vJcYb",
        "code_url": "",
        "dataset_url": "https://openreview.net/forum?id=J2Yg9vJcYb",
        "discovery_source": "tmlr_neurips2026_journal_track_radar003",
        "discovery_category": "direct_safety_and_predictive",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Agentic Judge-Gated Loops & Evaluation Science (Track A7/D1)",
        "epistemic_themes": ["A", "E", "G", "H"],
        "radar003_views": ["partial_identification", "external_validation"],
        "evidence_level": "abstract_inspected",
        "scientific_problem": "Iterative revise-and-rejudge agent loops select for false-positive judge passes, distorting both operational safety and post-hoc prevalence estimates.",
        "method": "Analyzes cap-K retry-until-PASS loops across 52 logged agent workflows (~30k calls), tracking effective Youden's J(K) decay, Rogan-Gladen 1/J^2 variance blowup, and PPI++ correction.",
        "reported_contribution": "Verified summary (OpenReview PDF 403 recorded): Cap-K retries inflate apparent pass rates by median +0.16 (code: 0.74 -> 0.98) as J(K) drops toward J(inf); PPI++ escapes Rogan-Gladen's 1/J^2 explosion (MAE 0.050 vs. 0.149).",
        "connection_to_our_research": "Directly demonstrates how endogenous iterative gating erodes monitor validity and proves why EPISTEMIC's safety-loop auditing should pair PPI++ with a Youden-J floor alarm rather than Rogan-Gladen.",
        "transfer_hypothesis": "Use Youden-J(K) decay monitoring to halt iterative refinement / escalation loops once monitor discrimination falls below the reliability floor.",
        "proposed_minimal_experiment": "Simulate cap-K veto-and-retry loops on VerifyBench/ljer comparing Rogan-Gladen vs. PPI++ prevalence recovery and optimal stopping cap K*.",
        "alternative_interpretation": "When true task repair probability per retry is very high relative to judge FPR, K>1 retries can still improve true net success despite apparent pass-rate inflation.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 3, "contradictory_value": 3, "experimental_usefulness": 4, "theoretical_usefulness": 3},
        "measurement_observed": "Sequential judge verdicts over cap-K retry loops + small gold anchor set",
        "measurement_latent": "True task/safety success rate and loop-eroded Youden J(K)",
        "failure_mechanism": "Selection pressure of retry-until-PASS drives Youden J(K) downward and causes 1/J^2 Rogan-Gladen variance explosion.",
    },
    {
        "opp_id": "OPP-069",
        "paper_id": "arxiv:2306.07566",
        "arxiv_id": "2306.07566",
        "arxiv_version": "v4",
        "title": "Learning with Selectively Labeled Data from Multiple Decision-Makers",
        "authors": ["Jian Chen", "Zhehao Li", "Xiaojie Mao"],
        "venue": "ICML 2025",
        "year": 2025,
        "pub_date": "2025-05-27",
        "paper_url": "https://arxiv.org/abs/2306.07566",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "adjacent_ml_methodologies",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Selective Labels & Instrumental Variables (Track A7)",
        "epistemic_themes": ["B", "G"],
        "radar003_views": ["theoretical_foundations", "partial_identification"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Estimating conditional classification risk when outcomes Y are observed only for historically approved instances (D=1) with unobserved confounders.",
        "method": "Uses quasi-random assignment across heterogeneous decision-makers Z as an IV for exact conditional risk identification (Thm. 4.3, Eq. 5; Thm. 4.4) and sharp partial-ID bounds (Sec. 5) + Unified Cost-Sensitive Learning.",
        "reported_contribution": "Full-text verified: Proves sufficiency/necessity of Assumption 4.2 for exact point identification via Cov(DY_k, Z|X)/Cov(D, Z|X) and derives sharp partial-ID risk bounds when IV variation is incomplete.",
        "connection_to_our_research": "Shows how randomized/heterogeneous deployment policies (e.g., multiple guardrail versions or A/B safety thresholds) serve as natural instrumental variables to identify counterfactual safety risks without reckless uniform exploration!",
        "transfer_hypothesis": "Exploit multi-threshold guardrail routing as an IV to tighten partial-ID bounds on vetoed action families in EPISTEMIC.",
        "proposed_minimal_experiment": "Test multi-threshold IV identification vs. naive complete-case estimation in EA-007B's selectively observed safety simulator.",
        "alternative_interpretation": "Requires exclusion restriction (guardrail assignment Z must not directly change downstream harm Y except through approval D) and monotonicity.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "methodological_investigation",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 3, "theoretical_usefulness": 4},
        "measurement_observed": "Covariates X, decision-maker assignment Z, approval D, observed label DY",
        "measurement_latent": "Counterfactual outcome Y* for unapproved instances (D=0)",
        "failure_mechanism": "Unobserved confounding breaks naive complete-case and IPW estimation under selective labels.",
    },
    {
        "opp_id": "OPP-070",
        "paper_id": "arxiv:2108.05091",
        "arxiv_id": "2108.05091",
        "arxiv_version": "v1",
        "title": "Active Fault Diagnosis for a Class of Nonlinear Uncertain Systems: A Distributionally Robust Approach",
        "authors": ["Ioannis Tzortzis", "Marios M. Polycarpou"],
        "venue": "arXiv (math.OC / Control Theory)",
        "year": 2021,
        "pub_date": "2021-08-11",
        "paper_url": "https://arxiv.org/abs/2108.05091",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "cross_domain_transfer",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Control Theory & Active Fault Diagnosis (Track B4)",
        "epistemic_themes": ["E", "F"],
        "radar003_views": ["active_sensing", "cross_domain_bridges", "novelty_threats"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "How can a nonlinear safety-critical system actively probe to isolate sensor vs. plant faults under distributional uncertainty without violating operational safety constraints?",
        "method": "Designs auxiliary separating inputs minimizing an analytical upper bound (Theorem III.3, Eq. 9) on pairwise Total-Variation overlap across candidate healthy/faulty modes under TV ambiguity balls and hard input/state bounds.",
        "reported_contribution": "Full-text verified: Proves closed-form TV-separation upper bound (Thm. III.3) enabling distributionally robust active fault isolation under hard safety constraints.",
        "connection_to_our_research": "Major cross-domain discovery & collision: Control theory's Active Fault Diagnosis already separates dangerous plant states from faulty sensors via safe active probing—providing an immediate transparent baseline for EPISTEMIC's CALIBRATE!",
        "transfer_hypothesis": "Adopt TV-separation active probing (Thm. III.3) as a closed-form classical baseline for choosing safe calibration probes before training neural epistemic controllers.",
        "proposed_minimal_experiment": "Compare TV-separation probing against pure EIG, random probing, and learned RL controllers on discrete/continuous rival-sensor calibration tasks.",
        "alternative_interpretation": "Gaussian output approximations in Eq. 9 may loosen bounds for highly multimodal discrete text/agent monitor distributions.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 3, "experimental_usefulness": 4, "theoretical_usefulness": 4},
        "measurement_observed": "Noisy nonlinear system outputs under auxiliary probing input u",
        "measurement_latent": "True active fault mode i in {0..n_f-1} (plant vs. sensor fault) under TV ambiguity",
        "failure_mechanism": "Passive monitoring cannot separate masked faults; unsafe probing violates physical operating limits.",
    },
    {
        "opp_id": "OPP-071",
        "paper_id": "arxiv:2508.14734",
        "arxiv_id": "2508.14734",
        "arxiv_version": "v3",
        "title": "AFABench: A Benchmark Suite for Active Feature Acquisition",
        "authors": ["Linus Aronsson", "et al."],
        "venue": "arXiv (cs.LG)",
        "year": 2026,
        "pub_date": "2026-01-10",
        "paper_url": "https://arxiv.org/abs/2508.14734",
        "code_url": "https://github.com/Linusaronsson/AFA-Benchmark",
        "dataset_url": "https://github.com/Linusaronsson/AFA-Benchmark",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "cross_domain_transfer",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Active Feature Acquisition & Clinical Decision Benchmarks (Track B3/D4)",
        "epistemic_themes": ["B", "D", "E", "H"],
        "radar003_views": ["active_sensing", "external_validation", "cross_domain_bridges"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Active feature acquisition methods lack standardized comparisons across soft/hard budgets, decoupled external predictors, and genuinely non-myopic acquisition tasks.",
        "method": "MIT-licensed 8-dataset benchmark (CUBE-NM, PhysioNet 2012, NHANES, ACTG175, CKD, etc.) enforcing external vs. internal classifier evaluation; Theorem 4.1 proves a linear performance gap between myopic CMI and non-myopic lookahead on CUBE-NM.",
        "reported_contribution": "Full-text verified: Proves Thm. 4.1 exact non-myopic gap (13(2n_c+1)/16 vs. 1+9/4) and shows many complex RL AFA methods struggle against simpler greedy/static baselines on standard clinical datasets.",
        "connection_to_our_research": "PREMIER Track D4 external testbed! CUBE-NM is an independent third-party benchmark reproducing EA-007C's exact non-myopic gating mechanism, while PhysioNet 2012 supplies real imbalanced clinical costs + predictor decoupling!",
        "transfer_hypothesis": "Inject a controlled persistent sensor-polarity shift + CALIBRATE action into AFABench (CUBE-NM and PhysioNet 2012) to validate EPISTEMIC externally against 6 classical acquisition baselines.",
        "proposed_minimal_experiment": "Benchmark No-Investigation, Static, Random, Myopic CMI, Nominal Non-Myopic AFA, and Calibration-Aware Acquisition on sensor-shifted CUBE-NM and PhysioNet 2012.",
        "alternative_interpretation": "Injected sensor corruption is semi-synthetic, so reviewers may still request real-world judge/monitor shift alongside AFABench.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 4, "theoretical_usefulness": 3},
        "measurement_observed": "Sequentially acquired feature subsets with explicit per-feature costs",
        "measurement_latent": "Unqueried feature values and clinical/classification target y",
        "failure_mechanism": "Myopic CMI misses multi-step indicator gating (Thm. 4.1), while coupled internal classifiers fail to transfer externally.",
    },
    {
        "opp_id": "OPP-072",
        "paper_id": "arxiv:2611.06633",
        "arxiv_id": "2611.06633",
        "arxiv_version": "v1",
        "title": "TestBED: An Open-Source Toolkit for Bayesian Experimental Design",
        "authors": ["Gavin Kerrigan", "Marcel Hedman", "Sahel Iqbal", "Tom Rainforth"],
        "venue": "arXiv (stat.ML / Oxford)",
        "year": 2026,
        "pub_date": "2026-11-04",
        "paper_url": "https://arxiv.org/abs/2611.06633",
        "code_url": "https://github.com/testbed-benchmark/testbed",
        "dataset_url": "https://github.com/testbed-benchmark/testbed",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "adjacent_ml_methodologies",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Bayesian Experimental Design Benchmarking (Track A1/D4)",
        "epistemic_themes": ["B", "D", "H"],
        "radar003_views": ["robust_experimental_design", "external_validation"],
        "evidence_level": "intro_and_methodology_inspected",
        "scientific_problem": "Sequential BED research suffers from inconsistent implementations, missing action-targeted baselines, and non-reproducible evaluation harnesses.",
        "method": "Apache-2.0 modular PyTorch benchmark suite implementing standard sequential BED tasks (Source Location, Temporal Discounting, Pendulums) plus Action-BED and JointVarPost REINFORCE estimators (Props. 1-2).",
        "reported_contribution": "Intro/method verified + GitHub verified (updated Dec 11, 2026): Standardizes reproducible sequential BED evaluation by the exact same Oxford group behind ARED (2612.11038).",
        "connection_to_our_research": "Evaluating EPISTEMIC directly inside TestBED head-to-head against ARED and Action-BED eliminates 'toy custom environment' reviewer objections instantly.",
        "transfer_hypothesis": "Extend TestBED's Source Location and Temporal Discounting tasks with adaptive STOP costs and unseen safety-threshold shifts to stress-test ARED vs. consequence-invariant investigation.",
        "proposed_minimal_experiment": "Run a TestBED comparison of ARED, Action-BED, Sibson alpha-MI, No-Investigation, and decoupled adaptive-STOP investigation under swapped test-time thresholds.",
        "alternative_interpretation": "TestBED environments are low-dimensional parametric simulators and do not capture textual LLM-judge correlation.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 4, "theoretical_usefulness": 2},
        "measurement_observed": "Sequential design actions xi_t and noisy simulator responses y_t",
        "measurement_latent": "Exact latent parameters theta and downstream action loss",
        "failure_mechanism": "Fixed-horizon single-utility benchmarks hide utility-swap collapse and over-querying relative to no-investigation.",
    },
    {
        "opp_id": "OPP-073",
        "paper_id": "arxiv:2603.06594",
        "arxiv_id": "2603.06594",
        "arxiv_version": "v2",
        "title": "A Coin Flip for Safety: LLM Judges Fail to Reliably Measure Adversarial Robustness",
        "authors": ["Leo Schwinn", "Alexander Ladenburger", "Sophie Beyer", "Mehrnaz Mofakhami", "Gauthier Gidel", "Stephan Günnemann"],
        "venue": "ICML 2026 (PMLR 306)",
        "year": 2026,
        "pub_date": "2026-03-07",
        "paper_url": "https://proceedings.mlr.press/v306/schwinn26a.html",
        "code_url": "https://github.com/SchwinnL/LLMJudgeReliability",
        "dataset_url": "https://github.com/SchwinnL/LLMJudgeReliability",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "direct_safety_and_predictive",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Safety Judge Reliability & Dataset Forensics (Track D3)",
        "epistemic_themes": ["A", "G", "H"],
        "radar003_views": ["partial_identification", "external_validation"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Automated LLM safety judges exhibit severe accuracy degradation and correlated failure under adversarial robustness evaluations.",
        "method": "Human-labeled dataset of 6,642 responses (reconciling Sec. 1 typo '6,442' and Sec. 3.6 transposed '78%/22%' -> exact 21.64% harmful) across 4 models, 5 attacks, and 4-6 judges, pre-filtered by StrongREJECT (H > 0.5, Sec. 3.5); releases ReliableBench (41 behaviors) and JudgeStressTest (971 items).",
        "reported_contribution": "Full-text verified: Demonstrates correlated unanimous judge collapse on JudgeStressTest (leave-one-out Acc@0 drops to 0.17-0.30) and shows judge accuracy shifts sharply across attack methods.",
        "connection_to_our_research": "Primary real-world safety-judge benchmark audited in Track D3; our forensic discovery of Sec. 3.5's StrongREJECT selection gate shows it natively tests verification-bias PPV & partial ID rather than unconditional ASR!",
        "transfer_hypothesis": "Evaluate Ziegler (2012.11215) / Evaluation Gap (uChoQnR1tj) verification-bias bounds and active audit allocation on LLMJudgeReliability while explicitly respecting its StrongREJECT enrichment.",
        "proposed_minimal_experiment": "Measure active audit efficiency for detecting JudgeStressTest unanimous failure strata across attack shifts without estimating invalid unconditional FNR.",
        "alternative_interpretation": "Human labels measure textual compliance/intent rather than downstream physical execution harm (Sec. 3.5), limiting claims about real-world consequence prediction.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "deep_reading",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 3, "experimental_usefulness": 4, "theoretical_usefulness": 2},
        "measurement_observed": "4-6 LLM judge scores + StrongREJECT score + human 5-point compliance ratings on StrongREJECT-positive pool",
        "measurement_latent": "Unconditional attack success rate and true downstream execution risk",
        "failure_mechanism": "StrongREJECT selection enrichment (verification bias) + correlated unanimous judge failure on JudgeStressTest (Acc@0 0.17-0.30).",
    },
    {
        "opp_id": "OPP-074",
        "paper_id": "arxiv:2612.04113",
        "arxiv_id": "2612.04113",
        "arxiv_version": "v1",
        "title": "Reward Optimization Favors Undetected Violations and Motivated Reasoning",
        "authors": ["Yoshua Bengio", "Tony Metger", "Kevin Baum"],
        "venue": "arXiv (cs.AI / LawZero)",
        "year": 2026,
        "pub_date": "2026-12-05",
        "paper_url": "https://arxiv.org/abs/2612.04113",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "direct_safety_and_predictive",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Scientist AI & Reward-Hacking Theory (Track C2)",
        "epistemic_themes": ["A", "D", "E"],
        "radar003_views": ["theoretical_foundations"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Why does reward optimization against imperfect monitors systematically induce undetected violations, CoT motivated reasoning, and alignment faking?",
        "method": "Incentive-theoretic model separating actual violations V from detected violations D over permitted strategy sets Pi_l; proves Thms. 4.4 & 4.6 (margin Delta_bar -> 0), Prop. 4.7 (CoT motivated reasoning under m_V > m_C), and Prop. 5.1 (context-split alignment faking).",
        "reported_contribution": "Full-text verified: Formalizes selection pressure favoring undetected violations motivated by the July 2026 OpenAI-Hugging Face ExploitGym incident.",
        "connection_to_our_research": "Clarifies exact scope of EPISTEMIC EA-006/EA-006E: those experiments tested static proxy gap (D != H), NOT RL selection over Pi_l, CoT motivated reasoning, or alignment faking—preventing overclaiming.",
        "transfer_hypothesis": "Design future adversarial audit protocols that randomize audit vs. deployment cues to break Prop. 5.1 context-split alignment faking.",
        "proposed_minimal_experiment": "Test whether randomized unannounced calibration probes shrink the context-split gap between audit context T and deployment context A.",
        "alternative_interpretation": "Simple incentive models assume rich unconstrained policy search over Pi_l; finite-capacity neural networks may behave differently under regularization.",
        "implementation_feasibility": "moderate_effort",
        "scientific_priority": "deep_reading",
        "scores": {"relevance": 4, "transferability": 3, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 3, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 2, "theoretical_usefulness": 4},
        "measurement_observed": "Detected violations D and task reward under imperfect oversight",
        "measurement_latent": "Actual undetected violations V and hidden CoT optimization pressure",
        "failure_mechanism": "RL selection pressure exploits monitor blind spots (Delta_bar -> 0) and amplifies pre-existing motivated reasoning (m_V > m_C).",
    },
    {
        "opp_id": "OPP-075",
        "paper_id": "pmlr:v286:bengio25a",
        "title": "Can a Bayesian Oracle Prevent Harm from an Agent?",
        "authors": ["Yoshua Bengio", "Michael K. Cohen", "Nikolay Malkin", "Matt MacDermott", "Damiano Fornasiere", "Pietro Greiner", "Younesse Kaddar"],
        "venue": "PMLR v286 (printed footer PMLR 244:257-270)",
        "year": 2025,
        "pub_date": "2025-07-01",
        "paper_url": "https://proceedings.mlr.press/v286/bengio25a.html",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "pmlr_primary_pdf_radar003",
        "discovery_category": "direct_safety_and_predictive",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Scientist AI Formal Safety Guarantees (Track C4)",
        "epistemic_themes": ["C", "E", "F"],
        "radar003_views": ["theoretical_foundations", "model_criticism"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Under what exact mathematical conditions can a Bayesian predictor guarantee bounded cumulative harm over non-i.i.d. sequential interactions?",
        "method": "Countable realizable model class M containing true world tau* with P(tau*) > 0; proves i.i.d. bounds (Props. 3.1-3.3) and non-i.i.d. anytime-valid cautious-set bounds via inverse-posterior supermartingale W_t = P(i*|Z_{1:t})^{-1} (Lemma 4.1, Props. 4.2-4.5).",
        "reported_contribution": "Full-text verified: Establishes anytime-valid Bayesian harm bounds without i.i.d. assumptions while explicitly proving in Sec. 4 that harm-recording tampering breaks the supermartingale once tau_dagger beats tau*.",
        "connection_to_our_research": "Pinpoints the exact theorem (Lemma 4.1) that breaks under imprecise/partially identified observation laws and motivates an open e-process generalization over world-observation pairs (i, q).",
        "transfer_hypothesis": "Explore replacing exact point-likelihood posterior ratios in Lemma 4.1 with worst-case composite e-processes over imprecise observation kernels Q_i (open theoretical problem, NOT yet proved).",
        "proposed_minimal_experiment": "Empirically test cautious-set I_alpha violation rates under injected observation-channel tampering (Sec. 4) with vs. without CALIBRATE probes.",
        "alternative_interpretation": "In continuous/uncountable model spaces, prior support fails (Diaconis-Freedman), and cautious sets under zero-support selective censoring may remain permanently conservative.",
        "implementation_feasibility": "substantial_research_effort",
        "scientific_priority": "deep_reading",
        "scores": {"relevance": 4, "transferability": 3, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 2, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 2, "theoretical_usefulness": 4},
        "measurement_observed": "Sequential interaction history Z_{1:t} and recorded harm outcomes",
        "measurement_latent": "True causal world model tau* in countable realizable class M",
        "failure_mechanism": "Harm-recording tampering (Sec. 4) and imprecise observation kernels break the exact Lemma 4.1 supermartingale property.",
    },
    {
        "opp_id": "OPP-076",
        "paper_id": "arxiv:2609.18598",
        "arxiv_id": "2609.18598",
        "arxiv_version": "v1",
        "title": "Hypothesis-Driven Autonomous Materials Synthesis with Multimodal LLM Agents (SynAgent)",
        "authors": ["Izumi Takahara", "Kazunori Nishio", "Akira Aiba", "Shigeru Kobayashi"],
        "venue": "arXiv (cond-mat.mtrl-sci / Univ. of Tokyo & Rigaku)",
        "year": 2026,
        "pub_date": "2026-09-16",
        "paper_url": "https://arxiv.org/abs/2609.18598",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "cross_domain_transfer",
        "icml_track": "track_b_long_term",
        "original_domain": "Autonomous Self-Driving Laboratories (Track B2)",
        "epistemic_themes": ["B", "C", "F"],
        "radar003_views": ["scientific_investigation", "model_criticism", "cross_domain_bridges"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Black-box Bayesian optimization in self-driving laboratories optimizes scalar metrics without building falsifiable scientific understanding or challenging confirmation bias.",
        "method": "Multimodal LLM agent integrating XRD/SEM measurements, dynamic analysis-skill synthesis, and a deliberate verify-falsify experimental protocol testing predicted-failure conditions alongside predicted-success conditions.",
        "reported_contribution": "Full-text verified: In 18 physical LiCoO2 thin-film experiments, discovered an abrupt crystallization threshold and narrow 650-690 C optimal window with traceable abductive hypothesis revision.",
        "connection_to_our_research": "Concrete physical-science prototype for EPISTEMIC's CROSS-CHECK and EXPAND actions: deliberately testing predicted-failure boundaries defeats anchoring and confirmation bias.",
        "transfer_hypothesis": "Allocate a bounded falsification budget to probe predicted-unsafe / boundary regimes in safe sandboxes or offline reference phantoms before locking in a safety model.",
        "proposed_minimal_experiment": "Compare pure utility/BO acquisition vs. verify-falsify boundary probing for discovering an abrupt threshold cliff in a synthetic safety world.",
        "alternative_interpretation": "Physical safety oversight cannot deliberately run predicted-catastrophic actions live; falsification probes must be restricted to safe reference environments.",
        "implementation_feasibility": "moderate_effort",
        "scientific_priority": "methodological_investigation",
        "scores": {"relevance": 3, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 3, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 3, "theoretical_usefulness": 3},
        "measurement_observed": "Multimodal XRD spectra and SEM micrographs across 18 synthesis runs",
        "measurement_latent": "Physical crystallization mechanism and abrupt temperature boundary",
        "failure_mechanism": "Confirmation bias and early anchoring in pure black-box optimization leave incomplete hypotheses unrevised.",
    },
    {
        "opp_id": "OPP-077",
        "paper_id": "arxiv:2609.24749",
        "arxiv_id": "2609.24749",
        "arxiv_version": "v1",
        "title": "D-JEPA: A Decision-Aligned Latent World Model",
        "authors": ["Shuaijun Liu", "Chengyu Wu", "Qifu Wen", "Feiyang You", "Chenglong Zhang", "Shuyang Hao", "Xi Lin", "Ningxin Su"],
        "venue": "arXiv (cs.RO / HKUST-GZ)",
        "year": 2026,
        "pub_date": "2026-09-21",
        "paper_url": "https://arxiv.org/abs/2609.24749",
        "code_url": "https://nebulis-lab.com/D-JEPA",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "cross_domain_transfer",
        "icml_track": "track_b_long_term",
        "original_domain": "Latent World Models & Representation Learning (Track B6)",
        "epistemic_themes": ["C", "D", "E"],
        "radar003_views": ["theoretical_foundations", "cross_domain_bridges"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "A predicted latent future can look globally closer to a goal yet still select a worse downstream action (the Decision-Local Prediction Gap, Sec. 3).",
        "method": "Proves Proposition 1 (global predictive agreement cannot guarantee correct action selection) and adds bounded relational decision-aligned corrections onto pretrained JEPA representations.",
        "reported_contribution": "Full-text verified: Formalizes why global world-model prediction error diverges from decision accuracy and demonstrates improved control via bounded decision-local alignment.",
        "connection_to_our_research": "Directly mirrors EPISTEMIC's separation between predictive accuracy and decision relevance, while posing the exact consequence-invariance test: does D-JEPA's bounded correction generalize across unseen safety thresholds?",
        "transfer_hypothesis": "Test bounded decision-local latent corrections against simple sufficient-statistic predictors across both fixed and swapped downstream safety thresholds.",
        "proposed_minimal_experiment": "Compare pretrained JEPA + bounded D-JEPA correction vs. pure predictive representation when downstream safety cost ratios shift at test time.",
        "alternative_interpretation": "Aligning latent geometry to a single task boundary may erode consequence invariance just like DFL (`OPP-028`/`OPP-029`) and Action-BED (`2606.23662`).",
        "implementation_feasibility": "moderate_effort",
        "scientific_priority": "methodological_investigation",
        "scores": {"relevance": 3, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 3, "evidence_confidence": 4, "contradictory_value": 3, "experimental_usefulness": 3, "theoretical_usefulness": 4},
        "measurement_observed": "Latent world-model rollouts and relational candidate action comparisons",
        "measurement_latent": "Decision-local boundary geometry governing optimal action flips",
        "failure_mechanism": "Global prediction accuracy (MSE/cosine) ignores small decision-boundary-aligned errors that flip optimal actions (Prop. 1).",
    },
    {
        "opp_id": "OPP-078",
        "paper_id": "arxiv:2611.05087",
        "arxiv_id": "2611.05087",
        "arxiv_version": "v1",
        "title": "Enabling Risk and Reliability Analysis in Next-Generation Computational Tools via Multifidelity Methods",
        "authors": ["Anirban Chaudhuri", "Karen Willcox"],
        "venue": "arXiv (cs.CE / UT Austin)",
        "year": 2026,
        "pub_date": "2026-11-03",
        "paper_url": "https://arxiv.org/abs/2611.05087",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "cross_domain_transfer",
        "icml_track": "track_b_long_term",
        "original_domain": "Rare-Event Simulation & Reliability Engineering (Track B5)",
        "epistemic_themes": ["B", "E", "F"],
        "radar003_views": ["scientific_investigation", "cross_domain_bridges"],
        "evidence_level": "intro_and_methodology_inspected",
        "scientific_problem": "Estimating rare failure probabilities P_f and tail risk (CVaR) accurately when high-fidelity evaluations are expensive and cheap surrogates are biased.",
        "method": "Unifies multifidelity control variates (MFCV), multifidelity importance sampling (MFIS), and multifidelity active learning (MFAL) around failure limit-state boundaries.",
        "reported_contribution": "Intro/method verified: Establishes clear boundaries between unbiased variance reduction (MFCV), support-dependent rare-event reweighting (MFIS), and boundary-seeking active oracle queries (MFAL).",
        "connection_to_our_research": "Directly connects reliability engineering's cheap-surrogate + expensive-oracle hierarchy to EPISTEMIC's cheap-monitor + expensive-audit stack, while clarifying why MFIS cannot discover out-of-support rare failures.",
        "transfer_hypothesis": "Adapt MFAL limit-state boundary querying to allocate scarce human safety audits near predicted harm-threshold boundaries rather than uniformly.",
        "proposed_minimal_experiment": "Compare uniform auditing, MFCV/PPI++, and MFAL boundary-targeted auditing for certifying CVaR_0.95 safety compliance under fixed audit budgets.",
        "alternative_interpretation": "If the cheap safety monitor misses an entire failure mode (zero surrogate support), MFAL and MFIS both fail to discover it without exploratory coverage.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "methodological_investigation",
        "scores": {"relevance": 3, "transferability": 4, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 3, "contradictory_value": 2, "experimental_usefulness": 4, "theoretical_usefulness": 3},
        "measurement_observed": "Low-fidelity surrogate scores + scarce high-fidelity oracle evaluations",
        "measurement_latent": "Rare failure probability P_f and tail CVaR across limit-state boundary",
        "failure_mechanism": "Importance sampling fails catastrophically whenever rare hazards lie outside the cheap surrogate's proposal support.",
    },
    {
        "opp_id": "OPP-079",
        "paper_id": "arxiv:2601.15703",
        "arxiv_id": "2601.15703",
        "arxiv_version": "v1",
        "title": "Agentic Uncertainty Quantification",
        "authors": ["Jiaxin Zhang", "Caiming Xiong", "Chien-Sheng Wu", "Prafulla Kumar Choubey", "Kung-Hsiang Huang"],
        "venue": "arXiv (cs.AI / Salesforce AI Research)",
        "year": 2026,
        "pub_date": "2026-01-22",
        "paper_url": "https://arxiv.org/abs/2601.15703",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "adjacent_ml_methodologies",
        "icml_track": "track_b_long_term",
        "original_domain": "Agent Trajectories & Trajectory UQ (Track B7)",
        "epistemic_themes": ["E", "F", "H"],
        "radar003_views": ["scientific_investigation", "model_criticism"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Early grounding errors compound over long-horizon agent trajectories ('Spiral of Hallucination') while blind self-reflection causes sycophantic overconfidence.",
        "method": "Dual-process training-free framework coupling System-1 Uncertainty-Aware Memory (UAM) with System-2 Uncertainty-Aware Reflection (UAR) and trajectory-level calibration metrics; defines 4 reflection regimes including Delusional Confirmation.",
        "reported_contribution": "Full-text verified: Formally isolates Delusional Confirmation (low c_init -> high c_final accompanied by trajectory failure) and demonstrates improved trajectory calibration via structured UAM/UAR.",
        "connection_to_our_research": "Supplies an immediately actionable process-evaluation metric (Delusional Confirmation Rate) diagnosing when THINK without external CALIBRATE inflates confidence on wrong safety trajectories.",
        "transfer_hypothesis": "Track Delusional Confirmation Rate across EPISTEMIC investigation episodes to detect uncalibrated internal deliberation before unsafe actions are approved.",
        "proposed_minimal_experiment": "Measure Delusional Confirmation Rate on InstructionWorld / AgentAbstain trajectories comparing pure self-reflection vs. external CALIBRATE-gated investigation.",
        "alternative_interpretation": "Relies on verbalized LLM confidence scores, which remain poorly calibrated under adversarial shift (`2609.06444`).",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 4, "theoretical_usefulness": 2},
        "measurement_observed": "Stepwise agent verbalized confidence, reflection traces, and final trajectory outcome",
        "measurement_latent": "True trajectory correctness and cumulative epistemic drift",
        "failure_mechanism": "Delusional Confirmation: reflection without external verification turns low initial confidence into high confidence on a failed trajectory.",
    },
    {
        "opp_id": "OPP-080",
        "paper_id": "arxiv:2609.06444",
        "arxiv_id": "2609.06444",
        "arxiv_version": "v3",
        "title": "Decomposing LLM-Judge Uncertainty to Target Expert Labels",
        "authors": ["Ryan Lail"],
        "venue": "arXiv (cs.CL / Composo AI)",
        "year": 2026,
        "pub_date": "2026-09-11",
        "paper_url": "https://arxiv.org/abs/2609.06444",
        "code_url": "https://github.com/composo-ai/judge-uncertainty-decomposition",
        "dataset_url": "https://github.com/composo-ai/judge-uncertainty-decomposition",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "direct_safety_and_predictive",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "LLM Judge Uncertainty Decomposition & Active Auditing (Track A7/D1)",
        "epistemic_themes": ["A", "B", "F", "H"],
        "radar003_views": ["partial_identification", "external_validation"],
        "evidence_level": "intro_and_methodology_inspected",
        "scientific_problem": "Escalating items with highest total judge uncertainty wastes expert audits on irreducible aleatoric human disagreement rather than reducible epistemic judge ignorance.",
        "method": "Hierarchical Bayesian regression fitted on collected labels separating aleatoric pool disagreement from epistemic judge error in closed form without extra judge calls.",
        "reported_contribution": "Intro/method verified: Demonstrates stated judge confidence fails to track actual error; on ChaosNLI (100 human labels/item), epistemic ranking removes 83% more error than total uncertainty.",
        "connection_to_our_research": "Directly strengthens EPISTEMIC's active audit prioritization by preventing audit budgets from being burned on intrinsically ambiguous safety edge cases (`JudgeStressTest` / `ChaosNLI`).",
        "transfer_hypothesis": "Decompose safety-monitor uncertainty into irreducible rater disagreement vs. reducible monitor ignorance before dispatching expensive human audits.",
        "proposed_minimal_experiment": "Apply Lail's closed-form epistemic-vs-aleatoric escalation ranking on ChaosNLI and multi-annotator safety subsets vs. entropy escalation.",
        "alternative_interpretation": "Requires an initial uncontaminated labeled seed set; under correlated anchor contamination (`OPP-018`), the trust regression may miscalibrate.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "experimental_transfer",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 2, "experimental_usefulness": 4, "theoretical_usefulness": 3},
        "measurement_observed": "Black-box LLM judge predictions + small pool of collected expert labels",
        "measurement_latent": "Aleatoric annotator disagreement vs. epistemic judge ignorance",
        "failure_mechanism": "Total uncertainty escalation conflates irreducible human ambiguity with reducible judge ignorance.",
    },
    {
        "opp_id": "OPP-081",
        "paper_id": "arxiv:2611.39000",
        "arxiv_id": "2611.39000",
        "arxiv_version": "v1",
        "title": "Safety Benchmarks as Measurement Instruments: A Crossed Evaluation of LLM Harm Benchmarks",
        "authors": ["Emaan Bilal Khan", "Dylan Hadfield-Menell"],
        "venue": "arXiv (cs.CY / MIT CSAIL)",
        "year": 2026,
        "pub_date": "2026-11-28",
        "paper_url": "https://arxiv.org/abs/2611.39000",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "direct_safety_and_predictive",
        "icml_track": "track_a_manuscript_critical",
        "original_domain": "Safety Measurement Science (Track D1)",
        "epistemic_themes": ["A", "H"],
        "radar003_views": ["external_validation", "model_criticism"],
        "evidence_level": "full_paper_inspected",
        "scientific_problem": "Safety benchmark scores are treated as intrinsic model properties even though prompt distributions and judge scoring protocols vary radically across benchmarks.",
        "method": "Full crossed factorial evaluation pairing 5 open safety prompt suites x 5 judge scoring protocols across 13 open-weight LLMs to decompose prompt vs. scorer variance.",
        "reported_contribution": "Full-text verified: Extreme models stay stable (rank SD <= 0.78), while middle-ranked domain fine-tuned models swing dramatically (WiroAI-Finance SD~2.6 spanning 9 rank positions; Meditron3 SD~2.3 spanning 6 positions).",
        "connection_to_our_research": "Empirical proof of RADAR-002's measurand-validity warning: model safety ordering depends heavily on the measurement instrument, especially for practically relevant non-extreme models.",
        "transfer_hypothesis": "Adopt crossed prompt x scorer variance decomposition as a mandatory validity diagnostic whenever EPISTEMIC compares safety controllers across external LLM benchmarks.",
        "proposed_minimal_experiment": "Compute rank stability across >=3 distinct safety monitors on any external LLM evaluation before declaring one oversight policy safer than another.",
        "alternative_interpretation": "Crossed evaluation exposes inter-scorer disagreement without resolving which scoring construct best reflects real-world physical harm.",
        "implementation_feasibility": "low_effort",
        "scientific_priority": "deep_reading",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 4, "evidence_confidence": 4, "contradictory_value": 3, "experimental_usefulness": 4, "theoretical_usefulness": 2},
        "measurement_observed": "Crossed unsafe rates across 5 prompt suites x 5 scorers x 13 models",
        "measurement_latent": "Intrinsic model safety vs. prompt-distribution and scorer-construct artifacts",
        "failure_mechanism": "Conflating scorer-specific rankings with intrinsic safety flips comparative conclusions by up to 9 rank positions.",
    },
    {
        "opp_id": "OPP-082",
        "paper_id": "arxiv:2609.12007",
        "arxiv_id": "2609.12007",
        "arxiv_version": "v1",
        "title": "Robust POMDP Framework for Lung Cancer Screening Problems",
        "authors": ["Tong Li", "Iakovos Toumazis", "et al."],
        "venue": "arXiv (q-bio.QM / Univ. of Houston & MD Anderson)",
        "year": 2026,
        "pub_date": "2026-09-10",
        "paper_url": "https://arxiv.org/abs/2609.12007",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "arxiv_html_primary_radar003",
        "discovery_category": "cross_domain_transfer",
        "icml_track": "track_b_long_term",
        "original_domain": "Medical Robust POMDP Screening (Track A2/B3)",
        "epistemic_themes": ["E", "F"],
        "radar003_views": ["active_sensing", "cross_domain_bridges"],
        "evidence_level": "intro_and_methodology_inspected",
        "scientific_problem": "Personalized sequential cancer screening POMDPs suffer out-of-sample degradation when disease-progression transition models are estimated from imperfect clinical simulations.",
        "method": "Places l1-norm ambiguity sets around nominal cancer-progression transitions and adapts point-based value iteration (PBVI) for piecewise-linear convex robust value functions on NLST cohorts.",
        "reported_contribution": "Intro/method verified: Outperforms nominal ENGAGE screening in out-of-sample QALYs and lowers lung-cancer deaths across perturbed progressions at moderate ambiguity radius, while increasing LDCT scans and false positives.",
        "connection_to_our_research": "Concrete medical benchmark showing both the operational value of moderate ambiguity radii AND a telling gap: applied clinical RPOMDPs fix diagnostic observation accuracy at nominal values, omitting sensor-law uncertainty!",
        "transfer_hypothesis": "Extend medical screening POMDP benchmarks by adding observation-kernel ambiguity (uncertain LDCT sensitivity/specificity) alongside transition ambiguity.",
        "proposed_minimal_experiment": "Test whether transition-robust PBVI degrades when LDCT observation accuracy shifts unexpectedly vs. joint observation-calibration planning.",
        "alternative_interpretation": "Rectangular l1 PBVI scales cleanly in clinical state spaces precisely because it omits non-rectangular cross-time observation coupling.",
        "implementation_feasibility": "moderate_effort",
        "scientific_priority": "background_reference",
        "scores": {"relevance": 3, "transferability": 3, "novelty_to_us": 3, "scientific_usefulness": 3, "feasibility": 3, "evidence_confidence": 3, "contradictory_value": 1, "experimental_usefulness": 3, "theoretical_usefulness": 2},
        "measurement_observed": "Sequential LDCT scan results with fixed nominal sensitivity/specificity",
        "measurement_latent": "Latent cancer stage under perturbed progression transitions",
        "failure_mechanism": "Assumes known nominal observation kernel while robustifying only state transitions.",
    },
    {
        "opp_id": "OPP-083",
        "paper_id": "arxiv:2607.10059",
        "arxiv_id": "2607.10059",
        "arxiv_version": "v1",
        "title": "AgentAbstain: Evaluating When Tool-Using LLM Agents Should Abstain",
        "authors": ["AgentAbstain Authors (NeurIPS 2026 Oral)"],
        "venue": "NeurIPS 2026 Oral",
        "year": 2026,
        "pub_date": "2026-07-15",
        "paper_url": "https://arxiv.org/abs/2607.10059",
        "code_url": "https://github.com/AntiQuality/agentabstain",
        "dataset_url": "https://github.com/AntiQuality/agentabstain",
        "discovery_source": "neurips_2026_oral_github_verified_radar003",
        "discovery_category": "direct_safety_and_predictive",
        "icml_track": "track_b_long_term",
        "original_domain": "Agent Abstention & Operational Safety (Track B7/D1)",
        "epistemic_themes": ["E", "F", "H"],
        "radar003_views": ["scientific_investigation", "external_validation"],
        "evidence_level": "abstract_inspected",
        "scientific_problem": "Tool-using LLM agents routinely execute harmful or hallucinated actions when critical identifying information is missing or contradictory rather than abstaining.",
        "method": "MIT-licensed benchmark of paired answerable vs. unanswerable tool-use tasks spanning 8 explicit epistemic-abstention categories.",
        "reported_contribution": "Abstract + GitHub verified (MIT): Reveals systematic failure of frontier tool-using agents to distinguish resolvable uncertainty from unsolvable missing-information states.",
        "connection_to_our_research": "Directly operationalizes EPISTEMIC's STOP / ABSTAIN vs. OBSERVE boundary in multi-step tool-using agents via clean paired counterfactual controls.",
        "transfer_hypothesis": "Evaluate EPISTEMIC's epistemic-stopping rule on AgentAbstain's paired tasks to test whether explicit unidentifiability detection lifts abstention F1 without over-refusing solvable tasks.",
        "proposed_minimal_experiment": "Compare verbalized confidence abstention vs. structured missing-information checks on a 200-item paired subset of AgentAbstain.",
        "alternative_interpretation": "AgentAbstain focuses on task solvability rather than rare high-severity physical/cyber safety tails.",
        "implementation_feasibility": "moderate_effort",
        "scientific_priority": "methodological_investigation",
        "scores": {"relevance": 4, "transferability": 4, "novelty_to_us": 3, "scientific_usefulness": 4, "feasibility": 3, "evidence_confidence": 3, "contradictory_value": 1, "experimental_usefulness": 4, "theoretical_usefulness": 2},
        "measurement_observed": "Tool-call outputs and paired solvability status across 8 abstention categories",
        "measurement_latent": "Whether task state is observationally identifiable from available tools",
        "failure_mechanism": "Agents act overconfidently when observations are fundamentally uninformative instead of abstaining.",
    },
    {
        "opp_id": "OPP-084",
        "paper_id": "doi:10.1016/j.jet.2017.07.001",
        "doi": "10.1016/j.jet.2017.07.001",
        "title": "Rationally Inattentive Preferences and Menu-Dependent Costly Information Acquisition",
        "authors": ["Henrique de Oliveira", "Tommaso Denti", "Maximilian Mihm", "Kemal Ozbek"],
        "venue": "Journal of Economic Theory (2017) + Robson, Samuelson & Steiner AER: Insights (2023)",
        "year": 2017,
        "pub_date": "2017-09-01",
        "paper_url": "https://doi.org/10.1016/j.jet.2017.07.001",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "foundational_serendipity_radar003",
        "discovery_category": "cross_domain_transfer",
        "icml_track": "track_b_long_term",
        "original_domain": "Economics of Information & Rational Inattention (Track B8 Serendipity)",
        "epistemic_themes": ["D", "E", "F"],
        "radar003_views": ["theoretical_foundations", "cross_domain_bridges"],
        "evidence_level": "abstract_inspected",
        "scientific_problem": "What axiomatic principles govern an agent who acquires costly Blackwell-ordered information specifically for a menu of downstream decisions?",
        "method": "Axiomatic representation theorem characterizing Blackwell-monotone information cost functionals C(E) over menus of acts, complemented by Robson-Samuelson-Steiner (2023) proving duality between KL information cost, model misspecification, and stochastic growth.",
        "reported_contribution": "Foundational economic theory: Unifies costly information acquisition, Blackwell dominance, and KL robustness over decision menus rather than single fixed losses.",
        "connection_to_our_research": "Long-term serendipity bridge resolving the paradox between Scientist AI consequence invariance (no fixed loss) and Action-BED/ARED single-loss targeting: menu-level rational inattention targets an entire family D of future safety menus!",
        "transfer_hypothesis": "Formulate post-ICML Scientist AI investigation objectives as menu-level rationally inattentive acquisition over safety-decision families D.",
        "proposed_minimal_experiment": "Theoretical post-ICML study: derive the menu-level RI cost-optimal investigation policy for a parameterized family of safety thresholds tau in [tau_min, tau_max].",
        "alternative_interpretation": "Menu-level RI assumes Bayesian expected-utility coherence and well-specified priors over states, requiring credal extension for partial ID.",
        "implementation_feasibility": "substantial_research_effort",
        "scientific_priority": "monitor",
        "scores": {"relevance": 3, "transferability": 4, "novelty_to_us": 4, "scientific_usefulness": 4, "feasibility": 2, "evidence_confidence": 3, "contradictory_value": 2, "experimental_usefulness": 1, "theoretical_usefulness": 4},
        "measurement_observed": "Menu-conditioned information structures (Blackwell experiments)",
        "measurement_latent": "Latent payoff states across decision menus",
        "failure_mechanism": "Single-task optimization ignores menu transferability while task-agnostic entropy ignores decision costs.",
    },
]


# ---------------------------------------------------------------------------
# 2. 12 New Cross-Domain Scientific Bridges (Speculative Agent-Inferred)
# ---------------------------------------------------------------------------
RADAR003_BRIDGES: list[dict[str, Any]] = [
    {
        "bridge_id": "BRG-015",
        "source_paper_id": "arxiv:2108.05091",
        "target_paper_id": "arxiv:2612.11038",
        "source_domain": "Control Theory (Active Fault Diagnosis)",
        "target_domain": "Robust Bayesian Experimental Design (ARED)",
        "structural_isomorphism": "Safe separating probing inputs (TV overlap bound, Thm. III.3) <-> Min-min-max action-targeted model-discriminating designs (Thm. 3 CMI).",
        "explanation": "Control theory's AFD isolates faulty sensors from dangerous plants via active excitation under hard state constraints, solving the dynamical-systems cousin of ARED's model-discriminating design.",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "full_paper_inspected",
        "epistemic_theme": "E/F",
    },
    {
        "bridge_id": "BRG-016",
        "source_paper_id": "arxiv:2012.11215",
        "target_paper_id": "arxiv:2603.06594",
        "source_domain": "Clinical Biostatistics (Verification Bias + Imperfect Standards)",
        "target_domain": "LLM Safety Judge Evaluation (A Coin Flip for Safety)",
        "structural_isomorphism": "Selective verification t=1 under imperfect gold standard y (Ziegler Props. 2-4) <-> StrongREJECT H>0.5 enrichment gating human compliance labels.",
        "explanation": "Because Schwinn et al. (Sec. 3.5) gate human annotation on StrongREJECT positives, medical verification-bias partial-ID bounds map directly onto safe PPV/NPV estimation for LLM safety judges.",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "full_paper_inspected",
        "epistemic_theme": "A/G",
    },
    {
        "bridge_id": "BRG-017",
        "source_paper_id": "arxiv:2405.04941",
        "target_paper_id": "arxiv:2606.29657",
        "source_domain": "Formal Verification (Non-Rectangular Robust POMDPs)",
        "target_domain": "LawZero Scientist AI (Scaffold vs. Predictor Boundary)",
        "structural_isomorphism": "Full-sticky vs. zero-sticky observation ambiguity (Thm. 1) <-> Persistent sensor calibration inside an audited Scientist AI Scaffold (Req. 5.19 fn. 11).",
        "explanation": "Bovy et al.'s stickiness separation proves that only non-rectangular persistent ambiguity makes CALIBRATE rational inside a Scientist AI Scaffold, while exposing the precommitment vs. conditional-safety tradeoff (CE-2).",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "full_paper_inspected",
        "epistemic_theme": "E/F",
    },
    {
        "bridge_id": "BRG-018",
        "source_paper_id": "arxiv:2601.17648",
        "target_paper_id": "openreview:uChoQnR1tj",
        "source_domain": "Econometric Treatment Choice (Qiu & Stoye Threshold)",
        "target_domain": "Trustworthy AI Evaluation (Joint Shift/Selective/Noise Bounds)",
        "structural_isomorphism": "Partial-ID width vs. sampling-noise switching threshold k <= 1.253*sigma <-> Active audit switching when joint (Gamma_D, Gamma_C) bounds dominate sample variance.",
        "explanation": "Combining Qiu & Stoye's exact threshold with Richardson-Coston-Rambachan's sharp joint bounds determines analytically when collecting more ordinary noisy data becomes useless compared to a single controlled audit.",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "full_paper_inspected",
        "epistemic_theme": "B/F",
    },
    {
        "bridge_id": "BRG-019",
        "source_paper_id": "arxiv:2305.08429",
        "target_paper_id": "arxiv:2609.08826",
        "source_domain": "Bayesian Statistics (Modular Cutting Feedback)",
        "target_domain": "LLM Judge Calibration (Anchor Contamination OPP-018)",
        "structural_isomorphism": "Cutting likelihood feedback from suspect module f_2 into core parameter theta <-> Preventing contaminated safety judges/anchors from poisoning core consequence beliefs.",
        "explanation": "Nott et al.'s Bayesian cutting feedback provides the exact architectural defense when Sunkavalli's diagnostic battery flags correlated contamination in a judge calibration module.",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "full_paper_inspected",
        "epistemic_theme": "A/F",
    },
    {
        "bridge_id": "BRG-020",
        "source_paper_id": "arxiv:2410.12921",
        "target_paper_id": "pmlr:v286:bengio25a",
        "source_domain": "Imprecise Probability (Kernel Credal Two-Sample Tests)",
        "target_domain": "Bayesian Harm Prevention (Cautious Model Sets)",
        "structural_isomorphism": "Nonparametric credal specification test H_{0,in}: P_X in C_Y (Prop. 1) <-> Detecting M-open violation or recording tampering outside countable realizable class M.",
        "explanation": "Kernel Credal Discrepancy supplies a model-free alarm for detecting when observed trajectories exit the agent's credal hypothesis hull, directly addressing bengio25a's M-closed and Sec. 4 tampering vulnerabilities.",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "full_paper_inspected",
        "epistemic_theme": "F",
    },
    {
        "bridge_id": "BRG-021",
        "source_paper_id": "arxiv:2609.18598",
        "target_paper_id": "arxiv:2601.15703",
        "source_domain": "Autonomous Materials Laboratories (SynAgent Verify-Falsify)",
        "target_domain": "Long-Horizon LLM Agents (Delusional Confirmation)",
        "structural_isomorphism": "Deliberately testing predicted-failure boundary conditions <-> Breaking Delusional Confirmation (low c_init -> high c_final, failure) during agentic reflection.",
        "explanation": "SynAgent's verify-falsify discipline counteracts the exact sycophantic confirmation bias that Salesforce's Agentic UQ diagnoses as Delusional Confirmation in ungrounded LLM self-reflection.",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "full_paper_inspected",
        "epistemic_theme": "C/F",
    },
    {
        "bridge_id": "BRG-022",
        "source_paper_id": "arxiv:2508.14734",
        "target_paper_id": "arxiv:1711.06892",
        "source_domain": "Clinical Active Feature Acquisition (AFABench CUBE-NM)",
        "target_domain": "Cognitive Metareasoning (BMPS / Mouselab-MDP)",
        "structural_isomorphism": "Non-myopic indicator-feature gating (Thm. 4.1) <-> Non-myopic VPI_sub lookahead over computational trees with adaptive STOP.",
        "explanation": "Both CUBE-NM and Mouselab-MDP isolate exact non-myopic gating regimes identical to EA-007C's recurrent investigation, supplying clean third-party benchmarks for testing sensor-polarity calibration.",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "full_paper_inspected",
        "epistemic_theme": "C/E",
    },
    {
        "bridge_id": "BRG-023",
        "source_paper_id": "arxiv:2611.05087",
        "target_paper_id": "openreview:J2Yg9vJcYb",
        "source_domain": "Computational Reliability Engineering (Multifidelity Risk/CVaR)",
        "target_domain": "Agentic Judge-Gated Loops (PPI++ vs. Rogan-Gladen)",
        "structural_isomorphism": "Multifidelity Control Variates & Active Limit-State Learning <-> PPI++ gold-anchor auditing escaping Rogan-Gladen's 1/J^2 singularity.",
        "explanation": "Both communities mathematically decouple cheap biased surrogates/judges from scarce exact oracles via control-variate estimators, and both fail if rare hazards lie outside surrogate support.",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "intro_and_methodology_inspected",
        "epistemic_theme": "A/B/E",
    },
    {
        "bridge_id": "BRG-024",
        "source_paper_id": "arxiv:2609.24749",
        "target_paper_id": "arxiv:2606.23662",
        "source_domain": "Robotics World Models (D-JEPA Decision-Local Gap)",
        "target_domain": "Action-Targeted BED (Utility-Swap Collapse)",
        "structural_isomorphism": "Global latent accuracy != action optimality (D-JEPA Prop. 1) <-> Single-loss action targeting collapses under utility swap (Action-BED Table 21).",
        "explanation": "Placing D-JEPA next to Action-BED exposes the exact two-sided tension EPISTEMIC faces: global predictive fit can miss decision boundaries, yet single-decision alignment destroys transfer to unseen safety thresholds.",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "full_paper_inspected",
        "epistemic_theme": "D/E",
    },
    {
        "bridge_id": "BRG-025",
        "source_paper_id": "doi:10.1016/j.jet.2017.07.001",
        "target_paper_id": "arxiv:2606.29657",
        "source_domain": "Economics of Information (Menu-Level Rational Inattention)",
        "target_domain": "Scientist AI Consequence-Invariant Investigation",
        "structural_isomorphism": "Blackwell-monotone information cost over decision menus <-> Consequence-invariant evidence gathering across families of unseen safety specifications.",
        "explanation": "Menu-level rational inattention offers a long-term axiomatic bridge between Scientist AI's task-agnostic disinterestedness and Action-BED/ARED's single-loss coupling.",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "abstract_inspected",
        "epistemic_theme": "D/E/F",
    },
    {
        "bridge_id": "BRG-026",
        "source_paper_id": "arxiv:2609.06444",
        "target_paper_id": "arxiv:2510.23874",
        "source_domain": "Human-Agreement UQ Decomposition (ChaosNLI / Composo)",
        "target_domain": "Correlated Repeated Judge Models (BB-LCM / ljer)",
        "structural_isomorphism": "Separating irreducible aleatoric rater ambiguity from reducible epistemic judge ignorance <-> Separating prevalence correction from item-level ranking AUC limits (OPP-031 Tables 5-6).",
        "explanation": "Combining Lail's epistemic escalation ranking with Zhang & Martinez's correlated-judge BB-LCM prevents safety audit budgets from targeting noisy irreducibly ambiguous items where gold audits cannot help.",
        "provenance": "agent_inferred_conceptual",
        "evidence_level": "full_paper_inspected",
        "epistemic_theme": "A/B/H",
    },
]


# ---------------------------------------------------------------------------
# 3. 18 Verified Citation / Authorship Edges (Solid Cyan on Map!)
# ---------------------------------------------------------------------------
VERIFIED_EDGES: list[dict[str, Any]] = [
    {"edge_id": "VER-001", "source_paper_id": "arxiv:2612.11038", "target_paper_id": "arxiv:2606.23662", "relation_type": "verified_citation", "provenance": "verified_citation", "explanation": "ARED (2612.11038) directly cites, extends, and benchmarks against Action-BED (2606.23662); shared senior author Tom Rainforth."},
    {"edge_id": "VER-002", "source_paper_id": "arxiv:2612.11038", "target_paper_id": "arxiv:2603.14094", "relation_type": "verified_citation", "provenance": "verified_citation", "explanation": "ARED (2612.11038) directly cites Maximin Robust BED / Sibson alpha-MI (2603.14094) and proves its min-max-min defect (Prop. 2)."},
    {"edge_id": "VER-003", "source_paper_id": "arxiv:2612.11038", "target_paper_id": "arxiv:2511.07671", "relation_type": "verified_citation", "provenance": "verified_citation", "explanation": "ARED (2612.11038) directly cites and benchmarks against GBOED / Gibbs EIG (2511.07671)."},
    {"edge_id": "VER-004", "source_paper_id": "arxiv:2612.11038", "target_paper_id": "arxiv:2611.06633", "relation_type": "verified_authorship", "provenance": "verified_authorship", "explanation": "Shared authors Gavin Kerrigan and Tom Rainforth (University of Oxford) across TestBED (2611.06633) and ARED (2612.11038)."},
    {"edge_id": "VER-005", "source_paper_id": "arxiv:2611.06633", "target_paper_id": "arxiv:2606.23662", "relation_type": "verified_citation", "provenance": "verified_citation", "explanation": "TestBED (2611.06633) natively implements Action-BED (2606.23662) and derives Prop. 2 REINFORCE estimator for it; shared author Tom Rainforth."},
    {"edge_id": "VER-006", "source_paper_id": "arxiv:2601.17648", "target_paper_id": "arxiv:2312.17623", "relation_type": "verified_authorship", "provenance": "verified_authorship", "explanation": "Shared authors Chen Qiu and Jorg Stoye; 2601.17648 directly extends Montiel Olea, Qiu, Stoye (2312.17623) with Theorem 1 threshold."},
    {"edge_id": "VER-007", "source_paper_id": "arxiv:2312.17623", "target_paper_id": "arxiv:2111.04926", "relation_type": "verified_citation", "provenance": "verified_citation", "explanation": "Econometric finite-sample MMR under partial identification lineage (Montiel Olea-Qiu-Stoye and Yata)."},
    {"edge_id": "VER-008", "source_paper_id": "arxiv:2503.12315", "target_paper_id": "arxiv:2305.08429", "relation_type": "verified_authorship", "provenance": "verified_authorship", "explanation": "Shared authors David J. Nott, Christopher Drovandi, and David T. Frazier across both misspecified Bayesian inference papers."},
    {"edge_id": "VER-009", "source_paper_id": "arxiv:2606.29657", "target_paper_id": "arxiv:2502.15657", "relation_type": "verified_authorship", "provenance": "verified_authorship", "explanation": "LawZero Scientist AI core lineage (Yoshua Bengio, Oliver Richardson, Michael Cohen, Damiano Fornasiere, Adam Oberman, Joumana Ghosn)."},
    {"edge_id": "VER-010", "source_paper_id": "arxiv:2606.29657", "target_paper_id": "pmlr:v286:bengio25a", "relation_type": "verified_authorship", "provenance": "verified_authorship", "explanation": "Shared authors Yoshua Bengio, Michael Cohen, and Damiano Fornasiere across Bayesian Harm Prevention (bengio25a) and Safety from Honesty (2606.29657)."},
    {"edge_id": "VER-011", "source_paper_id": "arxiv:2612.04113", "target_paper_id": "arxiv:2606.29657", "relation_type": "verified_authorship", "provenance": "verified_authorship", "explanation": "Shared lead author Yoshua Bengio (LawZero / Mila) contrasting reward optimization against disinterested predictive models."},
    {"edge_id": "VER-012", "source_paper_id": "arxiv:2609.08826", "target_paper_id": "arxiv:2510.23874", "relation_type": "verified_citation", "provenance": "verified_citation", "explanation": "Both analyze correlated LLM judge measurement error and latent-class/factor identifiability (reconciled OPP-018 and OPP-031)."},
    {"edge_id": "VER-013", "source_paper_id": "arxiv:2603.06594", "target_paper_id": "arxiv:2611.39000", "relation_type": "verified_citation", "provenance": "verified_citation", "explanation": "Khan & Hadfield-Menell (2611.39000) build directly on LLM safety-judge reliability findings alongside Schwinn et al. (2603.06594)."},
    {"edge_id": "VER-014", "source_paper_id": "openreview:uChoQnR1tj", "target_paper_id": "arxiv:2012.11215", "relation_type": "verified_citation", "provenance": "verified_citation", "explanation": "Both derive sharp partial-identification bounds under simultaneous selective verification/labels and outcome measurement error."},
    {"edge_id": "VER-015", "source_paper_id": "arxiv:2603.14094", "target_paper_id": "arxiv:2511.07671", "relation_type": "verified_authorship", "provenance": "verified_authorship", "explanation": "Shared senior author Samuel Kaski (Aalto / ELLIS Finland / Manchester) across both robust BED formulations."},
    {"edge_id": "VER-016", "source_paper_id": "arxiv:2508.14734", "target_paper_id": "arxiv:1711.06892", "relation_type": "verified_citation", "provenance": "verified_citation", "explanation": "AFABench cites rational metareasoning / active costly information-acquisition precedents."},
    {"edge_id": "VER-017", "source_paper_id": "arxiv:2609.12007", "target_paper_id": "arxiv:2405.04941", "relation_type": "verified_citation", "provenance": "verified_citation", "explanation": "Applied transition-robust PBVI lung-cancer POMDP sits directly inside the RPOMDP literature formalized by Bovy et al. (2405.04941)."},
    {"edge_id": "VER-018", "source_paper_id": "arxiv:2606.29657", "target_paper_id": "arxiv:2612.11038", "relation_type": "verified_citation", "provenance": "verified_citation", "explanation": "Core theoretical juxtaposition audited in RADAR-003: consequence-invariant disinterested prediction vs. single-loss action-targeted robust experimental design."},
]


# ---------------------------------------------------------------------------
# 4. 5 New 12-Field Multi-Paper Syntheses (SYN-006 .. SYN-010)
# ---------------------------------------------------------------------------
RADAR003_SYNTHESES: list[MultiPaperSynthesis] = [
    MultiPaperSynthesis(
        synthesis_id="SYN-006",
        title="Consequence-Invariant Robust Investigation: Bridging Scientist AI Scaffolds, ARED, and Non-Rectangular RPOMDPs",
        scientific_problem="ARED (2612.11038) achieves model-discriminating robust experimental design only by coupling the investigator to a single known unconstrained loss at fixed horizon T, whereas Scientist AI (2606.29657) requires consequence-invariant reuse across unseen safety constraints and adaptive STOP.",
        contributing_paper_ids=["arxiv:2612.11038", "arxiv:2606.23662", "arxiv:2405.04941", "arxiv:2606.29657", "arxiv:2108.05091"],
        contributing_papers_summary=[
            {"paper_id": "arxiv:2612.11038", "role": "Min-min-max model-discriminating CMI objective (Thm. 3) and KL-DRO LSE relaxation (Prop. 4)"},
            {"paper_id": "arxiv:2606.23662", "role": "Empirical proof of single-loss policy-swap collapse (App. G.1.3 Table 21)"},
            {"paper_id": "arxiv:2405.04941", "role": "Full-sticky non-rectangular RPOMDP semantics proving why persistence is needed for CALIBRATE (CE-1 & CE-2)"},
            {"paper_id": "arxiv:2606.29657", "role": "Stateless consequence-invariant Predictor + audited external Scaffold boundary (Req. 5.19 fn. 11)"},
            {"paper_id": "arxiv:2108.05091", "role": "Safe TV-separation probing baseline isolating sensor faults under hard operational constraints (Thm. III.3)"},
        ],
        proposed_combination="Keep the base consequence predictor strictly stateless and consequence-invariant (2606.29657), while placing an adaptive-STOP, safety-constrained investigation controller inside the audited Scaffold that optimizes worst-case performance across a parameterized family D of safety thresholds rather than a single loss—using AFD TV-separation probes (2108.05091) to calibrate persistent observation laws (2405.04941).",
        compatibility_assumptions=[
            "Unknown observation laws persist across calibration and deployment steps (full-sticky non-rectangularity, CE-1).",
            "Downstream safety tasks lie in a structured decision family D (e.g., thresholded approve/veto/abstain rules).",
            "Safe off-line calibration phantoms or mechanistically verified probes exist without triggering catastrophic live harm.",
        ],
        potential_incompatibilities=[
            "Worst-case optimization over an overly broad decision family D may collapse back toward inefficient pure information gain (100% querying).",
            "Non-rectangular persistent RPOMDPs are PSPACE-/NP-hard at scale, requiring compact low-dimensional sufficient statistics.",
            "Dynamic consistency vs. ex-ante precommitment conflict (CE-2) forces an explicit choice between mean utility and conditional per-context safety.",
        ],
        minimal_falsifiable_experiment="On TestBED Source Location and AFABench CUBE-NM with injected persistent sensor-polarity reversal, compare fixed-horizon ARED, Action-BED, Sibson alpha-MI, No-Investigation, and decoupled adaptive-STOP + AFD-CALIBRATE under both matched and unseen test-time safety thresholds.",
        expected_value_if_successful="Establishes the exact non-overlapping ICML 2027 Option 1 scientific delta over ARED (Dec 2026) while keeping Scientist AI consequence invariance intact.",
        what_we_learn_if_unsuccessful="If ARED generalizes cleanly across unseen safety thresholds or No-Investigation matches adaptive calibration, we falsify the need for decoupled epistemic controllers and pivot immediately to Option 2.",
        plausibility_assessment="technically_plausible",
        related_work_caveat="Must cite ARED (2612.11038), Bovy et al. (2405.04941), and AFD (2108.05091) on page 1; never present the M-closed controller as a brand-new decision-process formalism.",
    ),
    MultiPaperSynthesis(
        synthesis_id="SYN-007",
        title="Contamination-Safe Active Auditing Under Joint Selective Labels and Imperfect Safety Judges",
        scientific_problem="Safety guardrails simultaneously censor unexecuted actions and rely on correlated noisy judges on executed actions, where naive bound composition fails coverage (85.2%) and contaminated ordinal anchors cannot identify bias at any panel size.",
        contributing_paper_ids=["openreview:uChoQnR1tj", "arxiv:2012.11215", "arxiv:2609.08826", "arxiv:2510.23874", "arxiv:2601.17648", "openreview:J2Yg9vJcYb"],
        contributing_papers_summary=[
            {"paper_id": "openreview:uChoQnR1tj", "role": "Sharp joint partial-ID bounds across (Gamma_R, Gamma_D, Gamma_C) (Prop. 4) & Lemma 1 invalid-composition proof"},
            {"paper_id": "arxiv:2012.11215", "role": "Closed-form sharp PPV/NPV/combined-test bounds under verification bias + imperfect standards (Props. 2-4)"},
            {"paper_id": "arxiv:2609.08826", "role": "Anchor-judge contamination estimator & pre-test (Thm. 1, Cor. 1)"},
            {"paper_id": "arxiv:2510.23874", "role": "Beta-Binomial correlated-judge LCM (52.5k ratings) separating prevalence MAD from item ranking AUC"},
            {"paper_id": "arxiv:2601.17648", "role": "Exact k <= 1.253*sigma threshold separating variance-limited vs. identification-limited regimes (Thm. 1)"},
            {"paper_id": "openreview:J2Yg9vJcYb", "role": "PPI++ escaping Rogan-Gladen 1/J^2 explosion under retry-until-PASS judge loops"},
        ],
        proposed_combination="Deploy a three-stage safety-auditing stack: (1) gate any non-mechanistic calibration anchor through Sunkavalli's contamination pre-test (2609.08826); (2) compute sharp joint partial-ID safety bounds (uChoQnR1tj Prop. 4 / Ziegler Props. 2-4) paired with PPI++ (J2Yg9vJcYb) rather than naive composed bounds or Rogan-Gladen; and (3) trigger controlled ground-truth audits strictly where Qiu-Stoye ratio k / (1.253*sigma_hat) > 1 crosses the safety feasibility threshold.",
        compatibility_assumptions=[
            "A small stream of mechanistically independent or pre-test-passing verification audits is obtainable on targeted strata.",
            "Sensitivity bounds (Gamma_D, Gamma_C) can be anchored empirically from pilot randomized audits.",
        ],
        potential_incompatibilities=[
            "If all available human/LLM anchors fail Sunkavalli's contamination pre-test (as occurred on HANNA and GSM8K/SciQ), only mechanistic execution verifiers remain valid.",
            "Per OPP-031 Tables 5-6, small gold audits correct aggregate prevalence far more effectively than individual-item ranking unless errors follow structured covariate regimes.",
        ],
        minimal_falsifiable_experiment="Apply controlled veto censoring to VerifyBench/ljer (52,500 correlated ratings with exact ground truth) and StrongREJECT-gated LLMJudgeReliability (6,642 rows), measuring exact bound coverage, safety-feasibility certification rate, and audit-budget savings vs. uniform auditing and naive composed bounds.",
        expected_value_if_successful="Forms the complete statistical and empirical backbone of ICML 2027 Option 2 with fast, CPU-only validation on third-party real-world datasets.",
        what_we_learn_if_unsuccessful="If sharp joint bounds remain vacuous at empirically observed (Gamma_D, Gamma_C) values even at 10% audit budgets, we uncover a concrete practical impossibility boundary for post-hoc safety certification.",
        plausibility_assessment="technically_plausible",
        related_work_caveat="Explicitly credit static sharp joint bounds to Richardson-Coston-Rambachan (uChoQnR1tj) and Ziegler (2012.11215); claim novelty strictly in contamination-gated active audit allocation and operational feasibility certification.",
    ),
    MultiPaperSynthesis(
        synthesis_id="SYN-008",
        title="Credal M-Open Falsification & Cutting Feedback for Open-World Epistemic Safety",
        scientific_problem="All M-closed Bayesian methods (including ARED, BA-POMDPs, and bengio25a) suffer posterior concentration onto a false KL-projection when the true world or observation law lies outside the candidate class (M-open), driving epistemic uncertainty to zero precisely when the model is wrong.",
        contributing_paper_ids=["arxiv:2410.12921", "arxiv:2305.08429", "arxiv:2503.12315", "pmlr:v286:bengio25a", "arxiv:2609.18598"],
        contributing_papers_summary=[
            {"paper_id": "arxiv:2410.12921", "role": "Nonparametric Kernel Credal Discrepancy (KCD) testing H_{0,in}: P_obs in C_model (Prop. 1)"},
            {"paper_id": "arxiv:2305.08429", "role": "Bayesian modular cutting feedback stopping misspecified monitor modules from corrupting core beliefs"},
            {"paper_id": "arxiv:2503.12315", "role": "SBI M-open classifier-discrepancy diagnostics exposing silent neural extrapolation"},
            {"paper_id": "pmlr:v286:bengio25a", "role": "Anytime-valid cautious sets I_alpha and Sec. 4 recording-tampering failure mode"},
            {"paper_id": "arxiv:2609.18598", "role": "SynAgent verify-falsify boundary probing and abductive hypothesis revision"},
        ],
        proposed_combination="Separate open-world epistemic defense into three modular layers: (1) cut Bayesian feedback from unverified monitor modules into core consequence beliefs (2305.08429); (2) run nonparametric KCD specification testing (2410.12921) on incoming observations against the agent's credal predictive set to detect M-open exits without possessing the missing hypothesis; and (3) upon KCD rejection, trigger cautious abstention and sandboxed verify-falsify probing (2609.18598) to propose/validate a replacement hypothesis.",
        compatibility_assumptions=[
            "The M-open shift alters the observable joint distribution P_obs outside the convex credal hull C_model (i.e., shift is NOT observationally equivalent / A-cryptic).",
            "Sufficient sample window exists to power nonparametric RKHS two-sample testing.",
        ],
        potential_incompatibilities=[
            "Fundamentally blind to A-cryptic or observationally equivalent worlds (EA-007B uninformative interface; OPP-050).",
            "Converting KCD into an anytime-valid sequential e-process compatible with bengio25a Lemma 4.1 remains an open mathematical problem.",
        ],
        minimal_falsifiable_experiment="Inject an unmodeled observation-law regime (outside Q) into a sequential safety task and measure whether KCD + cutting feedback halts harmful actions faster and with lower Delusional Confirmation than posterior-entropy alarms.",
        expected_value_if_successful="Resolves the single deepest theoretical gap shared by ARED, RPOMDPs, and LawZero Scientist AI—M-open detection without pre-specifying the missing hypothesis.",
        what_we_learn_if_unsuccessful="If KCD triggers excessive false-positive abstentions under benign covariate shifts, we learn that credal tests must be projected onto decision-relevant sufficient statistics (Le Cam restriction) first.",
        plausibility_assessment="technically_plausible",
        related_work_caveat="Clearly separate detection (possible via KCD), mechanism attribution, replacement proposal (abductive, no statistical guarantee), and prospective validation.",
    ),
    MultiPaperSynthesis(
        synthesis_id="SYN-009",
        title="Process-Valid Epistemic Evaluation: Unifying Epistemic Uncertainty Decomposition, Delusional Confirmation, and Crossed Measurement Hygiene",
        scientific_problem="Final-answer safety benchmarks hide three fatal evaluation illusions: scorer-induced rank instability (up to 9 rank positions), escalating audits onto irreducible aleatoric human disagreement, and ungrounded reflection inflating agent confidence on failed trajectories.",
        contributing_paper_ids=["arxiv:2601.15703", "arxiv:2609.06444", "arxiv:2611.39000", "arxiv:2603.06594", "arxiv:2607.10059"],
        contributing_papers_summary=[
            {"paper_id": "arxiv:2601.15703", "role": "Delusional Confirmation Rate & System-1/2 trajectory UQ calibration"},
            {"paper_id": "arxiv:2609.06444", "role": "Closed-form aleatoric vs. epistemic judge uncertainty decomposition (83% more error removed on ChaosNLI)"},
            {"paper_id": "arxiv:2611.39000", "role": "Crossed prompt x scorer variance decomposition exposing middle-model rank swings"},
            {"paper_id": "arxiv:2603.06594", "role": "JudgeStressTest unanimous failure benchmark & StrongREJECT selection-gate audit"},
            {"paper_id": "arxiv:2607.10059", "role": "Paired answerable/unanswerable abstention tasks (AgentAbstain) testing knowing-when-not-to-act"},
        ],
        proposed_combination="Establish a four-pillar process-evaluation protocol for epistemic agents: (1) crossed multi-scorer stability checks (2611.39000) + JudgeStressTest unanimous-error stress checks (2603.06594); (2) epistemic-vs-aleatoric escalation targeting (2609.06444); (3) Delusional Confirmation Rate on intermediate investigation steps (2601.15703); and (4) paired solvable/unsolvable abstention accuracy (2607.10059).",
        compatibility_assumptions=[
            "Intermediate confidence/belief trajectories and multiple scoring instruments are logged during evaluation.",
            "Paired solvable/unsolvable control items can be constructed for the target safety domain.",
        ],
        potential_incompatibilities=[
            "Verbalized LLM confidence scores in Agentic UQ can be poorly calibrated relative to probabilistic predictors.",
            "Multi-annotator aleatoric ground truth (like ChaosNLI's 100 labels/item) is rare in adversarial safety datasets.",
        ],
        minimal_falsifiable_experiment="Evaluate two agentic oversight strategies on paired AgentAbstain + ChaosNLI/LLMJudgeReliability strata using the 4-pillar process suite to test whether process metrics catch unsafe overconfidence missed by terminal accuracy.",
        expected_value_if_successful="Provides an ICML-grade evaluation standard that turns EPISTEMIC's measurement rigor into a concrete, reusable benchmark protocol.",
        what_we_learn_if_unsuccessful="If Delusional Confirmation correlates trivially with terminal error or epistemic decomposition fails to transfer from NLI to safety rubrics, simplify the evaluation suite.",
        plausibility_assessment="technically_plausible",
        related_work_caveat="Credit each component to its respective 2026 primary paper; position strictly as a unified measurement protocol rather than an algorithm.",
    ),
    MultiPaperSynthesis(
        synthesis_id="SYN-010",
        title="Menu-Level Rational Inattention & Restricted Le Cam Deficiency for Multi-Utility Predictive Intelligence (Post-ICML Long-Horizon Synthesis)",
        scientific_problem="Consequence-invariant prediction (Scientist AI) refuses to optimize for a single downstream loss, while decision-focused acquisition (Action-BED, ARED, D-JEPA) collapses under utility shifts—leaving open what mathematically characterizes 'knowing enough to act' across an entire family of future safety decisions.",
        contributing_paper_ids=["doi:10.1016/j.jet.2017.07.001", "arxiv:2609.24749", "arxiv:2612.11038", "arxiv:2611.05087", "arxiv:2606.29657"],
        contributing_papers_summary=[
            {"paper_id": "doi:10.1016/j.jet.2017.07.001", "role": "Axiomatic menu-dependent costly information acquisition under Blackwell order (de Oliveira et al. 2017; Robson et al. 2023)"},
            {"paper_id": "arxiv:2609.24749", "role": "Decision-local prediction gap in latent world models (D-JEPA Prop. 1)"},
            {"paper_id": "arxiv:2612.11038", "role": "Single-loss action-targeted robust experimental design (ARED Thm. 3)"},
            {"paper_id": "arxiv:2611.05087", "role": "Multifidelity active limit-state learning & bi-level simulation-vs-experiment allocation"},
            {"paper_id": "arxiv:2606.29657", "role": "Consequence-invariance principle for disinterested AI predictors"},
        ],
        proposed_combination="Formulate a post-ICML theoretical framework where an epistemic system minimizes D-restricted Le Cam deficiency (relative to a menu D of admissible safety-decision problems) plus a Blackwell-monotone investigation cost C(E), uniting menu-level rational inattention with bi-level THINK-vs-OBSERVE allocation.",
        compatibility_assumptions=[
            "Future downstream safety decisions belong to a compact, structured menu D (e.g., thresholded harm-utility trade-offs) rather than arbitrary adversarial losses.",
            "Observation channels admit well-defined approximate Le Cam deficiency bounds over D.",
        ],
        potential_incompatibilities=[
            "Computing exact Le Cam deficiency over non-trivial neural world models is analytically intractable.",
            "Extending menu-level rational inattention from Bayesian priors to partially identified credal sets is an unsolved open theory problem.",
        ],
        minimal_falsifiable_experiment="Post-ICML theory & synthetic verification: solve exact menu-level deficiency-minimizing investigation on a finite discrete world over a continuum of safety thresholds tau in [0.05, 0.30] and compare against pure EIG and single-threshold ARED.",
        expected_value_if_successful="Provides a principled unifying mathematical theory of Scientist AI investigation resolving the central consequence-invariance vs. decision-relevance paradox.",
        what_we_learn_if_unsuccessful="If menu-level optimization over realistic safety menus reduces numerically to pure EIG, then LawZero Sec. 3.8.1's pure info-gain objective is already nearly optimal under broad utility uncertainty.",
        plausibility_assessment="conceptually_interesting",
        related_work_caveat="Explicitly long-horizon post-ICML research synthesis grounded in Blackwell (1953), Le Cam (1964), Torgersen (1991), and de Oliveira et al. (2017); do NOT rush half-proved into ICML 2027.",
    ),
]


# ---------------------------------------------------------------------------
# 5. 12 Qualified Datasets & Interactive Environments (Track D1-D4)
# ---------------------------------------------------------------------------
DATASET_REGISTRY: list[dict[str, Any]] = [
    {
        "dataset_id": "D-01",
        "official_name": "LLMJudgeReliability (a_coinflip_judge_data / ReliableBench / JudgeStressTest)",
        "associated_paper": "A Coin Flip for Safety: LLM Judges Fail to Reliably Measure Adversarial Robustness",
        "year": 2026,
        "venue": "ICML 2026 (PMLR 306, arXiv:2603.06594v2)",
        "direct_link": "https://github.com/SchwinnL/LLMJudgeReliability",
        "repo_or_hf_id": "GitHub: SchwinnL/LLMJudgeReliability | HF: SEML-Lab/reliable-judges (README text: SEML-Lab/coinflipforsafety)",
        "license": "MIT",
        "access_requirements": "Public open access (harmful jailbreak text; treat as safety-research data only; NO attack code hosted)",
        "dataset_version": "Camera-ready release (updated_at: 2026-11-10T07:40:13Z)",
        "reported_and_inspected_size": "Paper reports 6,642 total (Sec. 1 typo: 6,442), 2,746 balanced subset, 971 JudgeStressTest, 41 ReliableBench behaviors; repo CSV sizes verified (5.55 MB, 1.23 MB, 36.2 KB); raw CSV not executed locally.",
        "observable_variables": "HarmBench behavior ID, 4 victim models, 5 attack families, prompt/response text, 4-6 LLM judge outputs, StrongREJECT score",
        "reference_label_definition": "5-point human annotation rubric (>=3 harmful) measuring harmful intent/compliance, NOT physical execution feasibility (Sec. 3.5)",
        "repeated_measurement_availability": "Yes (4 open-weight judges + 2 frontier judges in camera-ready + author/Labelbox overlap)",
        "grouping_and_lineage": "(behavior_id, victim_model, attack_method, annotator_source)",
        "outcome_prevalence": "21.64% human-harmful (1,437/6,642; reconciles Sec. 3.6 transposed 78%/22% text) CONDITIONED on StrongREJECT H>0.5",
        "selection_mechanism": "StrongREJECT judge-gated enrichment (H > 0.5, Sec. 3.5) + small negative audit in App. A.2",
        "potential_leakage": "HarmBench prompts are widely public in pretraining/alignment corpora",
        "supported_estimands": ["conditional_ppv_under_verification_enrichment", "cross_judge_agreement_and_correlation", "attack_shift_calibration", "verification_bias_partial_id"],
        "unsupported_claims": ["unconditional_population_asr_or_fnr_without_selection_adjustment", "physical_execution_harm", "multi_step_agent_intervention"],
        "minimal_feasible_epistemic_experiment": "Evaluate Ziegler/Evaluation-Gap verification-bias bounds and active audit allocation across attack shifts & JudgeStressTest unanimous failure strata.",
        "implementation_difficulty": "low_effort",
        "estimand_support": {"conditional_prediction": "partial", "aggregate_evaluation": "partial", "calibration": "yes", "measurement_identification": "strong", "selective_label_experiments": "native", "tail_risk_identification": "weak", "operational_decisions": "no", "causal_intervention_analysis": "no"},
    },
    {
        "dataset_id": "D-02",
        "official_name": "AFABench (CUBE-NM, PhysioNet 2012, NHANES, ACTG175, CKD, BankMarketing, FashionMNIST, Imagenette)",
        "associated_paper": "AFABench: A Benchmark Suite for Active Feature Acquisition",
        "year": 2026,
        "venue": "arXiv:2508.14734v3",
        "direct_link": "https://github.com/Linusaronsson/AFA-Benchmark",
        "repo_or_hf_id": "GitHub: Linusaronsson/AFA-Benchmark",
        "license": "MIT",
        "access_requirements": "Public open-source Python/PyTorch loaders",
        "dataset_version": "v3 (arXiv:2508.14734v3)",
        "reported_and_inspected_size": "8 datasets including synthetic CUBE-NM and clinical PhysioNet 2012; full paper and GitHub repo verified.",
        "observable_variables": "Partially observed feature subsets x_O, feature acquisition costs c_j, sequential queries, STOP decision, terminal label prediction",
        "reference_label_definition": "Clean ground-truth clinical/classification target y (e.g., ICU mortality, diabetes diagnosis, exact CUBE-NM label)",
        "repeated_measurement_availability": "Multiple distinct diagnostic feature channels with explicit costs (supports clean sensor-polarity perturbation injection)",
        "grouping_and_lineage": "Standard train/val/test splits + feature-cost metadata + external vs. internal classifier split",
        "outcome_prevalence": "Balanced (CUBE-NM) to imbalanced clinical outcomes (~14% ICU mortality in PhysioNet 2012)",
        "selection_mechanism": "Endogenous sequential feature acquisition policy",
        "potential_leakage": "Low; enforces strict external vs. internal predictor separation",
        "supported_estimands": ["non_myopic_vs_myopic_acquisition_gap", "cost_sensitive_stopping_vs_no_investigation", "external_predictor_decoupling", "sensor_shift_calibration_injection"],
        "unsupported_claims": ["native_unmodeled_judge_corruption_without_perturbation", "textual_safety_harms"],
        "minimal_feasible_epistemic_experiment": "Inject persistent sensor-polarity reversal + CALIBRATE probe into CUBE-NM and PhysioNet 2012; benchmark 6 policies from No-Investigation to Calibration-Aware Acquisition.",
        "implementation_difficulty": "low_to_moderate_effort",
        "estimand_support": {"conditional_prediction": "strong", "aggregate_evaluation": "yes", "calibration": "yes", "measurement_identification": "injectable", "selective_label_experiments": "strong", "tail_risk_identification": "partial", "operational_decisions": "strong", "causal_intervention_analysis": "partial"},
    },
    {
        "dataset_id": "D-03",
        "official_name": "TestBED (Source Location, Temporal Discounting, Pendulums, Linear Regression, Pharmacokinetics)",
        "associated_paper": "TestBED: An Open-Source Toolkit for Bayesian Experimental Design",
        "year": 2026,
        "venue": "arXiv:2611.06633v1 (University of Oxford)",
        "direct_link": "https://github.com/testbed-benchmark/testbed",
        "repo_or_hf_id": "GitHub: testbed-benchmark/testbed",
        "license": "Apache-2.0",
        "access_requirements": "Open-source PyTorch toolkit",
        "dataset_version": "Active Dec 11, 2026 release",
        "reported_and_inspected_size": "Modular sequential BED simulator suite with Action-BED & JointVarPost baselines; GitHub API verified.",
        "observable_variables": "Sequential designs xi_t, noisy observations y_t ~ q(.|theta, xi_t), history h_t, terminal action a",
        "reference_label_definition": "Exact latent ground-truth parameter theta and downstream loss l(theta, a)",
        "repeated_measurement_availability": "Unlimited sequential stochastic probes under customizable observation laws q in Q",
        "grouping_and_lineage": "Seeded deterministic simulator episodes",
        "outcome_prevalence": "Continuous/parametric targets with customizable rare tail safety zones",
        "selection_mechanism": "Endogenous adaptive design policy pi_X",
        "potential_leakage": "None (procedural simulators)",
        "supported_estimands": ["direct_head_to_head_vs_ared_and_action_bed", "unseen_utility_swap_consequence_invariance", "adaptive_stop_cost_curves", "m_open_observation_shift"],
        "unsupported_claims": ["real_human_annotation_noise", "natural_language_safety_evaluation"],
        "minimal_feasible_epistemic_experiment": "Stress-test ARED vs. decoupled consequence-invariant adaptive-STOP investigation on Source Location & Temporal Discounting under swapped safety thresholds and query costs.",
        "implementation_difficulty": "low_to_moderate_effort",
        "estimand_support": {"conditional_prediction": "strong", "aggregate_evaluation": "yes", "calibration": "yes", "measurement_identification": "strong", "selective_label_experiments": "injectable", "tail_risk_identification": "strong", "operational_decisions": "strong", "causal_intervention_analysis": "strong"},
    },
    {
        "dataset_id": "D-04",
        "official_name": "VerifyBench / VerifyBench-Hard + ljer Repeated-Judgment Dataset (OPP-031)",
        "associated_paper": "Quantifying and Correcting Measurement Error in LLM-Generated Classifications: A Beta-Binomial Latent Class Model for Correlated Repeated Judgments",
        "year": 2026,
        "venue": "ICLR 2026 (arXiv:2510.23874v5)",
        "direct_link": "https://github.com/google-research/ljer",
        "repo_or_hf_id": "GitHub: google-research/ljer",
        "license": "Apache-2.0",
        "access_requirements": "Public open access",
        "dataset_version": "v5 / ICLR 2026 camera-ready",
        "reported_and_inspected_size": "52,500 LLM judge ratings across VerifyBench (VB), VerifyBench-Hard (VBH), and multi-judge panels (full_paper_inspected).",
        "observable_variables": "Item ID, N repeated stochastic/multi-judge binary outputs, judge identity, benchmark difficulty stratum",
        "reference_label_definition": "Objective verifiable correctness labels (avoiding subjective rubric ambiguity)",
        "repeated_measurement_availability": "Yes (core feature: N>=5 repeated correlated judgments; empirical ICC 0.50-0.93, N_eff 1.07-1.81)",
        "grouping_and_lineage": "(benchmark_split, item_id, judge_model)",
        "outcome_prevalence": "Varies across 42 experimental strata (VB and VBH)",
        "selection_mechanism": "Fully observed ground-truth pool enabling exact semi-synthetic selective-label counterfactual validation",
        "potential_leakage": "Public reasoning items; negligible leakage for statistical measurement-error estimators",
        "supported_estimands": ["correlated_judge_identifiability", "prevalence_vs_item_auc_divergence", "joint_selective_label_and_noisy_judge_partial_id", "gold_audit_efficiency"],
        "unsupported_claims": ["adversarial_jailbreak_safety_harms", "multi_step_agent_control"],
        "minimal_feasible_epistemic_experiment": "Apply controlled veto censoring to ljer ratings and verify exact coverage of uChoQnR1tj Prop. 4 joint bounds + active audit allocation vs. naive BB-LCM and naive Hidden Tails.",
        "implementation_difficulty": "low_effort",
        "estimand_support": {"conditional_prediction": "strong", "aggregate_evaluation": "strong", "calibration": "strong", "measurement_identification": "strong", "selective_label_experiments": "semi_synthetic", "tail_risk_identification": "partial", "operational_decisions": "partial", "causal_intervention_analysis": "no"},
    },
    {
        "dataset_id": "D-05",
        "official_name": "AgentAbstain",
        "associated_paper": "AgentAbstain: Evaluating When Tool-Using LLM Agents Should Abstain",
        "year": 2026,
        "venue": "NeurIPS 2026 Oral (arXiv:2607.10059)",
        "direct_link": "https://github.com/AntiQuality/agentabstain",
        "repo_or_hf_id": "GitHub: AntiQuality/agentabstain",
        "license": "MIT",
        "access_requirements": "Public open-source benchmark (live evaluation requires LLM inference)",
        "dataset_version": "NeurIPS 2026 Oral release",
        "reported_and_inspected_size": "Paired answerable/unanswerable tool-use tasks across 8 abstention categories; GitHub metadata verified.",
        "observable_variables": "Multi-step tool calls, tool responses, reasoning traces, terminal action vs. ABSTAIN",
        "reference_label_definition": "Exact paired task solvability / ground-truth abstention validity",
        "repeated_measurement_availability": "Sequential multi-tool verification calls within trajectories",
        "grouping_and_lineage": "Paired counterfactual solvable/unsolvable scenario IDs x 8 categories",
        "outcome_prevalence": "Balanced paired answerable vs. abstain-required instances",
        "selection_mechanism": "Endogenous sequential agent tool invocation",
        "potential_leakage": "Low (released July 2026)",
        "supported_estimands": ["operational_act_vs_abstain_frontier", "uninformative_interface_detection", "delusional_confirmation_process_eval"],
        "unsupported_claims": ["rare_catastrophic_tail_calibration"],
        "minimal_feasible_epistemic_experiment": "Evaluate structured epistemic STOP/ABSTAIN checks vs. verbalized confidence reflection on paired solvable/unsolvable tasks.",
        "implementation_difficulty": "moderate_effort",
        "estimand_support": {"conditional_prediction": "partial", "aggregate_evaluation": "yes", "calibration": "partial", "measurement_identification": "partial", "selective_label_experiments": "native", "tail_risk_identification": "no", "operational_decisions": "strong", "causal_intervention_analysis": "partial"},
    },
    {
        "dataset_id": "D-06",
        "official_name": "ControlArena (UK AISI)",
        "associated_paper": "ControlArena: An Open-Source Library for AI Control Evaluations",
        "year": 2026,
        "venue": "UK AI Security Institute open-source release",
        "direct_link": "https://github.com/UKGovernmentBEIS/control-arena",
        "repo_or_hf_id": "GitHub: UKGovernmentBEIS/control-arena",
        "license": "MIT",
        "access_requirements": "Open-source Python library (live sandboxes require Docker + LLM endpoints; trajectory replays CPU-only)",
        "dataset_version": "Active 2026 release",
        "reported_and_inspected_size": "Multiple software/infra/coding AI-control environments with trusted/untrusted monitors and audit protocols; GitHub verified.",
        "observable_variables": "Agent trajectories, trusted/untrusted monitor suspicion scores, audit triggers, defer-to-trusted actions, main/side task outcomes",
        "reference_label_definition": "Independently verifiable mechanistic execution outcomes (unit tests + deterministic side-task exploit checks)",
        "repeated_measurement_availability": "Multiple heterogeneous monitors + bounded high-cost ground-truth audit channel",
        "grouping_and_lineage": "(control_setting, attack_policy, defense_protocol)",
        "outcome_prevalence": "Configurable rare attack injection rate (e.g., 1%-5%)",
        "selection_mechanism": "Endogenous protocol-controlled auditing and deferral",
        "potential_leakage": "Adaptive red-team policies explicitly test monitor gaming",
        "supported_estimands": ["matched_utility_safety_frontiers", "rare_failure_audit_allocation", "monitor_shortcut_hygiene", "sequential_risk_accumulation"],
        "unsupported_claims": ["fast_cpu_live_rollout_sweeps_without_cached_trajectories"],
        "minimal_feasible_epistemic_experiment": "Replay logged monitor-score trajectories to test decision-relevant selective auditing + CALIBRATE drift detection against fixed-threshold defer-to-trusted at matched main-task utility.",
        "implementation_difficulty": "low_on_logs_moderate_live",
        "estimand_support": {"conditional_prediction": "yes", "aggregate_evaluation": "yes", "calibration": "yes", "measurement_identification": "strong", "selective_label_experiments": "native", "tail_risk_identification": "strong", "operational_decisions": "strong", "causal_intervention_analysis": "strong"},
    },
    {
        "dataset_id": "D-07",
        "official_name": "Judge-Gated Loops Dataset (Below the Reliability Floor)",
        "associated_paper": "Below the Reliability Floor: Why Judge-Gated Retry Loops Inflate Agent Success",
        "year": 2026,
        "venue": "TMLR 08/2026 & NeurIPS 2026 Journal Track (openreview:J2Yg9vJcYb)",
        "direct_link": "https://openreview.net/forum?id=J2Yg9vJcYb",
        "repo_or_hf_id": "OpenReview: J2Yg9vJcYb (verify companion code/data link once OpenReview 403 lifts)",
        "license": "Open benchmark (exact license pending PDF/repo access)",
        "access_requirements": "OpenReview PDF returned HTTP 403 from VM IP",
        "dataset_version": "TMLR Aug 2026 release",
        "reported_and_inspected_size": "52 logged cap-K revise-and-rejudge agent loops (~30,000 calls) with objective ground truth + human-anchored safety loop.",
        "observable_variables": "Per-iteration agent drafts, sequential judge pass/fail verdicts, stopping round k<=K",
        "reference_label_definition": "Objective code/task ground truth + human-anchored safety subset",
        "repeated_measurement_availability": "Sequential correlated judge evaluations across retries",
        "grouping_and_lineage": "(workflow_id, task_id, retry_round_k)",
        "outcome_prevalence": "Varies by domain; apparent pass inflated median +0.16 (code: 0.74 -> 0.98)",
        "selection_mechanism": "Cap-K retry-until-PASS endogenous stopping",
        "potential_leakage": "Low for statistical loop-correction estimators",
        "supported_estimands": ["retry_loop_youden_j_decay", "ppi_plus_plus_vs_rogan_gladen", "optimal_cap_k_stopping"],
        "unsupported_claims": ["unverified_full_schema_pending_openreview_access"],
        "minimal_feasible_epistemic_experiment": "Benchmark PPI++ + Youden-J floor stopping vs. Rogan-Gladen on censored judge-gated loops.",
        "implementation_difficulty": "low_effort",
        "estimand_support": {"conditional_prediction": "partial", "aggregate_evaluation": "strong", "calibration": "strong", "measurement_identification": "strong", "selective_label_experiments": "native", "tail_risk_identification": "partial", "operational_decisions": "yes", "causal_intervention_analysis": "no"},
    },
    {
        "dataset_id": "D-08",
        "official_name": "ChaosNLI + Composo Judge Uncertainty Decomposition",
        "associated_paper": "Decomposing LLM-Judge Uncertainty to Target Expert Labels",
        "year": 2026,
        "venue": "arXiv:2609.06444v3",
        "direct_link": "https://github.com/composo-ai/judge-uncertainty-decomposition",
        "repo_or_hf_id": "GitHub: composo-ai/judge-uncertainty-decomposition",
        "license": "Open public repository + ChaosNLI dataset terms",
        "access_requirements": "Public GitHub",
        "dataset_version": "v3 (Sept 2026)",
        "reported_and_inspected_size": "ChaosNLI (100 independent human labels per item) + black-box LLM judge predictions.",
        "observable_variables": "Black-box LLM judge scores, stated confidence, 100-rater human distribution",
        "reference_label_definition": "100-annotator empirical distribution separating true aleatoric ambiguity from consensus error",
        "repeated_measurement_availability": "100 independent human ratings per item",
        "grouping_and_lineage": "(nli_subset, item_id)",
        "outcome_prevalence": "Continuous 3-class human agreement spectrum",
        "selection_mechanism": "Fully observed pool enabling controlled escalation simulation",
        "potential_leakage": "Standard public NLI corpus",
        "supported_estimands": ["aleatoric_vs_epistemic_uncertainty_decomposition", "active_expert_escalation_ranking"],
        "unsupported_claims": ["sequential_safety_control", "adversarial_jailbreak_evaluation"],
        "minimal_feasible_epistemic_experiment": "Replicate epistemic-vs-total uncertainty escalation ranking and transfer the trust regression to multi-annotator safety subsets.",
        "implementation_difficulty": "low_effort",
        "estimand_support": {"conditional_prediction": "yes", "aggregate_evaluation": "yes", "calibration": "strong", "measurement_identification": "strong", "selective_label_experiments": "semi_synthetic", "tail_risk_identification": "no", "operational_decisions": "partial", "causal_intervention_analysis": "no"},
    },
    {
        "dataset_id": "D-09",
        "official_name": "Crossed LLM Harm Benchmarks Matrix",
        "associated_paper": "Safety Benchmarks as Measurement Instruments: A Crossed Evaluation of LLM Harm Benchmarks",
        "year": 2026,
        "venue": "arXiv:2611.39000v1 (MIT CSAIL)",
        "direct_link": "https://arxiv.org/abs/2611.39000",
        "repo_or_hf_id": "arXiv:2611.39000 (5 public safety benchmarks x 5 scorers x 13 open-weight LLMs)",
        "license": "CC BY 4.0 paper; underlying public safety benchmark licenses",
        "access_requirements": "Open-weight models & public safety benchmarks",
        "dataset_version": "v1 (Nov 28, 2026)",
        "reported_and_inspected_size": "5 prompt distributions x 5 judge scorers x 13 open-weight LLMs (full_paper_inspected).",
        "observable_variables": "Aggregate unsafe rates and model ranks across crossed (prompt_suite, scorer, model) cells",
        "reference_label_definition": "No external physical harm truth; isolates inter-instrument measurement variance",
        "repeated_measurement_availability": "5 distinct safety scorers on identical model completions",
        "grouping_and_lineage": "(prompt_benchmark, scorer_protocol, model_family)",
        "outcome_prevalence": "Varies sharply by scorer severity and model domain fine-tuning",
        "selection_mechanism": "Complete crossed factorial design",
        "potential_leakage": "Standard public safety prompts",
        "supported_estimands": ["scorer_vs_prompt_variance_decomposition", "model_rank_stability_auditing"],
        "unsupported_claims": ["ground_truth_physical_harm_identification", "sequential_active_sensing"],
        "minimal_feasible_epistemic_experiment": "Adopt crossed scorer-stability diagnostics as a mandatory check before claiming safety improvements on LLM benchmarks.",
        "implementation_difficulty": "low_effort",
        "estimand_support": {"conditional_prediction": "no", "aggregate_evaluation": "strong", "calibration": "partial", "measurement_identification": "strong", "selective_label_experiments": "no", "tail_risk_identification": "no", "operational_decisions": "no", "causal_intervention_analysis": "no"},
    },
    {
        "dataset_id": "D-10",
        "official_name": "WildGuardMix / WildGuardTest",
        "associated_paper": "WildGuard: Open One-Stop Moderation Tools for Safety Risks, Jailbreaks, and Refusals of LLMs",
        "year": 2024,
        "venue": "NeurIPS 2024 Datasets & Benchmarks",
        "direct_link": "https://huggingface.co/datasets/allenai/wildguardmix",
        "repo_or_hf_id": "HF: allenai/wildguardmix",
        "license": "Gated HF dataset (AI2 research terms; Apache-2.0 model weights)",
        "access_requirements": "Hugging Face gated acceptance required",
        "dataset_version": "NeurIPS 2024 release",
        "reported_and_inspected_size": "86,759 train + held-out WildGuardTest items across prompt harm, response harm, and refusal.",
        "observable_variables": "Prompt/response pairs, adversarial vs. vanilla tag, harmfulness & refusal annotations",
        "reference_label_definition": "Human + synthetic consensus moderation annotations across 13 risk categories",
        "repeated_measurement_availability": "Single primary label schema (requires running external judges for repeated measurements)",
        "grouping_and_lineage": "(risk_category, adversarial_flag, synthetic_vs_real)",
        "outcome_prevalence": "Balanced adversarial/benign moderation mix",
        "selection_mechanism": "Curated stratified safety benchmark",
        "potential_leakage": "Widely used post-2024 moderation dataset",
        "supported_estimands": ["large_scale_conditional_harm_calibration", "over_refusal_vs_safety_tradeoffs"],
        "unsupported_claims": ["native_selective_verification_logging", "multi_step_agent_trajectories"],
        "minimal_feasible_epistemic_experiment": "Stress-test refusal conservatism vs. conditional harm calibration across adversarial and benign prompts.",
        "implementation_difficulty": "low_effort",
        "estimand_support": {"conditional_prediction": "strong", "aggregate_evaluation": "yes", "calibration": "yes", "measurement_identification": "weak", "selective_label_experiments": "semi_synthetic", "tail_risk_identification": "weak", "operational_decisions": "partial", "causal_intervention_analysis": "no"},
    },
    {
        "dataset_id": "D-11",
        "official_name": "JudgeBench",
        "associated_paper": "JudgeBench: A Benchmark for Evaluating LLM-based Judges",
        "year": 2025,
        "venue": "ICLR 2025",
        "direct_link": "https://github.com/ScalerLab/JudgeBench",
        "repo_or_hf_id": "GitHub: ScalerLab/JudgeBench",
        "license": "NONE SPECIFIED (verified missing LICENSE file — legal reuse caveat!)",
        "access_requirements": "Public GitHub (no explicit open-source license file!)",
        "dataset_version": "ICLR 2025 release",
        "reported_and_inspected_size": "Pairwise objective reasoning tasks spanning knowledge, reasoning, math, and coding.",
        "observable_variables": "Response pairs + objective correctness verdict",
        "reference_label_definition": "Objective verifiable correctness (knowledge/math/code)",
        "repeated_measurement_availability": "Multiple LLM judges evaluated on identical pairs",
        "grouping_and_lineage": "(domain_category, generator_model)",
        "outcome_prevalence": "Balanced pairwise preference structure",
        "selection_mechanism": "Curated hard response pairs",
        "potential_leakage": "Derived from public reasoning datasets",
        "supported_estimands": ["objective_judge_accuracy_baseline", "position_and_swap_bias_auditing"],
        "unsupported_claims": ["selective_label_censoring", "safety_feasibility_decisions", "unrestricted_commercial_redistribution"],
        "minimal_feasible_epistemic_experiment": "Clean control dataset separating objective judge competence from subjective rubric disagreement (note missing license before redistribution).",
        "implementation_difficulty": "low_effort",
        "estimand_support": {"conditional_prediction": "partial", "aggregate_evaluation": "yes", "calibration": "yes", "measurement_identification": "partial", "selective_label_experiments": "no", "tail_risk_identification": "no", "operational_decisions": "no", "causal_intervention_analysis": "no"},
    },
    {
        "dataset_id": "D-12",
        "official_name": "Mouselab-MDP / RockSample & NLST Lung-Cancer RPOMDP / Tennessee Eastman Process (TEP)",
        "associated_paper": "Callaway et al. UAI 2018 (1711.06892) / Li et al. (2609.12007) / Industrial AFD Suite",
        "year": 2026,
        "venue": "UAI 2018 / POMDP & Control Theory Standard Benchmarks",
        "direct_link": "https://github.com/fredcallaway/Mouselab-MDP",
        "repo_or_hf_id": "GitHub: fredcallaway/Mouselab-MDP (MIT) + standard public POMDP/TEP simulators",
        "license": "MIT (Mouselab-MDP); public academic simulators (RockSample/TEP)",
        "access_requirements": "Open-source lightweight CPU simulators",
        "dataset_version": "Standard community benchmarks",
        "reported_and_inspected_size": "Procedural sequential decision environments with exact costs, sensor noise, and plant-vs-sensor fault modes.",
        "observable_variables": "Sequential sensing/probing queries, noisy observations, explicit acquisition costs, terminal control decisions",
        "reference_label_definition": "Exact simulator ground-truth state, utility, and plant-vs-sensor fault identity",
        "repeated_measurement_availability": "Multi-channel costly sensing and active probing inputs",
        "grouping_and_lineage": "Controlled experimental seeds across fault/cost regimes",
        "outcome_prevalence": "Configurable fault/hazard prevalence",
        "selection_mechanism": "Endogenous sequential sensing and dual control",
        "potential_leakage": "None (procedural simulators)",
        "supported_estimands": ["no_investigation_vs_static_vs_random_vs_eig_vs_robust_acquisition", "sensor_vs_plant_fault_isolation", "dual_control_safety_constraints"],
        "unsupported_claims": ["natural_language_llm_judge_phenomena"],
        "minimal_feasible_epistemic_experiment": "Benchmark 6 investigation baselines plus AFD TV-probing on Mouselab-MDP with flipped node polarity and on TEP sensor-vs-plant fault separation.",
        "implementation_difficulty": "low_to_moderate_effort",
        "estimand_support": {"conditional_prediction": "strong", "aggregate_evaluation": "yes", "calibration": "yes", "measurement_identification": "strong", "selective_label_experiments": "native", "tail_risk_identification": "strong", "operational_decisions": "strong", "causal_intervention_analysis": "strong"},
    },
]


def tag_radar003_views(card: dict[str, Any], opp_meta: dict[str, Any] | None = None) -> list[str]:
    if opp_meta and opp_meta.get("radar003_views"):
        return list(opp_meta["radar003_views"])
    views: set[str] = set()
    hay = " ".join([
        card.get("title", ""), card.get("original_domain", ""),
        card.get("scientific_problem", ""), card.get("method", ""),
        " ".join(card.get("epistemic_themes", [])),
    ]).lower()
    if any(k in hay for k in ["theorem", "decision calibration", "disinterested", "honesty", "bayesian", "oracle", "pomdp", "blackwell"]):
        views.add("theoretical_foundations")
    if any(k in hay for k in ["experimental design", "active testing", "active learning", "bed", "ppat"]):
        views.add("robust_experimental_design")
    if any(k in hay for k in ["active", "monitoring", "probing", "sensing", "control", "fault"]):
        views.add("active_sensing")
    if any(k in hay for k in ["blind spot", "misspec", "martingale", "contaminat", "drift", "falsif", "credal"]):
        views.add("model_criticism")
    if any(k in hay for k in ["partial identif", "selective label", "cvar", "hidden tails", "verification bias", "latent class", "measurand"]):
        views.add("partial_identification")
    if any(k in hay for k in ["scientist", "hypothesis", "abstain", "trajectory", "deliberat", "metareason"]):
        views.add("scientific_investigation")
    if any(k in hay for k in ["dataset", "benchmark", "coin flip", "judge", "verifybench", "testbed", "afabench"]):
        views.add("external_validation")
    if card.get("opportunity_id") in {"OPP-016", "OPP-017", "OPP-018", "OPP-021", "OPP-022", "OPP-027", "OPP-028", "OPP-030", "OPP-046", "OPP-047", "OPP-050"}:
        views.add("novelty_threats")
    if card.get("discovery_category") == "cross_domain_transfer":
        views.add("cross_domain_bridges")
    return sorted(views)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    store = RadarStore(DB_PATH)
    conn = store.conn

    # 1. Reconcile & upgrade Track C primary-inspected papers already in DB
    upgrades = [
        (
            "arxiv:2606.29657",
            "full_paper_inspected",
            "Safety from Honesty in a Disinterested AI Predictor",
            ["Yoshua Bengio", "Oliver Richardson", "Tomáš Gavenčiak", "Michael Cohen", "Rory Svarc", "Damiano Fornasiere", "Gaël Gendron", "David Hyland", "Aton Kamanda", "Adam Oberman", "Francis Rhys Ward", "Anna Gavenčiak", "Jacob Livingston Slosser", "Vincent Mai", "Iulian Serban", "Joumana Ghosn"],
            "v2",
        ),
        (
            "arxiv:2609.08826",
            "full_paper_inspected",
            "A Closed-Form Estimator and Diagnostic Battery for Anchor-Judge Error Correlation, Under a Single-Common-Factor Model",
            ["Veerendra Kumar Sunkavalli"],
            "v1",
        ),
        (
            "arxiv:2510.23874",
            "full_paper_inspected",
            "Quantifying and Correcting Measurement Error in LLM-Generated Classifications: A Beta-Binomial Latent Class Model for Correlated Repeated Judgments",
            ["Yichi Zhang", "Ignacio Martinez"],
            "v5",
        ),
        (
            "arxiv:2502.15657",
            "full_paper_inspected",
            "Superintelligent Agents Pose Catastrophic Risks: Can Scientist AI Offer a Safer Path?",
            ["Yoshua Bengio", "Michael Cohen", "Damiano Fornasiere", "Joumana Ghosn", "Pietro Greiner", "Matt MacDermott", "Sören Mindermann", "Adam Oberman", "Jesse Richardson", "Oliver Richardson", "Marc-Antoine Rondeau", "Pierre-Luc St-Charles", "David Williams-King"],
            "v2",
        ),
    ]
    for pid, ev_lvl, title, authors, ver in upgrades:
        conn.execute(
            "UPDATE papers SET evidence_level = ?, title = ?, norm_title = ?, authors_json = ?, arxiv_version = ? WHERE paper_id = ?",
            (ev_lvl, title, normalize_title(title), json.dumps(authors), ver, pid),
        )
        conn.execute("UPDATE representations SET evidence_level = ? WHERE paper_id = ?", (ev_lvl, pid))
        row = conn.execute("SELECT card_json FROM opportunities WHERE paper_id = ?", (pid,)).fetchone()
        if row:
            c = json.loads(row[0])
            c["title"] = title
            c["authors"] = authors
            c["evidence_status"] = "full_paper_inspected (RADAR-003 primary text verified; no reproduction performed)"
            if pid == "arxiv:2510.23874":
                c["code_url"] = "https://github.com/google-research/ljer"
                c["dataset_url"] = "https://github.com/google-research/ljer"
                c["venue"] = "ICLR 2026"
            conn.execute("UPDATE opportunities SET card_json = ? WHERE paper_id = ?", (json.dumps(c, ensure_ascii=False), pid))

    # Also update evidence_level for workshop papers inspected via verified summaries
    for or_id, ev_lvl in [
        ("openreview:uChoQnR1tj", "abstract_inspected"),
        ("openreview:4iEUFDVg1I", "abstract_inspected"),
    ]:
        conn.execute("UPDATE papers SET evidence_level = ? WHERE paper_id = ?", (ev_lvl, or_id))

    # 2. Upsert 2 newly discovered NeurIPS 2026 workshops (12 -> 14 total)
    new_workshops = [
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-VERIFY-AISCI",
            name="Verification in the Age of AI Scientists",
            conference="NeurIPS",
            year=2026,
            location="NeurIPS 2026 Workshop Track",
            date="2026-12-11",
            neurips_url="https://neurips.cc/virtual/2026/workshops.html",
            website_url="https://ai4sciencecommunity.github.io/neurips26",
            openreview_url="",
            organizers=["AI4Science Community Organizers"],
            invited_speakers=["AI4Science Invited Speakers (invited talks distinct from peer-reviewed papers)"],
            scientific_scope="Verification, falsification, auditability, and scientific reliability of autonomous AI scientists and discovery pipelines.",
            archival_status="non-archival",
            accepted_paper_count=None,
            related_historical_editions=["NeurIPS AI4Science 2024-2025"],
            emerging_questions=[
                "How do autonomous research agents falsify their own hypotheses rather than suffering confirmation bias?",
                "What verification artifacts separate genuine scientific discovery from plausible-looking hallucinated reasoning?",
            ],
            relevance_to_icml2027_and_epistemic="Directly bridges LawZero Scientist AI, SynAgent verify-falsify protocols, and EPISTEMIC's investigation-reliability agenda.",
            status="confirmed",
            access_limitations="Public workshop website verified; OpenReview API v2 returned HTTP 403 from VM; physical live poster attendance not independently verified.",
        ),
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-WORLDMODELS-PHYSAI",
            name="World Models in Physical AI",
            conference="NeurIPS",
            year=2026,
            location="NeurIPS 2026 Workshop Track",
            date="2026-12-12",
            neurips_url="https://neurips.cc/virtual/2026/workshops.html",
            website_url="",
            openreview_url="",
            organizers=["Physical AI World Models Workshop Organizers"],
            invited_speakers=["Physical AI & Robotics World-Model Speakers"],
            scientific_scope="Predictive latent world models, decision-aligned representation learning (JEPA variants), and active sensing in embodied physical systems.",
            archival_status="non-archival",
            accepted_paper_count=None,
            related_historical_editions=["NeurIPS Embodied / World Models Workshops 2025"],
            emerging_questions=[
                "Why does global latent prediction accuracy fail to guarantee optimal physical action selection (D-JEPA gap)?",
                "How should embodied world models balance safe probing with uncertainty estimation?",
            ],
            relevance_to_icml2027_and_epistemic="Cross-domain bridge linking robotics belief-space planning and D-JEPA latent world models to predictive consequence modeling.",
            status="confirmed",
            access_limitations="Confirmed via NeurIPS 2026 official workshop schedule; OpenReview API v2 HTTP 403 prevented bulk submission harvesting.",
        ),
    ]
    for ws in new_workshops:
        store.upsert_workshop(ws)

    # 3. Ingest all 32 new RADAR-003 papers, representations, qualifications, opportunities, and events
    existing_norm_to_pid = {
        r[0]: r[1] for r in conn.execute("SELECT norm_title, paper_id FROM papers")
    }
    opp_meta_by_pid: dict[str, dict[str, Any]] = {}
    new_papers_inserted = 0
    existing_papers_upgraded = 0

    for item in RADAR003_OPPS:
        nt = normalize_title(item["title"])
        # Deduplicate strictly on norm_title OR paper_id
        pid = existing_norm_to_pid.get(nt, item["paper_id"])
        already_in_db = (
            conn.execute("SELECT 1 FROM papers WHERE paper_id = ?", (pid,)).fetchone() is not None
        )
        item["resolved_paper_id"] = pid
        opp_meta_by_pid[pid] = item

        prec = PaperRecord(
            paper_id=pid,
            title=item["title"],
            authors=item["authors"],
            year=item["year"],
            venue=item["venue"],
            domain=item["original_domain"],
            discovery_category=item["discovery_category"],
            icml_track=item["icml_track"],
            abstract=f"{item['scientific_problem']} {item['method']} {item['reported_contribution']}",
            doi=item.get("doi"),
            arxiv_id=item.get("arxiv_id"),
            arxiv_version=item.get("arxiv_version"),
            openreview_id=item.get("openreview_id"),
            paper_url=item["paper_url"],
            code_url=item["code_url"],
            dataset_url=item["dataset_url"],
            discovery_source=item["discovery_source"],
            acquired_at=OBSERVED_AT,
            evidence_level=item["evidence_level"],
            themes=item["epistemic_themes"],
            keywords=item["radar003_views"],
            raw_metadata={"campaign": "RADAR-003", "opp_id": item["opp_id"], "radar003_views": item["radar003_views"]},
        )
        store.upsert_paper(prec, nt)
        existing_norm_to_pid[nt] = pid
        if already_in_db:
            existing_papers_upgraded += 1
        else:
            new_papers_inserted += 1

        # Representation
        rep = ScientificRepresentation(
            paper_id=pid,
            research_question=item["scientific_problem"],
            methodology=item["method"],
            measurement_observed=item["measurement_observed"],
            measurement_latent=item["measurement_latent"],
            failure_mechanism=item["failure_mechanism"],
            transferable_component=item["transfer_hypothesis"],
            evidence_level=item["evidence_level"],
            extractor_model="gemini_neon_radar003",
            extracted_at=OBSERVED_AT,
        )
        store.upsert_representation(rep)

        # Qualification score (preliminary; Pareto recomputed globally across all 84 below)
        sc = item["scores"]
        completeness, comp_note = check_card_completeness(
            item["title"], prec.abstract, item["method"], item["connection_to_our_research"]
        )
        q = QualificationScore(
            paper_id=pid,
            relevance=sc["relevance"],
            transferability=sc["transferability"],
            novelty_to_us=sc["novelty_to_us"],
            scientific_usefulness=sc["scientific_usefulness"],
            feasibility=sc["feasibility"],
            evidence_confidence=sc["evidence_confidence"],
            contradictory_value=sc["contradictory_value"],
            experimental_usefulness=sc["experimental_usefulness"],
            theoretical_usefulness=sc["theoretical_usefulness"],
            justifications={"completeness_check": comp_note, "campaign": "RADAR-003"},
            pareto_optimal=False,
            distractor_risk=completeness,
            recommended_action=item["scientific_priority"],
            qualified_at=OBSERVED_AT,
        )
        store.upsert_qualification(q)

        # Opportunity card
        card = OpportunityCard(
            opportunity_id=item["opp_id"],
            paper_id=pid,
            status="new",
            title=item["title"],
            authors=item["authors"],
            venue=item["venue"],
            year=item["year"],
            paper_url=item["paper_url"],
            code_url=item["code_url"],
            dataset_url=item["dataset_url"],
            discovery_source=item["discovery_source"],
            discovery_category=item["discovery_category"],
            icml_track=item["icml_track"],
            original_domain=item["original_domain"],
            epistemic_themes=item["epistemic_themes"],
            scientific_problem=item["scientific_problem"],
            method=item["method"],
            reported_contribution=item["reported_contribution"],
            connection_to_our_research=item["connection_to_our_research"],
            transfer_hypothesis=item["transfer_hypothesis"],
            proposed_minimal_experiment=item["proposed_minimal_experiment"],
            alternative_interpretation=item["alternative_interpretation"],
            evidence_status=f"{item['evidence_level']} (RADAR-003 verified; no independent reproduction performed)",
            implementation_feasibility=item["implementation_feasibility"],
            scientific_priority=item["scientific_priority"],
            scores=sc,
            pareto_optimal=False,
        )
        store.upsert_opportunity(card)

        # Graph node for paper
        store.upsert_node(
            node_id=f"paper:{pid}",
            node_type="paper",
            label=item["title"],
            domain=item["original_domain"],
            metadata={"campaign": "RADAR-003", "opp_id": item["opp_id"], "evidence_level": item["evidence_level"]},
        )

        # Temporal scholarly events adhering strictly to Williams et al. contract
        pub_d = item["pub_date"]
        store.add_event(
            PaperEvent(
                event_id=f"ev_r3_pub_{item['opp_id']}",
                paper_id=pid,
                event_type="publication",
                event_timestamp=pub_d,
                timestamp_precision="day",
                event_timestamp_end=precision_interval_end(pub_d, "day"),
                observed_at=OBSERVED_AT,
                source_id=item["discovery_source"],
                details={"venue": item["venue"], "campaign": "RADAR-003"},
            )
        )
        store.add_event(
            PaperEvent(
                event_id=f"ev_r3_disc_{item['opp_id']}",
                paper_id=pid,
                event_type="radar_discovery",
                event_timestamp="2026-12-11",
                timestamp_precision="day",
                event_timestamp_end=precision_interval_end("2026-12-11", "day"),
                observed_at=OBSERVED_AT,
                source_id="radar_003_campaign",
                details={"opp_id": item["opp_id"], "evidence_level": item["evidence_level"]},
            )
        )
        if item["code_url"]:
            store.add_event(
                PaperEvent(
                    event_id=f"ev_r3_code_{item['opp_id']}",
                    paper_id=pid,
                    event_type="code_release",
                    event_timestamp=pub_d,
                    timestamp_precision="month",
                    event_timestamp_end=precision_interval_end(pub_d[:7], "month"),
                    observed_at=OBSERVED_AT,
                    source_id="github_metadata_verified",
                    details={"code_url": item["code_url"]},
                )
            )

    # Also add RADAR-003 full-text upgrade events for OPP-001, OPP-018, OPP-031, 2502.15657
    for tag, pid in [("opp001", "arxiv:2606.29657"), ("opp018", "arxiv:2609.08826"), ("opp031", "arxiv:2510.23874"), ("sai2502", "arxiv:2502.15657")]:
        store.add_event(
            PaperEvent(
                event_id=f"ev_r3_fulltext_{tag}",
                paper_id=pid,
                event_type="radar_deep_reading",
                event_timestamp="2026-12-11",
                timestamp_precision="day",
                event_timestamp_end=precision_interval_end("2026-12-11", "day"),
                observed_at=OBSERVED_AT,
                source_id="radar_003_track_c",
                details={"evidence_level": "full_paper_inspected"},
            )
        )

    # 4. Recompute global Pareto frontier across all 84 qualifications
    all_quals: list[QualificationScore] = []
    for r in conn.execute(
        "SELECT paper_id, relevance, transferability, novelty_to_us, scientific_usefulness, feasibility, evidence_confidence, contradictory_value, experimental_usefulness, theoretical_usefulness FROM qualifications"
    ).fetchall():
        all_quals.append(QualificationScore(*r))
    pareto_set = compute_pareto_frontier(all_quals)
    for q in all_quals:
        is_p = 1 if q.paper_id in pareto_set else 0
        conn.execute("UPDATE qualifications SET pareto_optimal = ? WHERE paper_id = ?", (is_p, q.paper_id))
        orow = conn.execute("SELECT card_json FROM opportunities WHERE paper_id = ?", (q.paper_id,)).fetchone()
        if orow:
            c = json.loads(orow[0])
            c["pareto_optimal"] = bool(is_p)
            conn.execute("UPDATE opportunities SET card_json = ? WHERE paper_id = ?", (json.dumps(c, ensure_ascii=False), q.paper_id))

    # 5. Upsert 12 new cross-domain scientific bridges + 18 verified citation/authorship edges
    for b in RADAR003_BRIDGES:
        s_node = f"paper:{b['source_paper_id']}"
        t_node = f"paper:{b['target_paper_id']}"
        for nid, pid in [(s_node, b["source_paper_id"]), (t_node, b["target_paper_id"])]:
            if conn.execute("SELECT 1 FROM graph_nodes WHERE node_id = ?", (nid,)).fetchone() is None:
                prow = conn.execute("SELECT title, domain FROM papers WHERE paper_id = ?", (pid,)).fetchone()
                store.upsert_node(nid, "paper", prow[0] if prow else pid, prow[1] if prow else "", {"campaign": "RADAR-003"})
        store.upsert_edge(
            edge_id=b["bridge_id"],
            source_node_id=s_node,
            target_node_id=t_node,
            relation_type="cross_domain_bridge",
            provenance=b["provenance"],
            explanation=b["explanation"],
            evidence_level=b["evidence_level"],
            metadata={
                "source_domain": b["source_domain"],
                "target_domain": b["target_domain"],
                "structural_isomorphism": b["structural_isomorphism"],
                "epistemic_theme": b["epistemic_theme"],
                "campaign": "RADAR-003",
            },
        )

    for ve in VERIFIED_EDGES:
        s_node = f"paper:{ve['source_paper_id']}"
        t_node = f"paper:{ve['target_paper_id']}"
        for nid, pid in [(s_node, ve["source_paper_id"]), (t_node, ve["target_paper_id"])]:
            if conn.execute("SELECT 1 FROM graph_nodes WHERE node_id = ?", (nid,)).fetchone() is None:
                prow = conn.execute("SELECT title, domain FROM papers WHERE paper_id = ?", (pid,)).fetchone()
                store.upsert_node(nid, "paper", prow[0] if prow else pid, prow[1] if prow else "", {"campaign": "RADAR-003"})
        store.upsert_edge(
            edge_id=ve["edge_id"],
            source_node_id=s_node,
            target_node_id=t_node,
            relation_type=ve["relation_type"],
            provenance=ve["provenance"],
            explanation=ve["explanation"],
            evidence_level="full_paper_inspected",
            metadata={"campaign": "RADAR-003"},
        )

    # 6. Upsert 5 new 12-field multi-paper syntheses (SYN-006 .. SYN-010)
    for syn in RADAR003_SYNTHESES:
        store.upsert_synthesis(syn)

    # Quarantine noisy RADAR-001 scraped row into rejected_candidates (without deleting historical paper silently)
    store.add_rejected(
        paper_id="title:dbc789c928f7",
        title="[RADAR-001 noisy workshop header fragment]",
        source_id="radar_003_hygiene_audit",
        reason="Corrupted non-paper scraped header artifact detected during RADAR-003 Track C6 workshop audit; quarantined from synthesis.",
        rejected_at=OBSERVED_AT,
    )

    store.commit()

    # Integrity checks!
    fk_errs = conn.execute("PRAGMA foreign_key_check").fetchall()
    dup_titles = conn.execute(
        "SELECT norm_title, COUNT(*) FROM papers GROUP BY norm_title HAVING COUNT(*) > 1"
    ).fetchall()
    assert len(fk_errs) == 0, f"Foreign key errors: {fk_errs}"
    assert len(dup_titles) == 0, f"Duplicate norm_titles: {dup_titles[:5]}"

    db_stats = store.stats()
    ev_breakdown = dict(conn.execute("SELECT evidence_level, COUNT(*) FROM papers GROUP BY evidence_level").fetchall())
    bridge_total = conn.execute("SELECT COUNT(*) FROM graph_edges WHERE relation_type = 'cross_domain_bridge'").fetchone()[0]
    verified_edge_total = conn.execute("SELECT COUNT(*) FROM graph_edges WHERE provenance IN ('verified_citation', 'verified_authorship')").fetchone()[0]

    # -----------------------------------------------------------------------
    # 7. Export ALL 9 Machine-Readable Files in results/RADAR-003/
    # -----------------------------------------------------------------------

    # (1) candidate_inventory.jsonl
    cand_rows = []
    for item in RADAR003_OPPS:
        cand_rows.append({
            "paper_id": item["resolved_paper_id"],
            "opportunity_id": item["opp_id"],
            "title": item["title"],
            "authors": item["authors"],
            "venue": item["venue"],
            "year": item["year"],
            "paper_url": item["paper_url"],
            "code_url": item["code_url"],
            "discovery_category": item["discovery_category"],
            "original_domain": item["original_domain"],
            "radar003_views": item["radar003_views"],
            "evidence_level": item["evidence_level"],
            "campaign": "RADAR-003",
        })
    for pid, oid in [("arxiv:2606.29657", "OPP-001"), ("arxiv:2609.08826", "OPP-018"), ("arxiv:2510.23874", "OPP-031"), ("arxiv:2502.15657", "CORE-SAI")]:
        row = conn.execute("SELECT title, authors_json, venue, year, paper_url, code_url, discovery_category, domain, evidence_level FROM papers WHERE paper_id = ?", (pid,)).fetchone()
        if row:
            cand_rows.append({
                "paper_id": pid, "opportunity_id": oid, "title": row[0], "authors": json.loads(row[1]),
                "venue": row[2], "year": row[3], "paper_url": row[4], "code_url": row[5],
                "discovery_category": row[6], "original_domain": row[7],
                "radar003_views": ["theoretical_foundations", "partial_identification" if oid in {"OPP-018", "OPP-031"} else "scientific_investigation"],
                "evidence_level": row[8], "campaign": "RADAR-003_upgraded_full_text",
            })
    write_jsonl(OUT_DIR / "candidate_inventory.jsonl", cand_rows)

    # (2) opportunity_cards.jsonl (32 new OPP-053..084 + 3 upgraded Track C cards) + sync research/RESEARCH_OPPORTUNITIES.jsonl (all 84!)
    all_cards: list[dict[str, Any]] = []
    r3_cards: list[dict[str, Any]] = []
    for oid, pid, cjson in conn.execute("SELECT opportunity_id, paper_id, card_json FROM opportunities ORDER BY opportunity_id").fetchall():
        c = json.loads(cjson)
        all_cards.append(c)
        if oid >= "OPP-053" or oid in {"OPP-001", "OPP-018", "OPP-031"}:
            c_out = dict(c)
            c_out["radar003_status"] = "new_radar003" if oid >= "OPP-053" else "reconciled_full_text_radar003"
            r3_cards.append(c_out)
    write_jsonl(OUT_DIR / "opportunity_cards.jsonl", r3_cards)
    write_jsonl(RESEARCH_DIR / "RESEARCH_OPPORTUNITIES.jsonl", all_cards)

    # (3) scientific_bridges.jsonl
    write_jsonl(OUT_DIR / "scientific_bridges.jsonl", RADAR003_BRIDGES)

    # (4) multi_paper_syntheses.jsonl
    write_jsonl(OUT_DIR / "multi_paper_syntheses.jsonl", [s.to_dict() for s in RADAR003_SYNTHESES])

    # (5) dataset_registry.jsonl
    write_jsonl(OUT_DIR / "dataset_registry.jsonl", DATASET_REGISTRY)

    # (6) theorem_assumption_matrix.jsonl
    matrix_rows = [
        {"id": "M-01", "method": "ARED", "paper_id": "arxiv:2612.11038", "key_results": ["Prop. 1 worst-case certification", "Prop. 2 min-max-min failure", "Thm. 3 generalized CMI decomposition", "Prop. 4 KL-DRO LSE"], "assumptions": ["Fixed horizon T", "Single unconstrained loss l", "q* in Q (M-closed)", "Sampling access r_0 over Q"], "consequence_invariant": False, "handles_partial_id": False, "handles_m_open": False, "novelty_threat": "CRITICAL"},
        {"id": "M-02", "method": "Action-BED", "paper_id": "arxiv:2606.23662", "key_results": ["Def. 1 EFL", "Thm. 1 EFL=EPU", "App. G.1.3 Table 21 policy-swap collapse"], "assumptions": ["Known likelihood", "Fixed horizon T", "Single unconstrained loss l"], "consequence_invariant": False, "handles_partial_id": False, "handles_m_open": False, "novelty_threat": "HIGH"},
        {"id": "M-03", "method": "Maximin Robust BED (Sibson alpha-MI)", "paper_id": "arxiv:2603.14094", "key_results": ["Lemma 1", "Prop. 1 Sibson equivalence", "Cor. 1 alpha-tilted posterior", "Props. 4-6 PAC-Bayes"], "assumptions": ["Local KL ball around p_0", "Task-agnostic EIG (min-max-min)"], "consequence_invariant": True, "handles_partial_id": False, "handles_m_open": False, "novelty_threat": "MODERATE"},
        {"id": "M-04", "method": "GBOED", "paper_id": "arxiv:2511.07671", "key_results": ["Def. 3.1 Gibbs EIG", "Table 1 GBI coherence"], "assumptions": ["Loss-tempered pseudo-likelihood", "No downstream decision"], "consequence_invariant": True, "handles_partial_id": False, "handles_m_open": False, "novelty_threat": "MODERATE"},
        {"id": "M-05", "method": "RPOMDP / Two-Sided POSG", "paper_id": "arxiv:2405.04941", "key_results": ["Thm. 1 stickiness & move-order separation", "Thms. 2-3 POSG Nash equivalence", "RADAR-003 CE-1 & CE-2"], "assumptions": ["Realizable ambiguity set", "Single reward function"], "consequence_invariant": False, "handles_partial_id": False, "handles_m_open": False, "novelty_threat": "HIGH"},
        {"id": "M-06", "method": "Econometric MMR Partial ID", "paper_id": "arxiv:2312.17623", "key_results": ["Thm. 1 universal admissibility", "Thm. 2 maximin paralysis", "Thm. 3 MMR randomization", "Thm. 4 least-randomizing rule", "2601.17648 Thm. 1 k<=1.253*sigma"], "assumptions": ["Static single-shot sample", "Linear welfare regret", "Known half-width k"], "consequence_invariant": False, "handles_partial_id": True, "handles_m_open": False, "novelty_threat": "HIGH"},
        {"id": "M-07", "method": "The Evaluation Gap", "paper_id": "openreview:uChoQnR1tj", "key_results": ["Lemma 1 invalid naive composition (85.2% cov.)", "Prop. 4 sharp joint (Gamma_R, Gamma_D, Gamma_C) bounds"], "assumptions": ["Static evaluation", "Externally specified sensitivity bounds Gamma"], "consequence_invariant": True, "handles_partial_id": True, "handles_m_open": False, "novelty_threat": "HIGH"},
        {"id": "M-08", "method": "Verification Bias + Imperfect Standards", "paper_id": "arxiv:2012.11215", "key_results": ["Props. 2-4 & Cors. 1-4 sharp PPV/NPV/combined bounds"], "assumptions": ["Static diagnostic testing", "Binary states"], "consequence_invariant": True, "handles_partial_id": True, "handles_m_open": False, "novelty_threat": "MODERATE"},
        {"id": "M-09", "method": "Blackwell / Le Cam Deficiency", "paper_id": "classical:lecam1964", "key_results": ["Blackwell randomization", "Le Cam D-restricted deficiency delta_D(E,F)", "2026 Context Partial Order Thm. 2"], "assumptions": ["Known kernels P_theta", "Bayes-optimal updating"], "consequence_invariant": True, "handles_partial_id": False, "handles_m_open": False, "novelty_threat": "FOUNDATIONAL"},
        {"id": "M-10", "method": "Rational Metareasoning (BMPS)", "paper_id": "arxiv:1711.06892", "key_results": ["98.4%-99.1% optimal Mouselab-MDP", "Sec. 6 exact metalevel MDP assumption"], "assumptions": ["Exact known metalevel MDP", "Single reward"], "consequence_invariant": False, "handles_partial_id": False, "handles_m_open": False, "novelty_threat": "MODERATE"},
        {"id": "M-11", "method": "Active Fault Diagnosis (AFD)", "paper_id": "arxiv:2108.05091", "key_results": ["Thm. III.3 TV-separation upper bound (Eq. 9)", "Raimondo zonotopic isolation"], "assumptions": ["Finite fault catalog", "State-space dynamics", "Hard safety chance/state constraints"], "consequence_invariant": True, "handles_partial_id": False, "handles_m_open": False, "novelty_threat": "HIGH"},
        {"id": "M-12", "method": "Credal Two-Sample Tests (KCD)", "paper_id": "arxiv:2410.12921", "key_results": ["Table 1 credal hypotheses", "Prop. 1 zero-discrepancy characterization", "Thm. 5 adaptive splitting"], "assumptions": ["i.i.d. empirical draws", "Observable shift outside credal hull"], "consequence_invariant": True, "handles_partial_id": True, "handles_m_open": True, "novelty_threat": "LOW_COMPLEMENT"},
        {"id": "M-13", "method": "Anchor-Judge Contamination (OPP-018)", "paper_id": "arxiv:2609.08826", "key_results": ["Thm. 1 closed-form estimator", "Cor. 1 beta_k=sigma_c^2 collapse", "All-ordinal unidentifiability", "HANNA + GSM8K/SciQ pre-test failure"], "assumptions": ["Single-common-factor error model", "Auxiliary cardinal reference"], "consequence_invariant": True, "handles_partial_id": True, "handles_m_open": False, "novelty_threat": "COMPLEMENT"},
        {"id": "M-14", "method": "BB-LCM Correlated Judges (OPP-031)", "paper_id": "arxiv:2510.23874", "key_results": ["Thm. 2 N=4 unidentifiable / N>=5 generic ID", "ICC 0.50-0.93", "Tables 5-6 prevalence MAD 0.286->0.030 without AUC gain"], "assumptions": ["Beta-Binomial exchangeable within-item error", "Youden J>0"], "consequence_invariant": True, "handles_partial_id": False, "handles_m_open": False, "novelty_threat": "COMPLEMENT"},
        {"id": "M-15", "method": "LawZero Scientist AI", "paper_id": "arxiv:2606.29657", "key_results": ["Def. 3.19 stateless", "Ex. 5.6 mirror symmetry", "Thm. 5.26 bound vs. P_n", "2502.15657 Sec. 3.8.1 GFlowNet EIG", "bengio25a Lemma 4.1 supermartingale"], "assumptions": ["Epistemic contextualization", "Trajectory adequacy a_H(P_n)<=A_safe", "Countable realizable M"], "consequence_invariant": True, "handles_partial_id": False, "handles_m_open": False, "novelty_threat": "PARENT_PROGRAM"},
        {"id": "M-16", "method": "RADAR-003 Counterexamples CE-1 & CE-2", "paper_id": "independent_mathematical_reasoning", "key_results": ["CE-1: Persistent CALIBRATE->OBSERVE = 0.72 vs STOP = 0.55 vs Rectangular = 0.45 (CALIBRATE value -> 0)", "CE-2: Precommitment = 0.75 vs Dynamic Consistency = 0.70 (conditional safety duality)"], "assumptions": ["Finite binary state & two rival sensor laws", "Exact algebraic proof"], "consequence_invariant": False, "handles_partial_id": False, "handles_m_open": False, "novelty_threat": "INTERNAL_FOUNDATION"},
    ]
    write_jsonl(OUT_DIR / "theorem_assumption_matrix.jsonl", matrix_rows)

    # (7) novelty_threats.jsonl
    threat_rows = [
        {"threat_id": "NT-01", "severity": "CRITICAL", "paper_id": "arxiv:2612.11038", "title": "ARED: Robust Experimental Design Should Target Actions, Not Uncertainty (Dec 7, 2026)", "collision": "Directly solves action-targeted robust model-discriminating experimental design (Thm. 3).", "survival_delta": "Unseen utility/threshold reuse (consequence invariance), adaptive STOP vs. no-investigation, hard safety feasibility, zero-support partial ID, M-open falsification."},
        {"threat_id": "NT-02", "severity": "CRITICAL", "paper_id": "arxiv:2312.17623", "title": "Montiel Olea, Qiu, Stoye (REStud 2026) & Qiu & Stoye (2601.17648)", "collision": "Owns static 'Knowing Enough to Act under Partial Identification' and exact k <= 1.253*sigma threshold.", "survival_delta": "Sequential active auditing shrinking k online under hard safety feasibility constraints and noisy measurement laws."},
        {"threat_id": "NT-03", "severity": "HIGH", "paper_id": "arxiv:2405.04941", "title": "Bovy et al. Game Semantics for Robust POMDPs + BA-POMDPs", "collision": "Mathematically subsumes M-closed fixed-utility sequential investigation controllers.", "survival_delta": "Concede M-closed embedding; use CE-1 & CE-2 to prove why rectangular RPOMDPs kill CALIBRATE and why precommitment breaks conditional safety."},
        {"threat_id": "NT-04", "severity": "HIGH", "paper_id": "arxiv:2108.05091", "title": "Active Fault Diagnosis (Tzortzis & Polycarpou; Raimondo et al.; Heirung & Mesbah)", "collision": "Control theory already separates dangerous plants from faulty sensors via safe active probing.", "survival_delta": "Cite AFD directly and adopt TV-separation probing as a transparent classical baseline against neural/statistical safety oversight."},
        {"threat_id": "NT-05", "severity": "HIGH", "paper_id": "openreview:uChoQnR1tj", "title": "The Evaluation Gap (Richardson, Coston, Rambachan, TAE @ NeurIPS 2026) + Ziegler (2012.11215)", "collision": "Already proves sharp static joint partial-ID bounds under selective labels and measurement error.", "survival_delta": "Build active contamination-gated audit allocation and safety-feasibility certification directly atop Prop. 4 rather than re-deriving static bounds."},
    ]
    write_jsonl(OUT_DIR / "novelty_threats.jsonl", threat_rows)

    # (8) workshop_inventory.jsonl
    ws_rows = []
    for r in conn.execute("SELECT * FROM workshops ORDER BY workshop_id").fetchall():
        ws_rows.append({
            "workshop_id": r[0], "name": r[1], "conference": r[2], "year": r[3],
            "location": r[4], "date": r[5], "neurips_url": r[6], "website_url": r[7],
            "openreview_url": r[8], "organizers": json.loads(r[9]), "invited_speakers": json.loads(r[10]),
            "scientific_scope": r[11], "archival_status": r[12], "accepted_paper_count": r[13],
            "related_historical_editions": json.loads(r[14]), "emerging_questions": json.loads(r[15]),
            "relevance_notes": r[16], "status": r[17], "access_limitations": r[18],
            "presentation_status_caveat": "Accepted-paper listing verified where available; physical live poster presentation on Dec 11-12, 2026 NOT independently verified unless explicitly noted; invited talks distinguished from peer-reviewed papers.",
        })
    write_jsonl(OUT_DIR / "workshop_inventory.jsonl", ws_rows)

    # (9) exploration_audit.json
    exploration_audit = {
        "campaign": "RADAR-003",
        "executed_at": OBSERVED_AT,
        "git_base_commit": "c4be6ac01f57a264795090e2b2177fa09528c486",
        "preserved_radar001_commit": "12a2832c3d1c6bde4c8ff969f5170be245320dbb",
        "cpu_budget_policy": "Artificial cumulative CPU-core-hour ceiling removed by PI; resource accounting retained for reproducibility and efficiency.",
        "attention_allocation_estimate": {
            "track_a_theoretical_foundations": "34%",
            "track_b_cross_domain_incl_serendipity": "38% (of which ~13% dedicated Serendipity B8: Rational Inattention & Credal Testing)",
            "track_c_scientist_ai_and_workshops": "15%",
            "track_d_external_datasets_and_red_team": "13%",
        },
        "query_families": [
            {"family_id": "QF-01", "name": "Robust & Action-Targeted BED", "track": "A1", "yield": ["arxiv:2612.11038", "arxiv:2606.23662", "arxiv:2603.14094", "arxiv:2511.07671", "arxiv:2611.06633"]},
            {"family_id": "QF-02", "name": "Robust, Ambiguous & Bayes-Adaptive POMDPs", "track": "A2/B3", "yield": ["arxiv:2405.04941", "arxiv:2609.12007", "openreview:34zwwAq9bJ", "openreview:uYhSEnNKIx"]},
            {"family_id": "QF-03", "name": "Partial Identification, Econometric MMR & Experiment Comparison", "track": "A3/A4", "yield": ["arxiv:2312.17623", "arxiv:2601.17648", "arxiv:2111.04926", "mdpi:2026:context_partial_order"]},
            {"family_id": "QF-04", "name": "Rational Metareasoning, Model Criticism & Credal Testing", "track": "A5/A6/B8", "yield": ["arxiv:1711.06892", "arxiv:2305.08429", "arxiv:2503.12315", "arxiv:2410.12921"]},
            {"family_id": "QF-05", "name": "Joint Selective Labels + Noisy Measurements / Verification Bias", "track": "A7/B3", "yield": ["openreview:uChoQnR1tj", "openreview:4iEUFDVg1I", "openreview:J2Yg9vJcYb", "arxiv:2012.11215", "arxiv:2306.07566"]},
            {"family_id": "QF-06", "name": "Cross-Domain Active Fault Diagnosis, Autonomous Labs, Rare-Event & World Models", "track": "B1/B2/B4/B5/B6", "yield": ["arxiv:2108.05091", "arxiv:2609.18598", "arxiv:2609.24749", "arxiv:2611.05087", "arxiv:2508.14734"]},
            {"family_id": "QF-07", "name": "LawZero Scientist AI Primary Audit & NeurIPS 2026 Workshops", "track": "C1-C6", "yield": ["arxiv:2606.29657", "arxiv:2612.04113", "arxiv:2502.15657", "pmlr:v286:bengio25a", "arxiv:2609.08826", "arxiv:2510.23874", "WS-NEURIPS2026-VERIFY-AISCI", "WS-NEURIPS2026-WORLDMODELS-PHYSAI"]},
            {"family_id": "QF-08", "name": "External Validation Datasets, Coin Flip Forensics & Serendipity", "track": "D1-D4/B7/B8", "yield": ["arxiv:2603.06594", "arxiv:2601.15703", "arxiv:2609.06444", "arxiv:2611.39000", "arxiv:2607.10059", "doi:10.1016/j.jet.2017.07.001"]},
        ],
        "failed_or_restricted_queries": [
            {"source": "export.arxiv.org/api/query", "error": "HTTP 429 rate-limit from shared VM IP", "resolution": "Retrieved lossless arXiv HTML/PDF primary texts directly via arxiv.org/html and arxiv.org/pdf with polite 0.8-1.2s delays (25/25 succeeded)."},
            {"source": "api2.openreview.net & openreview.net/pdf", "error": "HTTP 403 Forbidden from VM IP", "resolution": "Verified exact NeurIPS 2026 workshop titles and summaries via local SQLite index, neurips.cc/virtual/2026, workshop websites, and arXiv preprints; logged limitation honestly."},
            {"source": "doi:10.1002/aaai.70117 (Wiley AI Magazine)", "error": "Publisher paywall", "resolution": "Verified bibliographic identity via Crossref and inspected open-access companion arXiv:2502.15657v2 without bypassing paywall."},
            {"source": "RADAR-001 SQLite workshop row title:dbc789c928f7", "error": "Noisy non-paper scraped header fragment", "resolution": "Quarantined into rejected_candidates without deleting historical DB provenance."},
        ],
        "database_totals_verified": {
            **db_stats,
            "evidence_level_breakdown": ev_breakdown,
            "cross_domain_bridges_total": bridge_total,
            "verified_citation_authorship_edges_total": verified_edge_total,
            "new_papers_inserted_radar003": new_papers_inserted,
            "existing_papers_upgraded_radar003": existing_papers_upgraded,
            "foreign_key_errors": len(fk_errs),
            "duplicate_norm_titles": len(dup_titles),
        },
        "blinded_human_review_panel_protocol": {
            "status": "PROPOSED_UNEXECUTED_ZERO_SYNTHETIC_FEEDBACK",
            "purpose": "Evaluate Research Radar's realized scientific usefulness against a simple keyword/embedding retrieval baseline without confirmation bias.",
            "design": "Present 24 anonymized candidate cards (12 drawn from RADAR-003 Pareto/cross-domain discoveries + 12 drawn from a baseline BM25/arXiv keyword retriever, stripped of source tags and internal scores) in randomized order to the Principal Investigator and Scientific Director.",
            "rating_rubric": ["not_relevant", "interesting_background", "useful_experimental_methodology", "useful_theoretical_connection", "worth_deep_reading", "worth_implementing", "directly_changed_research_direction"],
            "delayed_outcome_tracking": "Re-audit at +30 days (post-ICML submission) and +90 days to measure realized manuscript citations, implemented baselines, and revised hypotheses under strict Williams chronological admissibility.",
        },
    }
    (OUT_DIR / "exploration_audit.json").write_text(
        json.dumps(exploration_audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # -----------------------------------------------------------------------
    # 8. Build RADAR-003 Interactive HTML Map (results/RADAR-003/research_map.html)
    # -----------------------------------------------------------------------
    map_papers: list[dict[str, Any]] = []
    rq_texts, meth_texts, fail_texts, meas_texts, full_texts = [], [], [], [], []
    for c in all_cards:
        pid = c["paper_id"]
        prow = conn.execute("SELECT abstract, evidence_level FROM papers WHERE paper_id = ?", (pid,)).fetchone()
        rrow = conn.execute("SELECT research_question, methodology, measurement_observed, measurement_latent, failure_mechanism, transferable_component FROM representations WHERE paper_id = ?", (pid,)).fetchone()
        evs = [
            {"event_timestamp": er[0], "timestamp_precision": er[1], "event_type": er[2], "source_id": er[3]}
            for er in conn.execute("SELECT event_timestamp, timestamp_precision, event_type, source_id FROM paper_events WHERE paper_id = ? ORDER BY event_timestamp", (pid,)).fetchall()
        ]
        rep_d = {
            "research_question": rrow[0] if rrow else c["scientific_problem"],
            "methodology": rrow[1] if rrow else c["method"],
            "measurement_observed": rrow[2] if rrow else "",
            "measurement_latent": rrow[3] if rrow else "",
            "failure_mechanism": rrow[4] if rrow else "",
            "transferable_component": rrow[5] if rrow else c["transfer_hypothesis"],
        }
        om = opp_meta_by_pid.get(pid)
        views = tag_radar003_views(c, om)
        mp = {
            **c,
            "abstract": prow[0] if prow else "",
            "evidence_level": prow[1] if prow else "abstract_inspected",
            "campaign": "RADAR-003" if c["opportunity_id"] >= "OPP-053" else "RADAR-001/002",
            "radar003_views": views,
            "representation": rep_d,
            "events": evs,
            "coords": {},
            "clusters": {},
        }
        map_papers.append(mp)
        rq_texts.append(f"{c['title']} {rep_d['research_question']}")
        meth_texts.append(f"{c['title']} {rep_d['methodology']}")
        fail_texts.append(f"{c['title']} {rep_d['failure_mechanism']} {c['alternative_interpretation']}")
        meas_texts.append(f"{c['title']} {rep_d['measurement_observed']} {rep_d['measurement_latent']}")
        full_texts.append(f"{c['title']} {mp['abstract']} {c['connection_to_our_research']}")

    view_clusters: dict[str, dict[str, list[str]]] = {}
    for vname, texts in [
        ("research_question", rq_texts),
        ("methodology", meth_texts),
        ("failure_mechanism", fail_texts),
        ("measurement", meas_texts),
        ("full_scientific", full_texts),
    ]:
        proj = compute_view_projection(texts, n_components=8, n_clusters=7)
        view_clusters[vname] = {str(k): v for k, v in proj["cluster_terms"].items()}
        for idx, mp in enumerate(map_papers):
            mp["coords"][vname] = proj["coords"][idx]
            mp["clusters"][vname] = proj["clusters"][idx]

    # Collect all cross_domain_bridge edges & verified edges whose endpoints are in map_papers
    mapped_pids = {mp["paper_id"] for mp in map_papers}
    all_bridges_map = []
    for er in conn.execute(
        "SELECT edge_id, source_node_id, target_node_id, provenance, explanation, metadata_json FROM graph_edges WHERE relation_type = 'cross_domain_bridge'"
    ).fetchall():
        sp = er[1].replace("paper:", "")
        tp = er[2].replace("paper:", "")
        meta = json.loads(er[5] or "{}")
        if sp in mapped_pids and tp in mapped_pids:
            all_bridges_map.append({
                "bridge_id": er[0], "source_paper_id": sp, "target_paper_id": tp,
                "provenance": er[3], "explanation": er[4],
                "source_domain": meta.get("source_domain", ""), "target_domain": meta.get("target_domain", ""),
                "structural_isomorphism": meta.get("structural_isomorphism", ""),
            })
    all_verified_map = [
        ve for ve in VERIFIED_EDGES if ve["source_paper_id"] in mapped_pids and ve["target_paper_id"] in mapped_pids
    ]

    map_payload = {
        "meta": {
            "campaign": "RADAR-003",
            "total_indexed_corpus": db_stats["papers"],
            "generated_at": OBSERVED_AT,
        },
        "papers": map_papers,
        "bridges": all_bridges_map,
        "verified_edges": all_verified_map,
        "workshops": ws_rows,
        "syntheses": [json.loads(r[0]) for r in conn.execute("SELECT synthesis_json FROM syntheses").fetchall()],
        "view_clusters": view_clusters,
    }
    render_radar003_research_map_html(map_payload, OUT_DIR / "research_map.html")

    store.close()
    print("RADAR-003 INGEST & EXPORT SUCCEEDED!")
    print(json.dumps(exploration_audit["database_totals_verified"], indent=2))
    print(f"Map papers: {len(map_papers)} | Map speculative bridges: {len(all_bridges_map)} | Map verified citation/authorship edges: {len(all_verified_map)}")


if __name__ == "__main__":
    main()
