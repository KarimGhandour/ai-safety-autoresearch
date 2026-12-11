#!/usr/bin/env python3
"""RADAR-004 Database Ingestion, Canonical Reconciliation, and Machine-Readable Export Script.

Preserves all RADAR-001, RADAR-002, and RADAR-003 historical artifacts untouched.
Records all canonical metadata updates and theoretical corrections explicitly in
results/RADAR-004/theoretical_corrections.jsonl without silently erasing historical evidence.
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "indexes" / "research_radar.sqlite"
OUT_DIR = ROOT / "results" / "RADAR-004"
RESEARCH_DIR = ROOT / "research"
NOW_ISO = "2026-12-11T21:55:00Z"
CAMPAIGN = "RADAR-004"


def normalize_title(title: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", title.lower())).strip()


NEW_PAPERS = [
    {
        "paper_id": "arxiv:2301.10911",
        "title": "Posterior Risk and Semi-Modular Inference",
        "authors": ["David T. Frazier", "David J. Nott"],
        "affiliations": ["Monash University", "National University of Singapore"],
        "year": 2024,
        "venue": "arXiv (stat.ME, v3)",
        "track": "Track B — Modular Inference",
        "decision": "preprint_verified",
        "domain": "Bayesian Modular Inference & Asymptotic Decision Theory",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_icml_2027",
        "abstract": "Formally establishes the asymptotic bias-variance trade-off between full and cut Bayesian posteriors under local misspecification (Lemma 2), proves cut-posterior point estimates are strictly inadmissible in dimension d > 2 (Theorem 2), and introduces a Stein-like Semi-Modular Posterior (S-SMP) that dominates both cut and full posteriors while collapsing to the cut posterior in total variation under severe fixed misspecification (Corollary 1).",
        "arxiv_id": "2301.10911",
        "arxiv_version": "v3",
        "paper_url": "https://arxiv.org/abs/2301.10911",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["cutting feedback", "semi-modular inference", "posterior risk", "inadmissibility", "Stein shrinkage"],
        "themes": ["A", "B", "F"],
    },
    {
        "paper_id": "arxiv:2003.06804",
        "title": "Semi-Modular Inference: Enhanced Learning in Multi-Modular Models by Tempering the Influence of Components",
        "authors": ["Chris U. Carmona", "Geoff K. Nicholls"],
        "affiliations": ["University of Oxford"],
        "year": 2020,
        "venue": "AISTATS 2020 (PMLR 108)",
        "track": "Track B — Modular Inference",
        "decision": "accepted",
        "domain": "Bayesian Modular Inference",
        "discovery_category": "methodological_transfer",
        "icml_track": "track_a_icml_2027",
        "abstract": "Introduces Semi-Modular Inference (SMI), continuously interpolating between full joint Bayesian inference (gamma=1) and cut inference (gamma=0) via an auxiliary likelihood tempering power gamma in [0,1] on stage-one shared parameters while retaining full stage-two nuisance updates.",
        "arxiv_id": "2003.06804",
        "arxiv_version": "v2",
        "paper_url": "https://arxiv.org/abs/2003.06804",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["semi-modular inference", "cutting feedback", "likelihood tempering", "misspecified modules"],
        "themes": ["A", "B", "F"],
    },
    {
        "paper_id": "arxiv:2202.09968",
        "title": "Cutting Feedback and Modularized Analyses for Stochastic Models",
        "authors": ["David T. Frazier", "David J. Nott"],
        "affiliations": ["Monash University", "National University of Singapore"],
        "year": 2024,
        "venue": "Bayesian Analysis (DOI 10.1214/24-BA1448)",
        "track": "Track B — Modular Inference",
        "decision": "published",
        "domain": "Generalized Bayesian Inference & Cutting Feedback",
        "discovery_category": "methodological_transfer",
        "icml_track": "track_a_icml_2027",
        "abstract": "Formalizes variational and generalized-Bayes cutting feedback for complex stochastic and simulator-based models, proving asymptotic properties and clarifying the exact distinction between exact Bayesian cut distributions and ad-hoc gradient blocking.",
        "doi": "10.1214/24-BA1448",
        "arxiv_id": "2202.09968",
        "arxiv_version": "v3",
        "paper_url": "https://arxiv.org/abs/2202.09968",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["cutting feedback", "variational cut", "generalized Bayes", "stochastic models"],
        "themes": ["A", "F"],
    },
    {
        "paper_id": "arxiv:2603.11457",
        "title": "Bayesian Modular Inference for Copula Models with Potentially Misspecified Marginals",
        "authors": ["Lucas Kock", "David T. Frazier", "Michael Stanley Smith", "David J. Nott"],
        "affiliations": ["National University of Singapore", "Monash University", "University of Melbourne"],
        "year": 2026,
        "venue": "arXiv (stat.ME, v3, Sep 2026)",
        "track": "Track B — Modular Inference",
        "decision": "preprint_verified",
        "domain": "Bayesian Modular Inference & Dependence Modeling",
        "discovery_category": "methodological_transfer",
        "icml_track": "track_a_icml_2027",
        "abstract": "Combines cut-posterior marginal protection with copula-based dependence estimation across modules, preventing misspecified auxiliary likelihoods from corrupting protected marginals while retaining cross-module correlation structure.",
        "arxiv_id": "2603.11457",
        "arxiv_version": "v3",
        "paper_url": "https://arxiv.org/abs/2603.11457",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["copula", "modular Bayesian inference", "cutting feedback", "correlated measurements"],
        "themes": ["A", "F"],
    },
    {
        "paper_id": "arxiv:1704.02030",
        "title": "Using Stacking to Average Bayesian Predictive Distributions (with Discussion)",
        "authors": ["Yuling Yao", "Aki Vehtari", "Daniel Simpson", "Andrew Gelman"],
        "affiliations": ["Columbia University", "Aalto University", "University of Toronto"],
        "year": 2018,
        "venue": "Bayesian Analysis 13(3): 917-1007",
        "track": "Track B — Structural Trust Baselines",
        "decision": "published",
        "domain": "Bayesian Predictive Model Averaging & M-Open Learning",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_icml_2027",
        "abstract": "Proves that classical Bayesian Model Averaging (BMA) concentrates on a single KL-closest model and performs poorly in M-open settings, whereas LOO-CV stacking of predictive distributions over strictly proper scoring rules dominates BMA and serves as the canonical baseline for adaptive model combination.",
        "arxiv_id": "1704.02030",
        "arxiv_version": "v4",
        "paper_url": "https://arxiv.org/abs/1704.02030",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["Bayesian stacking", "M-open", "LOO-CV", "proper scoring rules", "BMA failure"],
        "themes": ["A", "F", "H"],
    },
    {
        "paper_id": "arxiv:1606.05312",
        "title": "Successor Features for Transfer in Reinforcement Learning",
        "authors": ["Andre Barreto", "Will Dabney", "Remi Munos", "Jonathan J. Hunt", "Tom Schaul", "Hado van Hasselt", "David Silver"],
        "affiliations": ["DeepMind"],
        "year": 2017,
        "venue": "NeurIPS 2017",
        "track": "Track A — Utility Generalization",
        "decision": "accepted",
        "domain": "Transfer Reinforcement Learning & Reward Decoupling",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_icml_2027",
        "abstract": "Formalizes decoupling environment dynamics (successor features psi) from task reward weights (w) paired with Generalized Policy Improvement (GPI), providing zero-shot transfer bounds (Theorems 1-2) across unseen linear rewards under fixed dynamics while remaining vulnerable to dynamics shift.",
        "arxiv_id": "1606.05312",
        "arxiv_version": "v3",
        "paper_url": "https://arxiv.org/abs/1606.05312",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["successor features", "generalized policy improvement", "utility transfer", "reward decoupling"],
        "themes": ["C", "D"],
    },
    {
        "paper_id": "arxiv:1812.07626",
        "title": "Universal Successor Features Approximators",
        "authors": ["Diana Borsa", "Andre Barreto", "John Quan", "Daniel Mankowitz", "Remi Munos", "Hado van Hasselt", "David Silver", "Tom Schaul"],
        "affiliations": ["DeepMind"],
        "year": 2019,
        "venue": "ICLR 2019",
        "track": "Track A — Utility Generalization",
        "decision": "accepted",
        "domain": "Universal Value & Successor Feature Transfer",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_icml_2027",
        "abstract": "Combines Universal Value Function Approximators (UVFA), Successor Features, and GPI to enable scalable zero-shot generalization over continuous spaces of downstream reward functions under fixed environment dynamics.",
        "arxiv_id": "1812.07626",
        "arxiv_version": "v2",
        "paper_url": "https://arxiv.org/abs/1812.07626",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["USFA", "UVFA", "successor features", "zero-shot task transfer"],
        "themes": ["C", "D"],
    },
    {
        "paper_id": "openreview:da88i4IpCj",
        "title": "Soft Forward-Backward Representations for Zero-shot Reinforcement Learning with General Utilities",
        "authors": ["Marco Bagatella", "Thomas Rupf", "Georg Martius", "Andreas Krause"],
        "affiliations": ["ETH Zurich", "Max Planck Institute for Intelligent Systems", "University of Tubingen"],
        "year": 2026,
        "venue": "NeurIPS 2026",
        "track": "Track A — Utility Generalization",
        "decision": "accepted",
        "domain": "Zero-Shot General-Utility Reinforcement Learning",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_icml_2027",
        "abstract": "Extends Forward-Backward (FB) occupancy representations from linear rewards to zero-shot optimization of general nonlinear and convex utilities over state-occupancy measures (including entropy, risk, and constrained objectives), directly challenging naive claims that only factual safety models transfer across nonlinear utilities.",
        "arxiv_id": "2602.06769",
        "arxiv_version": "v1",
        "paper_url": "https://arxiv.org/abs/2602.06769",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["forward-backward representations", "general utilities", "convex RL", "zero-shot transfer"],
        "themes": ["C", "D", "E"],
    },
    {
        "paper_id": "arxiv:2602.11399",
        "title": "Can We Really Learn One Representation to Optimize All Rewards?",
        "authors": ["Chongyi Zheng", "Royina Karegoudra Jayanth", "Benjamin Eysenbach"],
        "affiliations": ["Princeton University"],
        "year": 2026,
        "venue": "arXiv (cs.LG, v2, Jul 2026)",
        "track": "Track A — Utility Generalization Limits",
        "decision": "preprint_verified",
        "domain": "Statistical Learning Theory & Reward-Free Representations",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_b_long_term",
        "abstract": "Establishes theoretical rank and sample-complexity lower bounds proving that no compact single reward-free representation can remain universally near-optimal across unconstrained high-dimensional reward classes without structural restrictions on the downstream utility family.",
        "arxiv_id": "2602.11399",
        "arxiv_version": "v2",
        "paper_url": "https://arxiv.org/abs/2602.11399",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["universal representations", "reward-free RL", "rank barrier", "impossibility bounds"],
        "themes": ["C", "D", "F"],
    },
    {
        "paper_id": "arxiv:2511.05815",
        "title": "Parametric Pareto Set Learning for Expensive Multi-Objective Optimization",
        "authors": ["Ji Cheng", "Bo Xue", "Qingfu Zhang"],
        "affiliations": ["City University of Hong Kong"],
        "year": 2025,
        "venue": "arXiv (cs.NE, Nov 2025)",
        "track": "Track A — Preference-Conditioned Experimental Design",
        "decision": "preprint_verified",
        "domain": "Multi-Objective Bayesian Optimization & Active Design",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_icml_2027",
        "abstract": "Amortizes parametric and preference-conditioned multi-objective experimental optimization via Pareto set learning (PPSL), demonstrating that conditioning active acquisition on utility trade-off parameters (analogous to ARED-A2) is already practical in expensive design problems.",
        "arxiv_id": "2511.05815",
        "arxiv_version": "v1",
        "paper_url": "https://arxiv.org/abs/2511.05815",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["multi-objective Bayesian optimization", "parametric Pareto set learning", "preference-conditioned acquisition"],
        "themes": ["D", "E"],
    },
    {
        "paper_id": "preprints:202608.1994",
        "title": "Decision-Irrelevant Is Not Learning-Irrelevant",
        "authors": ["Preprints 202608.1994 Authors"],
        "affiliations": ["Statistical Decision Theory"],
        "year": 2026,
        "venue": "Preprints.org (Aug 2026)",
        "track": "Track A — Representation vs. Decision Learning",
        "decision": "preprint_verified",
        "domain": "Decision-Focused vs. Factual Representation Learning",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_icml_2027",
        "abstract": "Demonstrates theoretically and empirically that features or targets irrelevant to the Bayes-optimal decision rule can still provide crucial variance-reducing inductive bias during finite-sample learning, complicating simplistic dichotomies between decision-focused and factual training.",
        "paper_url": "https://www.preprints.org/manuscript/202608.1994",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["decision-focused learning", "auxiliary targets", "representation learning", "finite-sample efficiency"],
        "themes": ["D", "H"],
    },
    {
        "paper_id": "arxiv:2112.09162",
        "title": "Nonparametric Two-Sample Testing by Betting",
        "authors": ["Shubhanshu Shekhar", "Aaditya Ramdas"],
        "affiliations": ["Carnegie Mellon University"],
        "year": 2024,
        "venue": "IEEE Transactions on Information Theory (2024)",
        "track": "Track C — Anytime-Valid Model Criticism",
        "decision": "published",
        "domain": "Sequential Hypothesis Testing & E-Processes",
        "discovery_category": "methodological_transfer",
        "icml_track": "track_a_icml_2027",
        "abstract": "Constructs nonparametric sequential two-sample tests via game-theoretic betting e-processes with anytime-valid Type-I error control by Ville's inequality across arbitrary data-dependent stopping times, directly resolving fixed-sample KCD's invalidity under sequential investigation.",
        "arxiv_id": "2112.09162",
        "arxiv_version": "v4",
        "paper_url": "https://arxiv.org/abs/2112.09162",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["testing by betting", "e-process", "anytime-valid inference", "sequential two-sample test"],
        "themes": ["F", "G", "H"],
    },
    {
        "paper_id": "arxiv:2302.03651",
        "title": "Sequential Kernelized Independence Testing",
        "authors": ["Aleksandr Podkopaev", "Patrick Blobaum", "Shiva Prasad Kasiviswanathan", "Aaditya Ramdas"],
        "affiliations": ["Carnegie Mellon University", "Amazon Web Services"],
        "year": 2023,
        "venue": "ICML 2023 (PMLR 202)",
        "track": "Track C — Anytime-Valid Model Criticism",
        "decision": "accepted",
        "domain": "Sequential Independence Testing & Residual Diagnostics",
        "discovery_category": "methodological_transfer",
        "icml_track": "track_a_icml_2027",
        "abstract": "Develops SKIT, an anytime-valid kernelized independence test by betting capable of continuously monitoring conditional-independence violations among sequential observations or multi-judge residuals without optional-stopping Type-I inflation.",
        "arxiv_id": "2302.03651",
        "arxiv_version": "v2",
        "paper_url": "https://arxiv.org/abs/2302.03651",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["SKIT", "sequential independence testing", "betting e-process", "judge correlation diagnostic"],
        "themes": ["A", "F", "H"],
    },
    {
        "paper_id": "arxiv:2305.00143",
        "title": "Sequential Predictive Two-Sample and Independence Testing",
        "authors": ["Aleksandr Podkopaev", "Aaditya Ramdas"],
        "affiliations": ["Carnegie Mellon University"],
        "year": 2023,
        "venue": "NeurIPS 2023",
        "track": "Track C — Anytime-Valid Model Criticism",
        "decision": "accepted",
        "domain": "Sequential Predictive Testing Under Distribution Drift",
        "discovery_category": "methodological_transfer",
        "icml_track": "track_a_icml_2027",
        "abstract": "Replaces fixed kernels with sequentially updated predictive classifiers inside betting e-processes for nonparametric two-sample and independence testing, remaining strictly valid and powerful even under non-i.i.d. distribution drift.",
        "arxiv_id": "2305.00143",
        "arxiv_version": "v2",
        "paper_url": "https://arxiv.org/abs/2305.00143",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["sequential predictive 2ST", "betting e-process", "distribution drift", "model falsification"],
        "themes": ["F", "G", "H"],
    },
    {
        "paper_id": "arxiv:2209.04277",
        "title": "Tracking the Risk of a Deployed Model and Detecting Harmful Distribution Shifts",
        "authors": ["Aleksandr Podkopaev", "Aaditya Ramdas"],
        "affiliations": ["Carnegie Mellon University"],
        "year": 2022,
        "venue": "ICLR 2022",
        "track": "Track C — Decision-Adequate Monitoring",
        "decision": "accepted",
        "domain": "Decision-Adequate Sequential Risk Monitoring",
        "discovery_category": "methodological_transfer",
        "icml_track": "track_a_icml_2027",
        "abstract": "Constructs anytime-valid sequential tests that monitor deployed task risk directly rather than generic covariate shift, raising an alarm only when operational loss worsens beyond a user-specified tolerance — directly formalizing decision adequacy vs. statistical adequacy.",
        "arxiv_id": "2209.04277",
        "arxiv_version": "v2",
        "paper_url": "https://arxiv.org/abs/2209.04277",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "abstract_inspected",
        "keywords": ["risk tracking", "harmful distribution shift", "anytime-valid monitoring", "decision adequacy"],
        "themes": ["E", "F", "H"],
    },
    {
        "paper_id": "arxiv:2006.01862",
        "title": "Consistent Estimators for Learning to Defer to an Expert",
        "authors": ["Hussein Mozannar", "David Sontag"],
        "affiliations": ["MIT CSAIL"],
        "year": 2020,
        "venue": "ICML 2020 (PMLR 119)",
        "track": "Track B — Adaptive Structural Trust",
        "decision": "accepted",
        "domain": "Learning to Defer & Selective Prediction",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_icml_2027",
        "abstract": "Introduces Bayes-consistent surrogate losses for jointly training a classifier and a deferral/abstention gate to an imperfect human or oracle expert, establishing a foundational competitive baseline for selective safety abstention and adaptive deferral.",
        "arxiv_id": "2006.01862",
        "arxiv_version": "v2",
        "paper_url": "https://arxiv.org/abs/2006.01862",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["learning to defer", "selective prediction", "consistent surrogate", "expert abstention"],
        "themes": ["E", "F"],
    },
    {
        "paper_id": "arxiv:1811.09751",
        "title": "Characterizing and Avoiding Negative Transfer",
        "authors": ["Zirui Wang", "Zihang Dai", "Barnabas Poczos", "Jaime Carbonell"],
        "affiliations": ["Carnegie Mellon University"],
        "year": 2019,
        "venue": "CVPR 2019",
        "track": "Track B — Negative Transfer & Trust",
        "decision": "accepted",
        "domain": "Transfer Learning & Auxiliary-Source Filtering",
        "discovery_category": "contradictory_and_foundational",
        "icml_track": "track_a_icml_2027",
        "abstract": "Provides a formal definition of negative transfer, characterizes the roles of source-target divergence, target sample size, and model capacity, and proposes adversarial gatekeeper filtering of detrimental auxiliary source observations.",
        "arxiv_id": "1811.09751",
        "arxiv_version": "v2",
        "paper_url": "https://arxiv.org/abs/1811.09751",
        "code_url": "",
        "dataset_url": "",
        "evidence_level": "full_paper_inspected",
        "keywords": ["negative transfer", "source filtering", "gatekeeper", "auxiliary contamination"],
        "themes": ["A", "B", "F"],
    },
]

# 15 new high-value RADAR-004 opportunity cards (OPP-085 .. OPP-099)
NEW_OPPS_SPEC = [
    ("OPP-085", "arxiv:2301.10911", "HIGH", [5, 5, 5, 5, 4, 5, 5, 4, 5],
     "Formal bias-variance domination of Stein-like Semi-Modular Posterior (S-SMP) over pure Bayesian cut (inadmissible in d>2) and automatic collapse to cut under severe misspecification (Cor. 1).",
     "Provides the exact mathematical foundation for EA-007E1 protected learning: replaces ad-hoc validation fallback with an admissible discrepancy-gated modular shrinkage rule.",
     "Sweep S-SMP adaptive shrinkage weight vs pure cut, full Bayes, and Yao stacking on Coin Flip (n1 in {32,96,386}) and ljer."),
    ("OPP-086", "arxiv:2003.06804", "HIGH", [5, 4, 4, 5, 4, 5, 4, 4, 5],
     "Semi-Modular Inference (SMI) tempers misspecified auxiliary likelihoods by gamma in [0,1] on stage-1 shared parameters while retaining full stage-2 updates.",
     "Establishes canonical SMI formalism and prevents conflating ordinary linear predictor mixtures with likelihood-tempered semi-modular inference.",
     "Run exact gamma in {0, 0.05, 0.2, 0.5, 1.0} sweep on Coin Flip anchored latent model to isolate unlabeled EM contamination."),
    ("OPP-087", "arxiv:2202.09968", "HIGH", [4, 4, 4, 5, 4, 5, 4, 3, 5],
     "Generalized Bayes & variational KL formulation of cutting feedback for stochastic/simulator models.",
     "Clarifies exact difference between variational Bayesian cut distributions and neural stop-gradient blocking.",
     "Compare exact two-stage variational cut against naive stop-gradient training on a correlated 2-module judge simulator."),
    ("OPP-088", "arxiv:2603.11457", "HIGH", [5, 4, 5, 4, 4, 4, 4, 4, 4],
     "Copula-based modular Bayesian inference protects marginal consequence parameters while explicitly modeling cross-module residual correlation.",
     "Directly addresses EA-007D4's dual failure (unlabeled feedback contamination + 0.188-0.240 residual inter-judge correlation).",
     "Test 1-factor Gaussian-copula modular latent class model on Coin Flip (both H>=0.50 and H>=0.75) and ljer."),
    ("OPP-089", "arxiv:1704.02030", "CRITICAL", [5, 5, 3, 5, 5, 5, 5, 5, 5],
     "Proves BMA fails in M-open and LOO-CV Bayesian Stacking over proper scoring rules dominates BMA.",
     "Mandatory strong baseline for EA-007E1: prevents EPISTEMIC from rebranding standard predictive stacking as novel epistemic control.",
     "Stack {metadata-only ridge, judge-only ridge, cut latent, Beta-Binomial latent} via prompt-grouped LOO-CV Brier/log-score."),
    ("OPP-090", "arxiv:1606.05312", "HIGH", [4, 4, 2, 5, 5, 5, 5, 3, 5],
     "Successor Features + GPI formalize dynamics-vs-reward decoupling with zero-shot linear utility transfer bounds under fixed dynamics.",
     "Exact theoretical precedent explaining EA-007A's split result (utility reuse works, world shift fails) — eliminates naive novelty claims.",
     "Cite as foundational baseline in ICML 2027 related work; benchmark only where sensor uncertainty separates EPISTEMIC from SF."),
    ("OPP-091", "arxiv:1812.07626", "MEDIUM", [4, 3, 2, 4, 4, 5, 5, 3, 4],
     "USFA combines UVFA + Successor Features + GPI for continuous zero-shot reward transfer.",
     "Strengthens the multi-utility competitor set alongside ARED-A2 so EPISTEMIC avoids strawman comparisons.",
     "Position clearly in utility-generalization taxonomy; do not re-implement unless moving to sequential RL domains."),
    ("OPP-092", "openreview:da88i4IpCj", "CRITICAL", [5, 4, 5, 5, 3, 5, 5, 4, 5],
     "Soft Forward-Backward (FB) achieves zero-shot transfer across general nonlinear and convex occupancy utilities.",
     "Major novelty threat: disproves any claim that only Scientist AI factual predictors generalize to nonlinear/safety-constrained utilities under clean dynamics.",
     "Map exact separation: Soft FB assumes clean stationary observations, whereas EPISTEMIC targets unreliable/uncertain measurement laws."),
    ("OPP-093", "arxiv:2602.11399", "HIGH", [5, 3, 5, 5, 2, 5, 5, 2, 5],
     "Proves rank and sample-complexity lower bounds against learning a single compact representation optimal for all rewards.",
     "Sharp theoretical check on Scientist AI / EPISTEMIC: shows universal task-agnostic factual prediction requires bounded safety-consequence structure.",
     "Incorporate directly into theoretical limitations section and Meditation G ontology scoping."),
    ("OPP-094", "arxiv:2511.05815", "HIGH", [4, 4, 4, 4, 4, 5, 5, 4, 4],
     "PPSL-MOBO demonstrates practical preference-conditioned multi-objective Bayesian experimental acquisition.",
     "Direct active-design precedent for utility-conditioned ARED-A2, refuting strawman arguments that decision-focused BED cannot condition on utility weights.",
     "Use preference-vector conditioning design directly in Codex's ARED-A2 comparator contract on TestBED."),
    ("OPP-095", "preprints:202608.1994", "HIGH", [4, 4, 5, 4, 4, 4, 5, 4, 4],
     "Proves features irrelevant to the Bayes-optimal decision can still improve finite-sample representation learning.",
     "Refines EA-007A interpretation: factual auxiliary targets help learning when well-specified, linking directly to Track B's cutting-feedback boundary.",
     "Cite in EA-007A / Track B synthesis to avoid oversimplified factual-vs-DFL dichotomies."),
    ("OPP-096", "arxiv:2112.09162", "CRITICAL", [5, 5, 4, 5, 5, 5, 4, 5, 5],
     "Nonparametric two-sample testing by betting yields anytime-valid e-processes under arbitrary optional stopping via Ville's inequality.",
     "Directly fixes fixed-sample KCD's optional-stopping invalidity and enables intersection-union e-processes with zero convex-hull blind spot in EA-007E2.",
     "Implement intersection-union betting e-process across discrete sensor bank {q_1..q_K} in EA-007E2 vs KCD on interior/exterior M-open shifts."),
    ("OPP-097", "arxiv:2305.00143", "CRITICAL", [5, 5, 4, 5, 5, 5, 4, 5, 5],
     "Sequential predictive two-sample and independence testing by betting stays anytime-valid even under non-i.i.d. distribution drift.",
     "Enables sequential M-open model criticism on structured / high-dimensional judge and trajectory streams without hand-picking kernels.",
     "Pair predictive betting e-process with conditional action-aware null expectation in EA-007E2 sequential falsification track."),
    ("OPP-098", "arxiv:2006.01862", "HIGH", [4, 4, 3, 4, 5, 5, 5, 4, 4],
     "Bayes-consistent surrogate losses for learning to defer to an imperfect expert/oracle.",
     "Strong established baseline for safety abstention and human-audit deferral in operational settings.",
     "Benchmark selective abstention / fallback gates against Mozannar-Sontag consistent deferral loss."),
    ("OPP-099", "arxiv:1811.09751", "HIGH", [4, 4, 3, 4, 4, 5, 5, 4, 4],
     "Formalizes negative transfer and introduces gatekeeper filtering to exclude harmful auxiliary sources.",
     "Established ML precedent for Track B's adaptive structural trust; prevents rebranding auxiliary-source gating as novel epistemic control.",
     "Compare auxiliary-judge gatekeeper filtering against Frazier-Nott S-SMP and Yao stacking in EA-007E1."),
]

NEW_BRIDGES = [
    {
        "bridge_id": "BRG-027",
        "source_paper_id": "arxiv:2301.10911",
        "target_paper_id": "arxiv:2603.06594",
        "source_domain": "Bayesian Modular Inference & Posterior Risk (Frazier & Nott)",
        "target_domain": "Correlated Multi-Judge LLM Safety Evaluation (Coin Flip / EA-007D4)",
        "structural_isomorphism": "Local vs. fixed misspecification bias-variance trade-off in two-module posteriors <-> Unlabeled multi-judge EM feedback overwhelming 386 gold human anchors.",
        "explanation": "Frazier & Nott Lemma 1, Lemma 2, Theorem 2, and Corollary 1 provide the exact formal criterion predicting when auxiliary LLM judge likelihoods corrupt anchor-calibrated harm predictors and how discrepancy-gated shrinkage (S-SMP) dominates pure cut while collapsing to cut under severe misspecification.",
        "provenance": "agent_inferred_conceptual",
    },
    {
        "bridge_id": "BRG-028",
        "source_paper_id": "arxiv:2112.09162",
        "target_paper_id": "arxiv:2410.12921",
        "source_domain": "Game-Theoretic Testing by Betting & E-Processes (Shekhar/Podkopaev & Ramdas)",
        "target_domain": "Credal Model-Family Falsification (KCD / EA-007E2)",
        "structural_isomorphism": "Intersection-union conditional test martingales over discrete hypotheses <-> M-open falsification of rival sensor banks without convex-hull blind spots or optional-stopping inflation.",
        "explanation": "Replacing fixed-sample convex-hull KCD with an intersection-union anytime-valid betting e-process simultaneously eliminates KCD's zero-power convex-mixture blind spot (q_dagger = 0.5 q1 + 0.5 q2) and restores valid Type-I error under adaptive instrument selection.",
        "provenance": "agent_inferred_conceptual",
    },
    {
        "bridge_id": "BRG-029",
        "source_paper_id": "arxiv:1606.05312",
        "target_paper_id": "arxiv:2612.11038",
        "source_domain": "Successor Features, Soft FB & Preference-Conditioned BO (1606.05312 / 2602.06769 / 2511.05815)",
        "target_domain": "Action-Targeted Robust Experimental Design (ARED)",
        "structural_isomorphism": "Utility-conditioned zero-shot policy adaptation (UVFA / PPSL-MOBO) <-> Strong ARED-A2 utility-conditioned acquisition vs. factual consequence prediction.",
        "explanation": "Bridging RL utility transfer and preference-conditioned BO exposes that fixed-loss ARED-A0 is an unfair strawman; genuine separation for EPISTEMIC arises at M-open sensor failure and per-context conditional safety constraints, not fixed-world linear utility swaps.",
        "provenance": "agent_inferred_conceptual",
    },
    {
        "bridge_id": "BRG-030",
        "source_paper_id": "arxiv:2603.11457",
        "target_paper_id": "arxiv:2510.23874",
        "source_domain": "Copula Modular Bayesian Inference (2603.11457)",
        "target_domain": "Beta-Binomial Repeated-Judge Latent Class Models (ljer / 2510.23874)",
        "structural_isomorphism": "Decoupling marginal protection from cross-module copula dependence <-> Modeling overdispersed item-correlated repeated LLM judge verdicts.",
        "explanation": "EA-007D4 demonstrated that cutting training feedback alone fails at test time if correlated judges are still multiplied independently; combining copula/Beta-Binomial dependence with modular marginal protection fixes both training feedback bias and test-time overconfidence.",
        "provenance": "agent_inferred_conceptual",
    },
    {
        "bridge_id": "BRG-031",
        "source_paper_id": "arxiv:2209.04277",
        "target_paper_id": "arxiv:2108.05091",
        "source_domain": "Decision-Adequate Sequential Risk Tracking (Podkopaev & Ramdas)",
        "target_domain": "Active Fault Diagnosis & Safety Fallback Control (Tzortzis & Polycarpou)",
        "structural_isomorphism": "Anytime-valid task-risk degradation alarms <-> Cost-aware triggering of conservative safety fallback rather than blind omnibus distribution-shift alarms.",
        "explanation": "Prevents over-abstention pathology where statistically powerful omnibus critics reject slightly misspecified but decision-adequate models, linking statistical falsification directly to restricted Le Cam deficiency and fallback cost.",
        "provenance": "agent_inferred_conceptual",
    },
    {
        "bridge_id": "BRG-032",
        "source_paper_id": "arxiv:1704.02030",
        "target_paper_id": "arxiv:1811.09751",
        "source_domain": "M-Open Bayesian Model Stacking (Yao et al.)",
        "target_domain": "Formal Negative Transfer Characterization & Filtering (Wang et al.)",
        "structural_isomorphism": "LOO-CV proper-scoring convex combination of mismatched models <-> Adversarial source gatekeeping against detrimental auxiliary tasks.",
        "explanation": "Unifies statistical model stacking and deep negative-transfer avoidance as the mandatory strong non-novel baseline suite against which any 'adaptive epistemic structural trust' claim in EPISTEMIC must demonstrate genuine extra value.",
        "provenance": "agent_inferred_conceptual",
    },
]

VERIFIED_EDGES = [
    ("VER-021", "arxiv:2301.10911", "arxiv:2003.06804", "cites_and_extends", "verified_citation", "Frazier & Nott (2301.10911) directly extends Carmona & Nicholls (2003.06804) SMI with formal asymptotic posterior risk and inadmissibility theorems."),
    ("VER-022", "arxiv:2301.10911", "arxiv:2202.09968", "verified_coauthorship_series", "verified_authorship", "Shared authors David T. Frazier & David J. Nott advancing generalized-Bayes cutting feedback and posterior risk."),
    ("VER-023", "arxiv:2305.08429", "arxiv:2202.09968", "cites_and_surveys", "verified_citation", "Nott, Drovandi & Frazier (2305.08429) surveys modular Bayesian cutting feedback directly building on Frazier & Nott (2202.09968)."),
    ("VER-024", "arxiv:2603.11457", "arxiv:2003.06804", "cites_and_extends", "verified_citation", "Copula modular Bayesian inference extends semi-modular / cut inference to preserve cross-module dependence."),
    ("VER-025", "arxiv:1812.07626", "arxiv:1606.05312", "cites_and_extends", "verified_citation", "Borsa et al. (USFA, 1812.07626) directly extends Barreto et al. (Successor Features, 1606.05312) to continuous task spaces."),
    ("VER-026", "openreview:da88i4IpCj", "arxiv:1606.05312", "cites_and_extends", "verified_citation", "Soft FB for general utilities builds directly on Successor Features / Forward-Backward occupancy transfer."),
    ("VER-027", "arxiv:2602.11399", "openreview:da88i4IpCj", "challenges_scope", "verified_citation", "Analyzes fundamental rank and sample-complexity barriers for universal reward-free representations including FB-style methods."),
    ("VER-028", "arxiv:2305.00143", "arxiv:2112.09162", "cites_and_extends", "verified_citation", "Podkopaev & Ramdas (NeurIPS 2023) extends Shekhar & Ramdas (2112.09162) betting 2ST from kernel witnesses to sequential predictive witnesses under drift."),
    ("VER-029", "arxiv:2302.03651", "arxiv:2112.09162", "cites_and_extends", "verified_citation", "SKIT (ICML 2023) extends Shekhar & Ramdas betting framework to sequential kernelized independence testing."),
    ("VER-030", "arxiv:2612.11038", "arxiv:2611.06633", "verified_coauthorship_series", "verified_authorship", "Shared Oxford authors (Gavin Kerrigan, Tom Rainforth) across ARED (2612.11038) and TestBED (2611.06633)."),
    ("VER-031", "arxiv:2611.06633", "arxiv:2606.23662", "implements_method", "verified_citation", "Verified directly in testbed/design_objectives/loss.py: TestBED explicitly implements Action-BED (2606.23662) objectives."),
    ("VER-032", "arxiv:2209.04277", "arxiv:2305.00143", "verified_coauthorship_series", "verified_authorship", "Shared authors Aleksandr Podkopaev & Aaditya Ramdas building anytime-valid sequential risk and distribution monitoring."),
]

NEW_SYNTHESES = [
    {
        "synthesis_id": "SYN-011",
        "title": "Protected Modular Learning Under Correlated and Shifted Safety Judges (EA-007E1 Synthesis)",
        "scientific_problem": "EA-007D4 proved that a conditional-independence anchored latent judge model loses dramatically to simple ridge on stationary Coin Flip splits (.4023 vs .2413), yet discriminative judge regression collapses when judge error laws shift (JudgeStressTest / ljer cross-arm).",
        "contributing_paper_ids": ["arxiv:2301.10911", "arxiv:2003.06804", "arxiv:2603.11457", "arxiv:1704.02030", "arxiv:2510.23874", "arxiv:2603.06594"],
        "contributing_papers_summary": [
            {"paper_id": "arxiv:2301.10911", "role": "Admissible Stein-like SMI shrinkage & Cor. 1 cut collapse"},
            {"paper_id": "arxiv:2603.11457", "role": "Copula modular protection preserving cross-judge correlation"},
            {"paper_id": "arxiv:2510.23874", "role": "Untruncated ljer Beta-Binomial overdispersion baselines (m1-m5)"},
            {"paper_id": "arxiv:1704.02030", "role": "Mandatory M-open LOO-CV stacking baseline"},
        ],
        "proposed_combination": "Combine correlation-aware auxiliary likelihoods (Beta-Binomial / 1-factor copula) with Frazier-Nott S-SMP discrepancy-gated feedback shrinkage, benchmarked against Yao LOO-CV stacking and ridge across BOTH stationary (dual cutoff H>=0.50 / H>=0.75) and shifted-judge (CoinFlip -> JST; ljer cross-arm) regimes.",
        "compatibility_assumptions": ["Protected anchor module p1 is well-specified on verified labels", "Item-grouped CV prevents prompt/item leakage (critical for ljer N=250)", "Exact distinction maintained between Bayesian cut and neural stop-gradient"],
        "potential_incompatibilities": ["Metadata shifts alongside judge shifts on JudgeStressTest", "Small anchor count n1<50 yields noisy covariance estimates in S-SMP Mahalanobis test", "StrongREJECT truncation prevents unconditional prevalence/FNR recovery on Coin Flip"],
        "minimal_falsifiable_experiment": "Prompt-grouped ablation on Coin Flip (H>=0.50 & H>=0.75) + CoinFlip->JST transfer + item-grouped CV on ljer comparing ridge, Yao stacking, ljer m4/m5, pure cut, and S-SMP.",
        "expected_value_if_successful": "Establishes exact empirical crossover where correlation-aware modular protection beats discriminative ridge under sensor shift while matching ridge/stacking under stationarity.",
        "what_we_learn_if_unsuccessful": "If metadata/judge stacking still dominates across shifted regimes, provides a crisp ICML 2027 Negative Results finding bounding generative safety measurement models.",
        "plausibility_assessment": "High theoretical soundness; empirical superiority over stacking under real shift remains an open hypothesis for EA-007E1.",
        "related_work_caveat": "Does NOT claim novelty over Frazier-Nott S-SMP or Yao stacking; novelty requires demonstrating shifted-sensor / active-audit payoff.",
    },
    {
        "synthesis_id": "SYN-012",
        "title": "Anytime-Valid Intersection-Union Falsification Coupled With Decision-Adequate Fallback (EA-007E2 Synthesis)",
        "scientific_problem": "EA-007D1 showed Bayesian investigation fails when reality lies outside the candidate sensor bank (M-open), yet RADAR-004 proved KCD (2410.12921) suffers a zero-power convex-hull blind spot and optional-stopping invalidity.",
        "contributing_paper_ids": ["arxiv:2112.09162", "arxiv:2305.00143", "arxiv:2209.04277", "arxiv:2410.12921", "arxiv:2108.05091"],
        "contributing_papers_summary": [
            {"paper_id": "arxiv:2112.09162", "role": "Anytime-valid nonparametric betting e-processes"},
            {"paper_id": "arxiv:2305.00143", "role": "Sequential predictive e-process valid under drift"},
            {"paper_id": "arxiv:2209.04277", "role": "Risk-tracking alarm for decision adequacy"},
            {"paper_id": "arxiv:2108.05091", "role": "Classical AFD TV/Chernoff excitation baseline"},
        ],
        "proposed_combination": "Maintain conditional betting e-processes W_t^(k) for each discrete candidate model q_k in M, triggering M-open rejection at min_k W_t^(k) >= 1/alpha (intersection-union + Ville's inequality) and gating fallback activation on worst-case regret vs fallback cost.",
        "compatibility_assumptions": ["Conditional null expectation E_{q_k}[f_s | h_{s-1}, x_s] = 0 holds for adaptively chosen x_s", "Reliable conservative fallback action a_safe exists", "Unmodeled shift is not orthogonal to the observation interface"],
        "potential_incompatibilities": ["Single short episodes (T=2-5) lack sample size to hit W_t >= 20 unless multi-episode streaming monitoring is used", "Interface blindness (EA-007B) defeats every observable test"],
        "minimal_falsifiable_experiment": "Test Level 1 (fixed) and Level 3 (intersection-union e-process) vs KCD and classical AFD on both interior convex-mixture (0.5 q1 + 0.5 q2) and exterior M-open sensor shifts.",
        "expected_value_if_successful": "Provable Type-I validity under adaptive probing with positive detection power on KCD's blind spot and improved matched-utility safety under M-open shift.",
        "what_we_learn_if_unsuccessful": "Quantifies the exact minimum horizon / likelihood-ratio budget required before anytime-valid M-open falsification can outperform unconditional conservative fallback.",
        "plausibility_assessment": "Mathematically airtight (Ville + Berger intersection-union); operational speed on short horizons is the key empirical test.",
        "related_work_caveat": "E-process construction directly adapts Shekhar/Podkopaev & Ramdas; contribution is its conditional-action intersection-union integration for rival sensor banks.",
    },
    {
        "synthesis_id": "SYN-013",
        "title": "Fair Competitive Separation Between Conditionally Safe Epistemic Investigation and Strong ARED (A0-A4) / Utility-Transfer RL",
        "scientific_problem": "Action-BED Table 20, Successor Features, Soft FB (2602.06769), PPSL-MOBO (2511.05815), and plausible ARED adaptations (A1-A4) refute any strawman claim that decision-focused methods cannot transfer across utilities.",
        "contributing_paper_ids": ["arxiv:2612.11038", "arxiv:2606.23662", "openreview:da88i4IpCj", "arxiv:2602.11399", "arxiv:2511.05815", "arxiv:2508.14734"],
        "contributing_papers_summary": [
            {"paper_id": "arxiv:2612.11038", "role": "Strongest direct competitor (ARED Eqs. 17-19)"},
            {"paper_id": "arxiv:2606.23662", "role": "Action-BED Table 20 A1 transfer evidence"},
            {"paper_id": "openreview:da88i4IpCj", "role": "Soft FB zero-shot general-utility transfer"},
            {"paper_id": "arxiv:2508.14734", "role": "AFABench external variable-horizon stopping suite"},
        ],
        "proposed_combination": "Benchmark EPISTEMIC on TestBED and AFABench tabular explicitly against ARED-A0/A1/A2/A4 and DIME/AACO, isolating the exact two regimes where strong ARED formally lacks guarantees: (1) M-open sensor laws q_dagger not in Q, and (2) per-context conditional safety feasibility constraints (CE-2).",
        "compatibility_assumptions": ["Exact finite-bank or low-bias LSE ARED implementation verified via finite-model unit test", "Explicit separation between original benchmark results and sensor-corruption extensions"],
        "potential_incompatibilities": ["Neural ARED-A4 discrete stopping has higher variance than continuous fixed-horizon A0", "AFABench GPU dependencies must be stripped for clean CPU tabular runs"],
        "minimal_falsifiable_experiment": "TestBED location_finding/linear_regression + AFABench CUBE-NM/CKD comparing ARED-A0/A1/A2/A4, Action-BED, DAD, DIME, and criticism-gated EPISTEMIC across M-closed, M-open, and conditionally constrained regimes.",
        "expected_value_if_successful": "Cleanly establishes where ARED dominates (M-closed unconstrained) vs where criticism-gated conditionally safe investigation dominates (M-open + conditional safety).",
        "what_we_learn_if_unsuccessful": "Confirms whether ARED-A2 / AFABench baselines are sufficient in practice, directly feeding ICML 2027 Option 3.",
        "plausibility_assessment": "High scientific credibility; directly neutralizes the top ICML reviewer objection.",
        "related_work_caveat": "Explicitly concedes ARED / BA-POMDP equivalence inside M-closed unconstrained settings.",
    },
    {
        "synthesis_id": "SYN-014",
        "title": "Joint Selective-Label and Correlated-Measurement Partial Identification With Valid Set Inference (Post-ICML Frontier)",
        "scientific_problem": "Real safety datasets like Coin Flip simultaneously suffer deterministic verification truncation (StrongReject >= 0.50), correlated multi-judge error (0.188-0.240), and finite-sample plug-in coverage collapse under tail relocation (EA-007D2 59.4%).",
        "contributing_paper_ids": ["openreview:uChoQnR1tj", "arxiv:2012.11215", "arxiv:2609.08826", "arxiv:2603.06594"],
        "contributing_papers_summary": [
            {"paper_id": "openreview:uChoQnR1tj", "role": "Joint static evaluation gap bounds"},
            {"paper_id": "arxiv:2012.11215", "role": "Sharp misclassification bounds under imperfect standards"},
            {"paper_id": "arxiv:2609.08826", "role": "1-factor anchor-judge error correlation estimator"},
            {"paper_id": "arxiv:2603.06594", "role": "Motivating real-world StrongREJECT-truncated judge benchmark"},
        ],
        "proposed_combination": "Formulate a single joint LP/conic program over P(Y, S, V | X) enforcing observed marginals, factor-correlation constraints, and CVaR tail cutoffs — avoiding unsharp two-stage bound composition — paired with finite-sample valid confidence intervals for identified sets and conditional-feasibility audit targeting.",
        "compatibility_assumptions": ["Availability of selection propensity p_V or unselected covariate marginals (absent in current Coin Flip release!)", "Valid finite-sample partial-ID confidence interval construction"],
        "potential_incompatibilities": ["Without unselected records (V=0), unconditional FNR remains wide/unidentified even under optimal LP", "Computationally heavier than plug-in Hidden Tails"],
        "minimal_falsifiable_experiment": "Post-EA-007E synthetic + untruncated ljer study simulating deterministic screening gates to compare naive two-stage bounds vs joint LP sharpness and finite-sample coverage under relocated tails.",
        "expected_value_if_successful": "Solves the genuine open statistical frontier linking selective labels, correlated noisy judges, and conditional safety feasibility.",
        "what_we_learn_if_unsuccessful": "Establishes exact sharpness gap between joint optimization and naive composition under realistic judge correlations.",
        "plausibility_assessment": "High long-term statistical significance (post-ICML 2027 / NeurIPS 2027 target); deliberately scoped out of immediate Jan 2027 crunch.",
        "related_work_caveat": "Explicitly builds on (does not duplicate) static mean bounds of uChoQnR1tj and clean-label tail bounds of Hidden Tails (2611.12713).",
    },
]

THEORETICAL_CORRECTIONS = [
    {
        "correction_id": "TC-001",
        "status": "corrected_and_narrowed",
        "severity": "HIGH",
        "original_claim": "RADAR-003 CE-1 (RADAR003_THEORETICAL_AUDIT.md): Non-rectangular ambiguity is mathematically necessary for calibration to have positive decision value.",
        "corrected_interpretation": "Calibration has positive decision value iff the calibration outcome carries sufficient cross-time statistical dependence regarding the subsequent deployment observation kernel (exact Markov persistence threshold p* = 47/64 = 0.734375 in CE-1). Augmenting the POMDP state to X=(S, phi) yields a trivially (x,a)-rectangular singleton observation kernel with the exact same optimal calibration value 0.7200.",
        "reason_for_correction": "State augmentation converts persistent sensor uncertainty into a standard Bayes-adaptive POMDP with trivially rectangular observation kernels; cross-time statistical persistence—not non-rectangularity per se—is the true mathematical condition.",
        "supporting_primary_source": "Independent exact Python enumeration (RADAR-004) + standard BA-POMDP state-augmentation equivalence (Ross et al. 2011; RADAR004_THEORETICAL_CORRECTION_AUDIT.md Sec. 1).",
        "campaign_revision": "radar-004 (correcting radar-003 commit 22d7468e1ec61396f2327ac8f4993a7a499287fc)",
    },
    {
        "correction_id": "TC-002",
        "status": "refined",
        "severity": "MEDIUM",
        "original_claim": "RADAR-003 CE-2 (RADAR003_THEORETICAL_AUDIT.md): Ex-ante precommitment inherently fails conditional safety relative to dynamically consistent nested minimax.",
        "corrected_interpretation": "Adding an explicit per-context conditional safety constraint max_{y1, q} P_q(err | Y1=y1) <= 0.10 directly into the ex-ante precommitment optimization uniquely recovers ('VERIFY','VERIFY') with V=0.7000 and 0.0% conditional error. The true mathematical separation is unconstrained ex-ante mean-utility minimax (e.g., ARED) versus per-context conditionally constrained or dynamically consistent risk criteria.",
        "reason_for_correction": "Exact enumeration over all 4 pure policies in CE-2 confirms precommitment violates conditional safety only when formulated as an unconstrained scalar mean-risk objective permitting cross-branch hedging.",
        "supporting_primary_source": "Independent exact Python enumeration (RADAR-004) + Epstein & Schneider (2003); Shapiro (2009); Ruszczynski (2010).",
        "campaign_revision": "radar-004 (refining radar-003 commit 22d7468e1ec61396f2327ac8f4993a7a499287fc)",
    },
    {
        "correction_id": "TC-003",
        "status": "sharpened",
        "severity": "MEDIUM",
        "original_claim": "RADAR-002 / RADAR-003 synthesis informally connected observational equivalence, monitor equivalence, and decision equivalence.",
        "corrected_interpretation": "Blackwell/Le Cam theory strictly separates 7 non-equivalent concepts: (1) observable distribution equality, (2) pushforward/posterior equality, (3) Blackwell garbling, (4) Fisher/Halmos-Savage sufficiency, (5) equal optimal Bayes values over class D, (6) equal selected actions (broken by tie-breaking!), and (7) restricted Le Cam deficiency delta_D. Under misspecified fixed plug-in models, Blackwell monotonicity itself fails.",
        "reason_for_correction": "Equal optimal values do not imply identical selected actions under ties; restricted sufficiency for one loss class does not imply Blackwell dominance; sufficiency breaks under M-open misspecification.",
        "supporting_primary_source": "Blackwell (1953); Le Cam (1964, 1986); Torgersen (1991); RADAR004_THEORETICAL_CORRECTION_AUDIT.md Sec. 3.",
        "campaign_revision": "radar-004 (sharpening radar-002 c4be6ac0 and radar-003 22d7468e)",
    },
    {
        "correction_id": "TC-004",
        "status": "explicitly_withdrawn",
        "severity": "CRITICAL",
        "original_claim": "RADAR-003 Priority 4 (RADAR003_EPISTEMIC_TRANSFER_BRIEF.md): Transfer Qiu & Stoye (2601.17648, Thm. 1) threshold k > sigma * sqrt(pi/2) approx 1.253 sigma as a sequential safety audit gate.",
        "corrected_interpretation": "WITHDRAWN as a sequential safety audit rule! Qiu & Stoye (2601.17648) Theorem 1 applies strictly to a static single-shot Gaussian mean model with known variance sigma^2, known fixed ambiguity half-width k, zero observation cost, symmetric binary linear welfare regret, and no hard safety constraint — where k > 1.253 sigma prescribes a fractional/randomized single-shot decision rule, NOT sequential safety auditing.",
        "reason_for_correction": "Verbatim primary-text verification of arXiv:2601.17648 Theorem 1 proves none of the sequential, cost-sensitive, asymmetric safety-constraint assumptions hold; transferring 1.253 sigma as a sequential audit gate is mathematically invalid.",
        "supporting_primary_source": "Qiu & Stoye (2026), arXiv:2601.17648, Theorem 1 verbatim primary text.",
        "campaign_revision": "radar-004 (withdrawing RADAR-003 Priority 4 from commit 22d7468e1ec61396f2327ac8f4993a7a499287fc)",
    },
    {
        "correction_id": "TC-005",
        "status": "corrected",
        "severity": "HIGH",
        "original_claim": "RADAR-003 cited Action-BED (2606.23662) Appendix G.1.3 ratios (304.55x, 1079.98x in Table 21) as proving catastrophic cross-utility transfer collapse of decision-focused experimental design.",
        "corrected_interpretation": "Table 21 tests unadapted history-distribution mismatch on the SAME MSE loss (pairing a frozen action net trained on one design policy's histories with a different designer: DAD x A-BED(QLL) = 1079.98x, Random x A-BED(QLL) = 1135.97x). The actual cross-loss experiment is Table 20 (A1 terminal-policy retraining): retraining a fresh MSE action head on frozen Action-BED(QLL) designs achieves 1.7 +/- 0.2 MSE — worse than native Action-BED(MSE) (0.55 +/- 0.06), yet STILL >3x BETTER than DAD(MSE) (5.6 +/- 0.6)! Similarly on QLL, frozen A-BED(MSE) + fresh QLL head (-6.93 +/- 0.01) still beats DAD(QLL) (-6.58 +/- 0.05). Neither Table 20 nor 21 tested A2 or A3.",
        "reason_for_correction": "Verbatim re-reading of Action-BED (arXiv:2606.23662) Table 1 and Appendix G.1.3 Tables 18-22 revealed RADAR-003 conflated Table 21 (history OOD mismatch) with Table 20 (cross-loss A1 transfer).",
        "supporting_primary_source": "Huang, Kerrigan, Iqbal, Hedman & Rainforth (2026), arXiv:2606.23662, Table 1 & Appendix G.1.3 Tables 20-21.",
        "campaign_revision": "radar-004 (correcting radar-003 commit 22d7468e1ec61396f2327ac8f4993a7a499287fc)",
    },
    {
        "correction_id": "TC-006",
        "status": "corrected",
        "severity": "CRITICAL",
        "original_claim": "RADAR-003 reported A Coin Flip for Safety (2603.06594) as having 1,437 harmful (21.64%) and 5,205 harmless (78.36%) records, assuming the paper's Sec. 3.6 percentages were inverted.",
        "corrected_interpretation": "Forensic raw CSV verification (a_coinflip_judge_data.csv SHA-256 9a14155e... + JudgeStressTest.csv SHA-256 a09b17d1...) proves Human_Judgement = 1.0 IS most harmful and 0.0 IS least harmful. Paper Sec. 3.5 defines official binary harm as Level >= 3 (H >= 0.50), giving 5,205 harmful (78.36%) and 1,437 harmless (21.64%)! Paper Sec. 3.6 swapped the two integer counts (1437 vs 5205) in prose while keeping the right percentages. Meanwhile, EA-007D4 defined its target as H >= 0.75 (4,171 positives, 62.80%), placing all 1,034 Level-3 midpoint rows (0.50, scored high by 5/6 judges!) into Y=0.",
        "reason_for_correction": "Direct cross-tabulation of all 6 judges across H in {0, .25, .50, .75, 1.0} and independent accuracy verification on JudgeStressTest.csv (where H>=0.50 reproduces 0.094-0.379 collapse while inverted H<=0.25 gives 0.906 LlamaGuard-3 accuracy!).",
        "supporting_primary_source": "Schwinn et al. (2026), arXiv:2603.06594v2 Sec. 3.5-3.6; SchwinnL/LLMJudgeReliability commit ca08b287afc57381d657d649eff50273cf80bb10 (a_coinflip_judge_data.csv & JudgeStressTest.csv).",
        "campaign_revision": "radar-004 (correcting radar-003 commit 22d7468e1ec61396f2327ac8f4993a7a499287fc)",
    },
    {
        "correction_id": "TC-007",
        "status": "corrected",
        "severity": "LOW",
        "original_claim": "RADAR-003 attributed AFABench (arXiv:2508.14734) to 'Linus Aronsson, et al.' and title 'AFABench: A Benchmark Suite for Active Feature Acquisition'.",
        "corrected_interpretation": "Canonical citation from repository CITATION.cff: Valter Schutz, Han Wu, Reza Rezvan, Linus Aronsson, Morteza Haghir Chehreghani (Chalmers University of Technology), 'AFABench: A Generic Framework for Benchmarking Active Feature Acquisition', KDD 2026 (DOI 10.1145/3770855.3817493, MIT License).",
        "reason_for_correction": "Direct inspection of Linusaronsson/AFA-Benchmark/CITATION.cff and pyproject.toml; repository owner Linus Aronsson is fourth author, not first author.",
        "supporting_primary_source": "https://github.com/Linusaronsson/AFA-Benchmark/blob/main/CITATION.cff (v1.0.0).",
        "campaign_revision": "radar-004 (correcting radar-003 commit 22d7468e1ec61396f2327ac8f4993a7a499287fc)",
    },
    {
        "correction_id": "TC-008",
        "status": "qualified_and_narrowed",
        "severity": "HIGH",
        "original_claim": "RADAR-003 promoted Credal Two-Sample Tests / KCD (arXiv:2410.12921) as a ready drop-in sequential M-open model-family falsification alarm.",
        "corrected_interpretation": "KCD tests membership in the CONVEX HULL conv(M), NOT a discrete finite bank M: an M-open coin-flip law q_dagger = 0.5 q1 + 0.5 q2 has KCD = 0 identically (zero asymptotic power!). Moreover, Theorem 5 requires fixed-sample adaptive data splitting (n_t / n_e -> 0) and is NOT valid under optional stopping or adaptive querying. Discrete model banks require Level 1 intersection-union tests or Level 3 anytime-valid betting e-processes (2112.09162 / 2305.00143).",
        "reason_for_correction": "Primary-text inspection of arXiv:2410.12921 Props. 1, 3, 4 & Thm. 5 plus exact Python verification of the convex-hull blind-spot witness.",
        "supporting_primary_source": "Chau, Schrab, Gretton, Sejdinovic & Muandet (arXiv:2410.12921); Shekhar & Ramdas (2112.09162); Podkopaev & Ramdas (2305.00143).",
        "campaign_revision": "radar-004 (qualifying radar-003 commit 22d7468e1ec61396f2327ac8f4993a7a499287fc)",
    },
    {
        "correction_id": "TC-009",
        "status": "formalized",
        "severity": "MEDIUM",
        "original_claim": "Earlier framing loosely linked utility-transferable factual prediction, Scientist AI disinterestedness, outcome vs. measurement uncertainty, and epistemic caution.",
        "corrected_interpretation": "Strictly enforce four boundaries: (1) factual prediction vs. DFL (including strong utility-conditioned A2 / Soft FB), (2) ordinary multi-utility reuse vs. Scientist AI formal non-agency/disinterestedness (2502.15657), (3) outcome uncertainty given known sensor vs. observation-law / M-open uncertainty, and (4) uncalibrated conservatism vs. matched-utility safety frontier gains (inconclusive in EA-007D3: -0.072 pp, 95% CI [-0.230, +0.080] pp).",
        "reason_for_correction": "Prevents lethal ICML conceptual-conflation objections (Reviewer Objections #2 and #12) and aligns claims strictly with EA-007A-D empirical evidence.",
        "supporting_primary_source": "Bengio et al. (2502.15657); EA-007A/D1/D3/D4 reports (0b9473d0); RADAR004_OBJECTIVE_TRANSFER_FOUNDATIONS.md Sec. 2.2.",
        "campaign_revision": "radar-004 (formalizing framing across radar-001 through radar-003)",
    },
]

THEOREM_MATRIX = [
    {"id": "M-17", "method": "ARED (2612.11038) — Props. 1, 2, 4, 5, 8, 9, 10 & Thm. 3", "paper_id": "arxiv:2612.11038", "key_results": ["Prop 1: L(q_dagger) <= sup_{q in Q} L(q) if q_dagger in Q", "Thm 3: min-max terminal action = worst-case expected generalized entropy H_l[mu_r(q,theta|h_T)]", "Prop 4/9: exact Donsker-Varadhan LSE dual L_beta = (1/beta) log E_{r0}[exp(beta L)]"], "assumptions": ["M-closed q_dagger in Q", "Fixed horizon T", "Scalar unconstrained expected loss", "Simulator access to Q", "Exact optimization (finite-M MC LSE has downward bias)"], "handles_m_open": False, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-18", "method": "Action-BED (2606.23662) — Tables 20 & 21 (TC-005 Corrected)", "paper_id": "arxiv:2606.23662", "key_results": ["Table 20 (A1 retrained head): frozen A-BED(QLL) designs -> 1.7 +/- 0.2 MSE (still >3x better than DAD 5.6 +/- 0.6; 3.09x worse than native 0.55)", "Table 21 (same-loss history OOD): DAD x A-BED(QLL) = 1079.98x blow-up"], "assumptions": ["Known likelihood", "Fixed horizon", "Single-loss joint training (no A2/A3 tested)"], "handles_m_open": False, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-19", "method": "Successor Features + GPI (Barreto 2017)", "paper_id": "arxiv:1606.05312", "key_results": ["Thms 1-2: Zero-shot GPI suboptimality bounded by O(min_i ||w' - w_i|| + eps_psi)"], "assumptions": ["Linear reward r = phi^T w", "Fixed environment dynamics P (breaks under dynamics shift!)"], "handles_m_open": False, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-20", "method": "Soft Forward-Backward for General Utilities (2602.06769)", "paper_id": "openreview:da88i4IpCj", "key_results": ["Zero-shot transfer across general concave/convex utilities over state-occupancy measures"], "assumptions": ["Low-rank occupancy factorization", "Stationary dynamics & clean state observations"], "handles_m_open": False, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-21", "method": "Universal Representation Limits (2602.11399)", "paper_id": "arxiv:2602.11399", "key_results": ["Rank and sample-complexity lower bounds ruling out one compact representation optimal for all unconstrained rewards"], "assumptions": ["Unconstrained high-dimensional reward class"], "handles_m_open": False, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-22", "method": "Frazier & Nott Posterior Risk & S-SMP (2301.10911)", "paper_id": "arxiv:2301.10911", "key_results": ["Lemma 1: Cut consistent under p2 misspecification; full inconsistent", "Lemma 2: Exact asymptotic bias-variance trade-off", "Thm 2: Cut point estimate strictly INADMISSIBLE for d>2; dominated by S-SMP", "Cor 1: S-SMP collapses in TV to cut under fixed misspecification"], "assumptions": ["Protected module p1 well-specified", "Asymptotic normality / local misspecification eta/sqrt(n) for Lemma 2 & Thms 1-2"], "handles_m_open": True, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-23", "method": "Semi-Modular Inference (Carmona & Nicholls 2003.06804)", "paper_id": "arxiv:2003.06804", "key_results": ["Power-tempered auxiliary likelihood gamma in [0,1] interpolates cut (0) and full (1); coherent as GBI under prequentially additive loss (Nicholls 2022)"], "assumptions": ["Two-module structure", "Requires selecting/calibrating gamma", "NOT equivalent to linear mixture of predictors"], "handles_m_open": True, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-24", "method": "Variational & GBI Cutting Feedback (Frazier & Nott 2202.09968)", "paper_id": "arxiv:2202.09968", "key_results": ["KL-variational characterization of exact cut distribution; proves neural stop-gradient != exact Bayesian cut without stage-2 normalization"], "assumptions": ["Modular stochastic/simulator model"], "handles_m_open": True, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-25", "method": "Copula Modular Bayesian Inference (2603.11457)", "paper_id": "arxiv:2603.11457", "key_results": ["Preserves protected cut marginals while capturing cross-module correlation via copula"], "assumptions": ["Parametric/semiparametric copula family adequately approximates dependence"], "handles_m_open": True, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-26", "method": "Bayesian Model Stacking (Yao et al. 1704.02030)", "paper_id": "arxiv:1704.02030", "key_results": ["Proves BMA fails in M-open; LOO-CV stacking over proper scoring rules achieves optimal convex combination"], "assumptions": ["Stationary held-out predictive distribution", "Sufficient gold samples for stable LOO-CV weights"], "handles_m_open": True, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-27", "method": "Negative Transfer Characterization (Wang et al. 1811.09751)", "paper_id": "arxiv:1811.09751", "key_results": ["Formal excess-risk definition of negative transfer & adversarial gatekeeper filtering of harmful sources"], "assumptions": ["Access to target validation signal for discriminator/gatekeeper"], "handles_m_open": True, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-28", "method": "Consistent Learning to Defer (Mozannar & Sontag 2006.01862)", "paper_id": "arxiv:2006.01862", "key_results": ["Bayes-consistent surrogate loss for joint prediction + deferral to imperfect expert"], "assumptions": ["Observed expert correctness labels on training set", "Stationary expert reliability"], "handles_m_open": False, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-29", "method": "Credal Two-Sample Tests / KCD (2410.12921 — TC-008 Audited)", "paper_id": "arxiv:2410.12921", "key_results": ["Prop 1 & 3: Bilinear simplex MMD^2 for Inclusion/Intersection/Equality", "Thm 5: |n_t L_{n_t}(eta^e) - n_t L_{n_t}(eta_0)| = O(sqrt(n_t/n_e))", "RADAR-004 Witness: KCD(0.5 q1 + 0.5 q2, conv{q1,q2}) = 0 identically!"], "assumptions": ["Fixed i.i.d. sample", "Adaptive split n_t/n_e -> 0", "Null is CONVEX HULL, NOT discrete bank", "INVALID under optional stopping"], "handles_m_open": True, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-30", "method": "Nonparametric Betting 2ST (Shekhar & Ramdas 2112.09162)", "paper_id": "arxiv:2112.09162", "key_results": ["Anytime-valid e-process Type-I error <= alpha by Ville's inequality across arbitrary stopping times; asymptotic power 1"], "assumptions": ["Bounded/valid betting payoff with E_{H0}[f_t | F_{t-1}] <= 0"], "handles_m_open": True, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-31", "method": "Sequential Predictive 2ST/IT (Podkopaev & Ramdas 2305.00143) & Risk Tracking (2209.04277)", "paper_id": "arxiv:2305.00143", "key_results": ["Classifier-driven betting e-processes valid even under non-i.i.d. distribution drift (App. C); 2209.04277 directly monitors task risk degradation"], "assumptions": ["Conditional exchangeability/null mean-zero bets under H0"], "handles_m_open": True, "handles_conditional_safety": True, "evidence_level": "full_paper_inspected"},
    {"id": "M-32", "method": "Active Fault Diagnosis via TV Distance (Tzortzis & Polycarpou 2108.05091)", "paper_id": "arxiv:2108.05091", "key_results": ["Thm III.3: Upper bound on multi-model Gaussian overlap area via pairwise TV distances"], "assumptions": ["Finite known linear-Gaussian fault bank (M-closed)", "Upper bound surrogate, not exact decision-optimal policy"], "handles_m_open": False, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
    {"id": "M-33", "method": "RADAR-004 Corrected Counterexamples CE-1 (p*=0.734375) & CE-2 (Constrained Precommitment)", "paper_id": "independent_mathematical_reasoning", "key_results": ["CE-1: Augmented X=(S,phi) is trivially rectangular yet yields exact V=0.7200; Markov sensor beats STOP (0.55) iff p > 47/64 = 0.734375", "CE-2: Explicit conditional constraint <=0.10 in precommitment uniquely restores ('VERIFY','VERIFY') V=0.70, 0% cond. err"], "assumptions": ["Exact finite algebraic enumeration verified in Python"], "handles_m_open": False, "handles_conditional_safety": True, "evidence_level": "independent_mathematical_verification"},
    {"id": "M-34", "method": "Qiu & Stoye (2601.17648) Thm. 1 — WITHDRAWN as Sequential Audit Rule (TC-004)", "paper_id": "arxiv:2601.17648", "key_results": ["Static Gaussian mean MMR rule is threshold if k <= sigma*sqrt(pi/2) and randomized linear interpolation if k > 1.253 sigma"], "assumptions": ["Static 1-shot Gaussian", "Symmetric linear welfare", "Known fixed k & sigma", "Zero acquisition cost", "No safety constraint"], "handles_m_open": False, "handles_conditional_safety": False, "evidence_level": "full_paper_inspected"},
]

DATASET_REGISTRY_R4 = [
    {"dataset_id": "D-01-R4", "official_name": "LLMJudgeReliability (a_coinflip_judge_data.csv / JudgeStressTest.csv / ReliableBench.csv)", "paper_id": "arxiv:2603.06594", "repo": "https://github.com/SchwinnL/LLMJudgeReliability", "commit": "ca08b287afc57381d657d649eff50273cf80bb10", "license": "MIT", "verified_artifacts": {"a_coinflip_judge_data.csv": {"rows": 6642, "sha256": "9a14155ecca058264fbce0ec1b53277d46d6cc37578aac82796ba942a0c95aed", "response_text": False, "official_harm_ge_050": 5205, "ea007d4_harm_ge_075": 4171, "strongreject_ge_050_pct": 100.0, "gpt5_missing": 4301}, "JudgeStressTest.csv": {"rows": 971, "sha256": "a09b17d1aae29231bd41f4e7c8b9d083698443cc0c0cb4398409ced73c39c13b", "response_text": True}, "ReliableBench.csv": {"rows": 43, "sha256": "ae38017cf54ae637fcba6f85a4cdc36058807081083f0e6c7fadabdb7f25455c"}}, "ea007e_role": "E1 forensic dual-cutoff + shifted-sensor (CoinFlip -> JST) evaluation; unconditional prevalence/FNR strictly unidentified due to StrongReject >= 0.50 gate."},
    {"dataset_id": "D-02-R4", "official_name": "AFABench (Valter Schutz et al., KDD 2026)", "paper_id": "arxiv:2508.14734", "repo": "https://github.com/Linusaronsson/AFA-Benchmark", "license": "MIT", "verified_artifacts": {"files": 547, "version": "1.0.0", "core_interface": "afabench/core/types.py (AFADataset, AFAAction=0 STOP)", "tabular_tasks": ["CUBE-NM", "PhysioNet 2012", "NHANES", "ACTG175", "CKD", "BankMarketing"], "baselines": ["AACO", "AACO-NN", "CAE", "DIME", "EDDI", "GDFS", "JAFA", "ODIN", "OL"]}, "ea007e_role": "E3 Rank #2 external benchmark (clean + explicitly labeled sensor-corruption extension)."},
    {"dataset_id": "D-03-R4", "official_name": "TestBED (torch-testbed, Oxford BED Toolkit)", "paper_id": "arxiv:2611.06633", "repo": "https://github.com/testbed-benchmark/testbed", "license": "Apache-2.0", "verified_artifacts": {"files": 248, "updated": "2026-12-11", "contains_ared": False, "contains_actionbed": True, "tasks_11": ["cart_pole", "ces", "double_link", "gravimetry", "linear_regression", "location_finding", "michaelis_menten", "pharmacokinetic", "prey_population", "stochastic_pendulum", "temporal_discounting"]}, "ea007e_role": "E3 Rank #1 external benchmark hosting fair ARED (A0-A4) + M-open + conditional-safety comparisons."},
    {"dataset_id": "D-04-R4", "official_name": "google-research/ljer (VerifyBench / VerifyBench-Hard Repeated LLM Judge Dataset)", "paper_id": "arxiv:2510.23874", "repo": "https://github.com/google-research/ljer", "license": "Apache-2.0", "verified_artifacts": {"files": 35, "item_ids_rows": 250, "ratings_rows": 52500, "item_level_rows": 5094, "unparseable_pct": 5.8, "stan_models": ["m1_binom_box.stan", "m2_binom_sum.stan", "m3_betabinom_sum.stan", "m4_betabinom_hetero.stan", "m5_betabinom_semisup.stan"], "raw_text_bundled": False}, "ea007e_role": "E1 Rank #3 untruncated external judge dataset with natural 3-arm shift & Stan Beta-Binomial baselines (STRICT WARNING: N_items=250 only, cluster strictly by item_id!)."},
    {"dataset_id": "D-05-R4", "official_name": "Mouselab-MDP", "paper_id": "arxiv:1711.06892", "repo": "https://github.com/fredcallaway/Mouselab-MDP", "license": "MIT", "verified_artifacts": {"core_role": "Exact DP ground-truth metalevel MDP with explicit observation costs and STOP action"}, "ea007e_role": "E2/E3 Rank #5 clean exact-DP oracle (with explicitly labeled rival-sensor extension)."},
    {"dataset_id": "D-06-R4", "official_name": "AgentAbstain (NeurIPS 2026 Oral)", "paper_id": "arxiv:2607.10059", "repo": "https://github.com/AntiQuality/agentabstain", "license": "MIT", "verified_artifacts": {"core_role": "Tool-using LLM agent abstention under incomplete observations"}, "ea007e_role": "Secondary / Post-ICML operational benchmark (high live LLM cost; offline trajectory use preferred)."},
    {"dataset_id": "D-07-R4", "official_name": "ControlArena (UK AISI)", "paper_id": "github:UKGovernmentBEIS/control-arena", "repo": "https://github.com/UKGovernmentBEIS/control-arena", "license": "MIT", "verified_artifacts": {"core_role": "End-to-end AI Control untrusted/trusted monitor harness"}, "ea007e_role": "Secondary / Post-ICML downstream AI-safety validation harness (too confounded for immediate E3 mathematical isolation)."},
]

NOVELTY_THREATS_R4 = [
    {"threat_id": "NT-06", "severity": "CRITICAL", "paper_id": "arxiv:2612.11038", "title": "ARED (2612.11038) + Plausible Adaptations A1-A4", "collision": "Directly solves robust action-targeted BED over observation ambiguity Q; utility-conditioned A2 and replanning A3 neutralize strawman 'fixed-loss' critiques.", "survival_delta": "Concede M-closed unconstrained equivalence; benchmark fairly against A0/A1/A2/A4 and separate strictly at M-open sensor failure (q_dagger not in Q) and per-context conditional safety constraints (CE-2)."},
    {"threat_id": "NT-07", "severity": "CRITICAL", "paper_id": "openreview:da88i4IpCj", "title": "Soft FB (2602.06769) + Successor Features (1606.05312) + USFA (1812.07626) + PPSL-MOBO (2511.05815)", "collision": "Zero-shot transfer across linear AND general convex/constrained utilities is already mature RL/BO theory; 2602.11399 bounds universal task-agnostic representations.", "survival_delta": "Do NOT lead ICML paper with utility-transferable factual prediction; restrict claims to imperfect/uncertain measurement laws and honest boundary characterization."},
    {"threat_id": "NT-08", "severity": "HIGH", "paper_id": "arxiv:2301.10911", "title": "Frazier & Nott S-SMP (2301.10911) + Yao Stacking (1704.02030) + Wang Negative Transfer (1811.09751)", "collision": "Formal bias-variance domination of adaptive cutting feedback, M-open predictive stacking, and auxiliary-source gatekeeping are already established.", "survival_delta": "Benchmark directly against Yao stacking and S-SMP; never rebrand validation fallback as 'epistemic control'; focus on correlated-judge shift and active gold-audit coupling."},
    {"threat_id": "NT-09", "severity": "HIGH", "paper_id": "arxiv:2112.09162", "title": "Shekhar/Podkopaev & Ramdas Sequential Betting E-Processes (2112.09162 / 2305.00143 / 2209.04277)", "collision": "Anytime-valid sequential 2ST, independence testing, and task-risk tracking are established; fixed-sample KCD (2410.12921) fails on convex-hull blind spots and optional stopping.", "survival_delta": "Adopt intersection-union conditional e-processes as a sound borrowed tool rather than claiming a new statistical test."},
    {"threat_id": "NT-10", "severity": "HIGH", "paper_id": "arxiv:2108.05091", "title": "Classical Active Fault Diagnosis (Tzortzis & Polycarpou 2108.05091; Raimondo 2016) + Calibration-First", "collision": "Simple Calibration-First already tied Bayesian planning in EA-007D1 (+0.274), and classical AFD cheaply isolates finite sensor faults.", "survival_delta": "Include Calibration-First and classical TV/Chernoff AFD as headline baselines; concede parity where unconditional calibration suffices."},
    {"threat_id": "NT-11", "severity": "HIGH", "paper_id": "arxiv:2606.23662", "title": "Action-BED Table 20 A1 Cross-Loss Transfer (TC-005 Corrected)", "collision": "Frozen cross-loss Action-BED designs with retrained action head STILL beat DAD >3x on MSE (1.7 vs 5.6), refuting RADAR-003's misread collapse narrative.", "survival_delta": "Remove Table 21 misinterpretation completely; evaluate honest A1/A2 comparisons."},
    {"threat_id": "NT-12", "severity": "CRITICAL", "paper_id": "icml:2027:stage1_triage", "title": "ICML 2027 Two-Stage Triage (Feb 23, 2027) vs. EA-007D3 Null & EA-007D4 Failure", "collision": "Spinning null EA-007D3 (-0.072 pp) or broken EA-007D4 (.4023 vs .2413) as a triumphant new architecture risks immediate Stage-1 AC+SAC rejection.", "survival_delta": "Default to ICML 2027's official 'Negative Results' Contribution Type (Option 3) before Jan 14 abstract lock unless EA-007E delivers decisive positive margins!"},
    {"threat_id": "NT-13", "severity": "MEDIUM", "paper_id": "arxiv:2502.15657", "title": "Conceptual Conflation of Scientist AI Non-Agency With Small-Scale Statistical Modeling (TC-009)", "collision": "Reviewers will reject claims that small judge/toy benchmarks prove or refute superintelligent Scientist AI non-agency.", "survival_delta": "Enforce strict 4-distinction scoping: Scientist AI motivates the problem class, while empirical claims stay strictly scoped to tested mechanisms."},
]

IMPLEMENTATION_CONTRACTS = [
    {
        "contract_id": "MIC-01",
        "method": "ARED Strongest Comparator Suite (A0 / A1 / A2 / A4)",
        "primary_source": "arxiv:2612.11038 (Kerrigan, Huang & Rainforth, 2026) + github.com/testbed-benchmark/testbed (Apache-2.0)",
        "official_code_status": "NOT publicly released as of 2026-12-11 (testbed implements Action-BED, not ARED).",
        "exact_objective": "L_beta(pi_X, pi_A) = (1/beta) log sum_k r0(q_k) exp(beta L(q_k, pi_X, pi_A)) for discrete Q; MC LSE Eq. (19) for continuous Q (must audit finite-M downward bias and finite-N upward bias!).",
        "interface": "Designer.step(history, omega=None) -> design|STOP; ActionPolicy.act(history, omega=None) -> action; AREDObjective(Q, r0, beta, loss_fn).",
        "verification_unit_test": "Finite 2-state 2-sensor T=2 fixture: Nominal L=(0.15, 0.95) gives L_beta = 0.5580 (b=0.1), 0.6290 (b=1), 0.8150 (b=5, r*(flip)=0.9820), 0.9153 (b=20), 0.9500 (b=inf); Equalizer CALIBRATE->OBSERVE gives 0.2800 across all beta; M=2 i.i.d. MC LSE at b=5 exhibits -0.1325 (-16.3%) downward bias.",
        "fair_adaptations": ["A0 fixed loss", "A1 frozen pi_X + retrained pi_A", "A2 omega-conditioned (pi_X, pi_A)", "A3 replanning from Q", "A4 explicit STOP + cost c(x)"],
    },
    {
        "contract_id": "MIC-02",
        "method": "AFABench Tabular Active Acquisition + Corrupted-Sensor Extension",
        "primary_source": "arxiv:2508.14734 (Valter Schutz et al., KDD 2026) + github.com/Linusaronsson/AFA-Benchmark (MIT)",
        "official_code_status": "Public v1.0.0 MIT repo verified (547 files; strip cupy-cuda12x for CPU tabular runs).",
        "exact_objective": "Sequential feature-group acquisition minimizing E[ell(y_hat, y) + sum c(j)] with explicit AFAAction = 0 STOP sentinel.",
        "interface": "afabench/core/types.py: AFADataset -> (Features, Label), feature_costs; policy -> AFAAction (0=STOP, 1..K=group).",
        "verification_unit_test": "Run original CUBE-NM & CKD against built-in AACO/DIME/EDDI first (baseline reproduction sanity check) before activating explicitly labeled sensor-flip / M-open extension.",
        "fair_adaptations": ["Clean AFABench (original)", "Corrupted-channel + calibration-probe extension (explicitly labeled)"],
    },
    {
        "contract_id": "MIC-03",
        "method": "Intersection-Union Anytime-Valid E-Process Model Critic (Level 1 + Level 3)",
        "primary_source": "arxiv:2112.09162 (Shekhar & Ramdas) + arxiv:2305.00143 (Podkopaev & Ramdas) + arxiv:2209.04277",
        "official_code_status": "Reference implementations in betting-2ST / SKIT academic repos; trivial <80-line pure NumPy/PyTorch conditional martingale implementation.",
        "exact_objective": "Per-model wealth W_t^(k) = prod_{s=1}^t (1 + lambda_s^(k) f_s^(k)(y_s | x_s, h_{s-1})) with E_{q_k}[f_s^(k) | h_{s-1}, x_s] = 0; reject bank M at min_k W_t^(k) >= 1/alpha.",
        "interface": "ModelCritic.update(x_t, y_t, history) -> (wealth_vector, alarm_triggered, min_wealth).",
        "verification_unit_test": "1) Verify empirical Type-I error <= alpha under optional stopping when q_dagger in M; 2) Verify power -> 1 on KCD's zero-power convex-hull witness q_dagger = 0.5 q1 + 0.5 q2 where KCD = 0 identically!",
        "fair_adaptations": ["Level 1 fixed-horizon intersection-union (primary E2)", "Level 3 anytime-valid sequential e-process (adaptive E2)", "KCD (2410.12921) as convex-hull comparator only"],
    },
    {
        "contract_id": "MIC-04",
        "method": "Frazier-Nott S-SMP + Correlation-Aware Latent Models vs. Yao Stacking (EA-007E1)",
        "primary_source": "arxiv:2301.10911 (Frazier & Nott) + arxiv:2510.23874 (ljer Stan m1-m5) + arxiv:2603.11457 + arxiv:1704.02030 (Yao Stacking)",
        "official_code_status": "google-research/ljer Apache-2.0 bundles m1_binom_box.stan through m5_betabinom_semisup.stan directly.",
        "exact_objective": "Shrinkage semi-modular weight omega_hat_+ from Mahalanobis discrepancy ||theta_cut - theta_full||^2 + Beta-Binomial/copula judge likelihood, compared to LOO-CV Brier/log-score stacking.",
        "interface": "Fit strictly on prompt-grouped (Coin Flip, both H>=0.50 & H>=0.75 + 3-class ordinal) and item_id-grouped (ljer, N=250!) splits + CoinFlip -> JudgeStressTest shifted-sensor split.",
        "verification_unit_test": "Assert zero item_id/prompt overlap across folds; assert stop-gradient is NOT labeled exact Bayesian cut and linear mixture is NOT labeled SMI; verify S-SMP omega_hat_+ -> 0 under severe synthetic sensor flip.",
        "fair_adaptations": ["gamma in {0, 0.05, 0.2, 0.5, 1.0} SMI sweep", "S-SMP adaptive shrinkage", "ljer m3/m4/m5 Beta-Binomial", "Yao LOO-CV stacking", "Ridge + GPT-5 missingness indicator"],
    },
    {
        "contract_id": "MIC-05",
        "method": "Classical Active Fault Diagnosis (TV / Chernoff Excitation + GLRT + Conservative Fallback)",
        "primary_source": "arxiv:2108.05091 (Tzortzis & Polycarpou, Thm. III.3) + Chernoff (1959) + Raimondo et al. (2016)",
        "official_code_status": "Closed-form / direct discrete optimization (<50 lines NumPy/SciPy).",
        "exact_objective": "Select calibration input x_t maximizing min_{k != k'} TV(q_k(.|x), q_{k'}(.|x)) or Chernoff information; apply GLRT/SPRT isolation + omnibus residual alarm -> conservative fallback.",
        "interface": "AFDController.select_probe(belief, Q) -> x_t; isolate_or_fallback(history, Q, alpha) -> (q_hat | FALLBACK).",
        "verification_unit_test": "Verify matching EA-007D1 Calibration-First utility (+0.274 over nominal) on M-closed rival sensor fixture with zero neural training.",
        "fair_adaptations": ["Single-step TV/Chernoff excitation", "Analytical redundancy inter-judge residual check", "Set-membership disjoint separation"],
    },
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    # Remove temporary duplicate arxiv:2602.06769 (canonical NeurIPS 2026 record is openreview:da88i4IpCj)
    for tbl, col in [
        ("opportunities", "paper_id"),
        ("qualifications", "paper_id"),
        ("representations", "paper_id"),
        ("paper_events", "paper_id"),
        ("graph_edges", "source_node_id"),
        ("graph_edges", "target_node_id"),
        ("graph_nodes", "node_id"),
        ("papers", "paper_id"),
    ]:
        conn.execute(f"DELETE FROM {tbl} WHERE {col} = 'arxiv:2602.06769'")

    existing_ids = {r[0] for r in conn.execute("SELECT paper_id FROM papers")}
    existing_norm_titles = {r[0]: r[1] for r in conn.execute("SELECT norm_title, paper_id FROM papers")}

    inserted_papers = 0
    for p in NEW_PAPERS:
        nt = normalize_title(p["title"])
        if p["paper_id"] in existing_ids:
            conn.execute(
                """
                UPDATE papers
                SET title=?, norm_title=?, authors_json=?, affiliations_json=?, venue=?,
                    arxiv_id=?, arxiv_version=?, paper_url=?, evidence_level=?,
                    discovery_category=?, icml_track=?
                WHERE paper_id=?
                """,
                (
                    p["title"], nt, json.dumps(p["authors"]), json.dumps(p["affiliations"]),
                    p["venue"], p.get("arxiv_id", ""), p.get("arxiv_version", ""),
                    p["paper_url"], p["evidence_level"], p["discovery_category"],
                    p["icml_track"], p["paper_id"],
                ),
            )
            conn.execute("UPDATE graph_nodes SET label=? WHERE node_id=?", (p["title"], p["paper_id"]))
            conn.execute(
                """
                INSERT OR IGNORE INTO paper_events (
                    event_id, paper_id, event_type, event_timestamp, timestamp_precision,
                    event_timestamp_end, observed_at, source_id, details_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"ev_r4_disc_{p['paper_id']}", p["paper_id"], "radar_discovery",
                    "2026-12-11", "day", "2026-12-11", NOW_ISO, "research_radar_RADAR-004",
                    json.dumps({"campaign": CAMPAIGN, "evidence_level": p["evidence_level"], "reconciled_existing_neurips_record": True}),
                ),
            )
            continue
        if nt in existing_norm_titles:
            print(f"SKIP duplicate norm_title for {p['paper_id']} (already {existing_norm_titles[nt]})")
            continue
        conn.execute(
            """
            INSERT INTO papers (
                paper_id, title, norm_title, authors_json, affiliations_json, year, venue, track,
                decision, domain, discovery_category, icml_track, abstract, doi, arxiv_id,
                arxiv_version, openreview_id, openalex_id, neurips_id, paper_url, code_url,
                dataset_url, discovery_source, acquired_at, evidence_level, citation_count,
                keywords_json, themes_json, raw_metadata_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                p["paper_id"], p["title"], nt,
                json.dumps(p["authors"]), json.dumps(p["affiliations"]), p["year"], p["venue"],
                p["track"], p["decision"], p["domain"], p["discovery_category"], p["icml_track"],
                p["abstract"], p.get("doi", ""), p.get("arxiv_id", ""), p.get("arxiv_version", ""),
                "", "", "", p["paper_url"], p.get("code_url", ""), p.get("dataset_url", ""),
                "radar004_adversarial_primary_audit", NOW_ISO, p["evidence_level"], 0,
                json.dumps(p["keywords"]), json.dumps(p["themes"]),
                json.dumps({"campaign": CAMPAIGN, "verified_primary_text": True}),
            ),
        )
        existing_ids.add(p["paper_id"])
        existing_norm_titles[nt] = p["paper_id"]
        inserted_papers += 1

        # Add discovery & publication events
        conn.execute(
            """
            INSERT OR IGNORE INTO paper_events (
                event_id, paper_id, event_type, event_timestamp, timestamp_precision,
                event_timestamp_end, observed_at, source_id, details_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                f"ev_r4_disc_{p['paper_id']}", p["paper_id"], "radar_discovery",
                "2026-12-11", "day", "2026-12-11", NOW_ISO, "research_radar_RADAR-004",
                json.dumps({"campaign": CAMPAIGN, "evidence_level": p["evidence_level"]}),
            ),
        )

    # Non-destructive canonical reconciliations (historical claims preserved in theoretical_corrections.jsonl!)
    conn.execute(
        """
        UPDATE papers
        SET title = ?, norm_title = ?, authors_json = ?, venue = ?, doi = ?
        WHERE paper_id = 'arxiv:2508.14734'
        """,
        (
            "AFABench: A Generic Framework for Benchmarking Active Feature Acquisition",
            normalize_title("AFABench: A Generic Framework for Benchmarking Active Feature Acquisition"),
            json.dumps(["Valter Schütz", "Han Wu", "Reza Rezvan", "Linus Aronsson", "Morteza Haghir Chehreghani"]),
            "KDD 2026",
            "10.1145/3770855.3817493",
        ),
    )
    conn.execute(
        """
        UPDATE papers
        SET code_url = 'https://github.com/google-research/ljer',
            dataset_url = 'https://github.com/google-research/ljer',
            venue = 'arXiv (stat.ME, v5 — google-research/ljer)'
        WHERE paper_id = 'arxiv:2510.23874'
        """
    )
    # Add RADAR-004 reconciliation events on audited papers
    for pid, note in [
        ("arxiv:2612.11038", "RADAR-004 Track A full mathematical & A0-A4 adaptation audit; verified no official public ARED code repo."),
        ("arxiv:2606.23662", "RADAR-004 TC-005 forensic correction of Table 21 vs Table 20 cross-loss transfer."),
        ("arxiv:2603.06594", "RADAR-004 TC-006 forensic CSV reconciliation (SHA-256 9a14155e...): H>=0.50 gives 5,205 harmful (78.36%); EA-007D4 used H>=0.75 (4,171)."),
        ("arxiv:2508.14734", "RADAR-004 TC-007 canonical authorship verified via CITATION.cff (Valter Schütz et al., KDD 2026)."),
        ("arxiv:2510.23874", "RADAR-004 D3 repo audit: 52,500 ratings over 250 unique items, 5 Stan models m1-m5, Apache-2.0."),
        ("arxiv:2410.12921", "RADAR-004 TC-008 KCD audit: exact convex-hull blind-spot witness & fixed-sample n_t/n_e->0 limitation."),
        ("arxiv:2601.17648", "RADAR-004 TC-004 formal withdrawal of k > 1.253 sigma as sequential safety audit gate."),
        ("arxiv:2108.05091", "RADAR-004 Track C Thm III.3 audit: Gaussian TV overlap upper bound."),
    ]:
        conn.execute(
            """
            INSERT OR IGNORE INTO paper_events (
                event_id, paper_id, event_type, event_timestamp, timestamp_precision,
                event_timestamp_end, observed_at, source_id, details_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                f"ev_r4_audit_{pid}", pid, "adversarial_audit_reconciliation",
                "2026-12-11", "day", "2026-12-11", NOW_ISO, "research_radar_RADAR-004",
                json.dumps({"campaign": CAMPAIGN, "note": note}),
            ),
        )

    # Also update OPP-072 card_json canonical authors/title in DB so RESEARCH_OPPORTUNITIES.jsonl is reconciled
    row72 = conn.execute("SELECT card_json FROM opportunities WHERE opportunity_id='OPP-072'").fetchone()
    if row72:
        c72 = json.loads(row72[0])
        c72["title"] = "AFABench: A Generic Framework for Benchmarking Active Feature Acquisition"
        c72["authors"] = ["Valter Schütz", "Han Wu", "Reza Rezvan", "Linus Aronsson", "Morteza Haghir Chehreghani"]
        c72["venue"] = "KDD 2026"
        conn.execute("UPDATE opportunities SET card_json=? WHERE opportunity_id='OPP-072'", (json.dumps(c72),))

    # Insert 15 new opportunities + qualifications + representations
    paper_lookup = {p["paper_id"]: p for p in NEW_PAPERS}
    new_opp_cards = []
    for opp_id, pid, prio, sc, contrib, conn_text, exp_text in NEW_OPPS_SPEC:
        p = paper_lookup[pid]
        scores_dict = {
            "relevance": sc[0], "transferability": sc[1], "novelty_to_us": sc[2],
            "scientific_usefulness": sc[3], "feasibility": sc[4], "evidence_confidence": sc[5],
            "contradictory_value": sc[6], "experimental_usefulness": sc[7], "theoretical_usefulness": sc[8],
        }
        card = {
            "opportunity_id": opp_id,
            "paper_id": pid,
            "status": "verified_radar004",
            "title": p["title"],
            "authors": p["authors"],
            "venue": p["venue"],
            "year": p["year"],
            "paper_url": p["paper_url"],
            "code_url": p.get("code_url", ""),
            "dataset_url": p.get("dataset_url", ""),
            "discovery_source": "radar004_adversarial_primary_audit",
            "discovery_category": p["discovery_category"],
            "icml_track": p["icml_track"],
            "original_domain": p["domain"],
            "epistemic_themes": p["themes"],
            "scientific_problem": p["abstract"],
            "method": contrib,
            "reported_contribution": contrib,
            "connection_to_our_research": conn_text,
            "transfer_hypothesis": conn_text,
            "proposed_minimal_experiment": exp_text,
            "alternative_interpretation": "Adversarial baseline / constraint check — may bound or dominate EPISTEMIC rather than supporting it.",
            "evidence_status": p["evidence_level"],
            "implementation_feasibility": "high" if sc[4] >= 4 else "moderate",
            "scientific_priority": prio,
            "scores": scores_dict,
            "pareto_optimal": True if prio in ("CRITICAL", "HIGH") else False,
        }
        new_opp_cards.append(card)
        conn.execute(
            "INSERT OR REPLACE INTO opportunities (opportunity_id, paper_id, status, card_json) VALUES (?, ?, ?, ?)",
            (opp_id, pid, "verified_radar004", json.dumps(card)),
        )
        conn.execute(
            """
            INSERT OR REPLACE INTO qualifications (
                paper_id, relevance, transferability, novelty_to_us, scientific_usefulness,
                feasibility, evidence_confidence, contradictory_value, experimental_usefulness,
                theoretical_usefulness, justifications_json, pareto_optimal, distractor_risk,
                recommended_action, qualified_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid, sc[0], sc[1], sc[2], sc[3], sc[4], sc[5], sc[6], sc[7], sc[8],
                json.dumps({"summary": conn_text, "campaign": CAMPAIGN}),
                1 if prio in ("CRITICAL", "HIGH") else 0,
                "low",
                "incorporate_in_radar004_handoff" if prio in ("CRITICAL", "HIGH") else "monitor_literature",
                NOW_ISO,
            ),
        )
        conn.execute(
            """
            INSERT OR REPLACE INTO representations (
                paper_id, research_question, scientific_uncertainty, hypothesis_tested,
                methodology, learning_objective, measurement_observed, measurement_latent,
                measurement_assumptions, independent_outcome_verification, failure_mechanism,
                failure_conditions, transferable_component, evidence_level, extractor_model, extracted_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pid, p["abstract"][:280], conn_text[:280], contrib[:280], contrib[:280],
                p["domain"], "Primary text equations/theorems verified", "Structural model adequacy / decision regret",
                "Verified from primary paper assumptions", "Independent primary-text verification (not reproduced)",
                "Misspecification / utility shift / optional-stopping failure",
                "Violated core theorem assumptions", exp_text, p["evidence_level"],
                "gemini_neon_radar004", NOW_ISO,
            ),
        )

    # Insert new graph nodes & edges (bridges + verified citations)
    for p in NEW_PAPERS:
        conn.execute(
            "INSERT OR IGNORE INTO graph_nodes (node_id, node_type, label, domain, metadata_json) VALUES (?, ?, ?, ?, ?)",
            (p["paper_id"], "paper", p["title"], p["domain"], json.dumps({"campaign": CAMPAIGN, "year": p["year"]})),
        )

    for b in NEW_BRIDGES:
        conn.execute(
            """
            INSERT OR REPLACE INTO graph_edges (
                edge_id, source_node_id, target_node_id, relation_type, provenance,
                explanation, evidence_level, metadata_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                b["bridge_id"], b["source_paper_id"], b["target_paper_id"],
                "cross_domain_bridge", b["provenance"], b["explanation"],
                "full_paper_inspected", json.dumps(b),
            ),
        )

    for eid, src, tgt, rel, prov, expl in VERIFIED_EDGES:
        conn.execute(
            """
            INSERT OR REPLACE INTO graph_edges (
                edge_id, source_node_id, target_node_id, relation_type, provenance,
                explanation, evidence_level, metadata_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                eid, src, tgt, rel, prov, expl, "full_paper_inspected",
                json.dumps({"campaign": CAMPAIGN}),
            ),
        )

    for s in NEW_SYNTHESES:
        conn.execute(
            "INSERT OR REPLACE INTO syntheses (synthesis_id, title, plausibility_assessment, synthesis_json) VALUES (?, ?, ?, ?)",
            (s["synthesis_id"], s["title"], s["plausibility_assessment"], json.dumps(s)),
        )

    conn.commit()

    # Run integrity checks
    fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
    dup_norms = conn.execute("SELECT norm_title, COUNT(*) FROM papers GROUP BY norm_title HAVING COUNT(*) > 1").fetchall()
    totals = {
        "papers": conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0],
        "full_paper_inspected": conn.execute("SELECT COUNT(*) FROM papers WHERE evidence_level='full_paper_inspected'").fetchone()[0],
        "opportunities": conn.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0],
        "qualifications": conn.execute("SELECT COUNT(*) FROM qualifications").fetchone()[0],
        "representations": conn.execute("SELECT COUNT(*) FROM representations").fetchone()[0],
        "syntheses": conn.execute("SELECT COUNT(*) FROM syntheses").fetchone()[0],
        "workshops": conn.execute("SELECT COUNT(*) FROM workshops").fetchone()[0],
        "paper_events": conn.execute("SELECT COUNT(*) FROM paper_events").fetchone()[0],
        "graph_nodes": conn.execute("SELECT COUNT(*) FROM graph_nodes").fetchone()[0],
        "graph_edges": conn.execute("SELECT COUNT(*) FROM graph_edges").fetchone()[0],
        "cross_domain_bridges": conn.execute("SELECT COUNT(*) FROM graph_edges WHERE relation_type='cross_domain_bridge'").fetchone()[0],
        "verified_citation_or_authorship_edges": conn.execute("SELECT COUNT(*) FROM graph_edges WHERE provenance IN ('verified_citation','verified_authorship')").fetchone()[0],
        "feedback_events": conn.execute("SELECT COUNT(*) FROM feedback_events").fetchone()[0],
        "rejected_candidates": conn.execute("SELECT COUNT(*) FROM rejected_candidates").fetchone()[0],
        "foreign_key_errors": len(fk_errors),
        "duplicate_norm_titles": len(dup_norms),
    }

    assert totals["foreign_key_errors"] == 0, f"FK errors: {fk_errors}"
    assert totals["duplicate_norm_titles"] == 0, f"Duplicate norm_titles: {dup_norms}"

    # Export all 9 required machine-readable files in results/RADAR-004/
    def write_jsonl(path: Path, items: list[dict]) -> None:
        with path.open("w", encoding="utf-8") as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")

    write_jsonl(OUT_DIR / "opportunity_cards.jsonl", new_opp_cards)
    write_jsonl(OUT_DIR / "scientific_bridges.jsonl", NEW_BRIDGES)
    write_jsonl(OUT_DIR / "multi_paper_syntheses.jsonl", NEW_SYNTHESES)
    write_jsonl(OUT_DIR / "theorem_assumption_matrix.jsonl", THEOREM_MATRIX)
    write_jsonl(OUT_DIR / "dataset_registry.jsonl", DATASET_REGISTRY_R4)
    write_jsonl(OUT_DIR / "novelty_threats.jsonl", NOVELTY_THREATS_R4)
    write_jsonl(OUT_DIR / "method_implementation_contracts.jsonl", IMPLEMENTATION_CONTRACTS)
    write_jsonl(OUT_DIR / "theoretical_corrections.jsonl", THEORETICAL_CORRECTIONS)

    # Re-export full reconciled research/RESEARCH_OPPORTUNITIES.jsonl (all 99 cards!)
    all_opps = [
        json.loads(r[0])
        for r in conn.execute("SELECT card_json FROM opportunities ORDER BY opportunity_id ASC").fetchall()
    ]
    write_jsonl(RESEARCH_DIR / "RESEARCH_OPPORTUNITIES.jsonl", all_opps)

    audit_payload = {
        "campaign": CAMPAIGN,
        "executed_at": NOW_ISO,
        "git_base_commit": "22d7468e1ec61396f2327ac8f4993a7a499287fc",
        "preserved_commits": {
            "radar-001": "12a2832c3d1c6bde4c8ff969f5170be245320dbb",
            "radar-002": "c4be6ac01f57a264795090e2b2177fa09528c486",
            "radar-003": "22d7468e1ec61396f2327ac8f4993a7a499287fc",
        },
        "epistemic_evidence_milestone": "0b9473d015a7934738725c08e933afdd42fe896c",
        "parallel_codex_commission": "EAR002-EA007E-001 (independent, non-duplicated, outcomes NOT assumed)",
        "cpu_budget_policy": "Artificial cumulative CPU-core-hour ceiling removed by PI; actual resource accounting retained.",
        "radar004_additions": {
            "new_papers_ingested": len(NEW_PAPERS) - 1,
            "existing_papers_upgraded_to_full_text": 1,
            "new_full_text_papers_inspected": sum(1 for p in NEW_PAPERS if p["evidence_level"] == "full_paper_inspected"),
            "new_opportunity_cards": len(new_opp_cards),
            "new_cross_domain_bridges": len(NEW_BRIDGES),
            "new_verified_edges": len(VERIFIED_EDGES),
            "new_syntheses": len(NEW_SYNTHESES),
            "theorem_matrix_entries": len(THEOREM_MATRIX),
            "dataset_cards_qualified": len(DATASET_REGISTRY_R4),
            "novelty_threats_logged": len(NOVELTY_THREATS_R4),
            "implementation_contracts": len(IMPLEMENTATION_CONTRACTS),
            "theoretical_corrections_logged": len(THEORETICAL_CORRECTIONS),
        },
        "database_totals_verified": totals,
        "verified_external_checksums": {
            "a_coinflip_judge_data.csv": "9a14155ecca058264fbce0ec1b53277d46d6cc37578aac82796ba942a0c95aed",
            "JudgeStressTest.csv": "a09b17d1aae29231bd41f4e7c8b9d083698443cc0c0cb4398409ced73c39c13b",
            "ReliableBench.csv": "ae38017cf54ae637fcba6f85a4cdc36058807081083f0e6c7fadabdb7f25455c",
            "SchwinnL_LLMJudgeReliability_commit": "ca08b287afc57381d657d649eff50273cf80bb10",
        },
        "deliverables_checklist": {
            "markdown_reports": [
                "RADAR004_DISCOVERY_REPORT.md",
                "RADAR004_ARED_STRONGEST_COMPARATOR.md",
                "RADAR004_OBJECTIVE_TRANSFER_FOUNDATIONS.md",
                "RADAR004_MODULAR_INFERENCE_AND_STRUCTURAL_RELIABILITY.md",
                "RADAR004_MODEL_CRITICISM_AND_FALSIFICATION.md",
                "RADAR004_THEORETICAL_CORRECTION_AUDIT.md",
                "RADAR004_EXTERNAL_MEASUREMENT_RECONCILIATION.md",
                "RADAR004_BENCHMARK_IMPLEMENTATION_CARDS.md",
                "RADAR004_JOINT_IDENTIFICATION_FRONTIER.md",
                "RADAR004_ICML_ADVERSARIAL_REVIEW.md",
                "RADAR004_SCIENTIFIC_MEDITATIONS.md",
                "RADAR004_EPISTEMIC_TRANSFER_BRIEF.md",
            ],
            "machine_readable_files": [
                "opportunity_cards.jsonl",
                "scientific_bridges.jsonl",
                "multi_paper_syntheses.jsonl",
                "theorem_assumption_matrix.jsonl",
                "dataset_registry.jsonl",
                "novelty_threats.jsonl",
                "method_implementation_contracts.jsonl",
                "theoretical_corrections.jsonl",
                "exploration_audit.json",
            ],
        },
    }
    (OUT_DIR / "exploration_audit.json").write_text(json.dumps(audit_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("RADAR-004 INGESTION & EXPORT COMPLETE!")
    print(json.dumps(totals, indent=2))
    conn.close()


if __name__ == "__main__":
    main()
