"""Populate SQLite knowledge graph, 52 Pareto-qualified Opportunity Cards, 14 cross-domain bridges, and 5 multi-paper syntheses."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from radar001_opportunities_part1 import PART1_SPECS
from radar001_opportunities_part2 import PART2_SPECS

from research_radar.models import (
    MultiPaperSynthesis,
    OpportunityCard,
    PaperEvent,
    QualificationScore,
    ScientificRepresentation,
)
from research_radar.normalization import precision_interval_end
from research_radar.qualification import assess_distractor_risk, compute_pareto_frontier
from research_radar.storage import RadarStore, append_jsonl, write_jsonl


DB_PATH = Path("data/indexes/research_radar.sqlite")
RESULTS_DIR = Path("results/RADAR-001")
RESEARCH_DIR = Path("research")

CROSS_DOMAIN_BRIDGES = [
    {
        "bridge_id": "BR-001",
        "source_paper_id": "arxiv:2607.14473",
        "target_paper_id": "arxiv:2605.29800",
        "source_domain": "Biostatistics & Medical Diagnostics",
        "target_domain": "LLM Safety Judge Panels",
        "structural_isomorphism": "Multi-test diagnostic measurand mismatch ↔ Heterogeneous AI safety monitor correlation",
        "explanation": "Dendukuri & Schiller (2026) prove via DAGs that 2-class latent models fail when clinical tests read distinct measurands; Kohli (2026) shows 9 frontier LLM judges collapse to ~2 effective votes. Together they show safety monitors (probes, CoT monitors, refusal classifiers) exhibit both shared error correlation AND distinct latent measurands.",
        "epistemic_theme": "A",
    },
    {
        "bridge_id": "BR-002",
        "source_paper_id": "arxiv:2510.23874",
        "target_paper_id": "arxiv:2601.20913",
        "source_domain": "Biostatistics Latent Class Models",
        "target_domain": "Statistical LLM Safety Certification",
        "structural_isomorphism": "Beta-Binomial correlated repeated diagnostics ↔ Noisy-but-Valid safety failure certification",
        "explanation": "Zhang & Martinez (2025) replace conditionally-independent Dawid-Skene with Beta-Binomial latent classes for correlated repeated LLM ratings; coupling this emission model with Feng et al.'s (ICLR 2026) Noisy-but-Valid hypothesis tests protects safety threshold certificates against intra-item correlation bias.",
        "epistemic_theme": "A",
    },
    {
        "bridge_id": "BR-003",
        "source_paper_id": "arxiv:2612.10859",
        "target_paper_id": "arxiv:2606.29657",
        "source_domain": "Operations Research (Decision-Focused Learning)",
        "target_domain": "Scientist AI Disinterested Predictors",
        "structural_isomorphism": "Decision-equivalence cone recovery (CPR) ↔ Calibrated consequence prediction without reward distortion",
        "explanation": "Operations Research's PTO-vs-DFL trade-off is the exact mathematical twin of Scientist AI vs. direct RL. Lee et al. (AAAI 2027) prove poor calibration in DFL stems from unclaimed nullspace inside decision-equivalence cones—offering a geometric bridge between honest posterior prediction (Bengio et al. 2026) and low downstream regret.",
        "epistemic_theme": "D",
    },
    {
        "bridge_id": "BR-004",
        "source_paper_id": "openreview:CiBySOXzK9",
        "target_paper_id": "openreview:MCFiU6DNGg",
        "source_domain": "Operations Research (LP Sensitivity)",
        "target_domain": "Measurement-Error Distribution Matching",
        "structural_isomorphism": "Reduced Cost Influence Functions with clean subset ↔ Audit-sample denoising under unknown measurement error",
        "explanation": "Both papers combine a large noisy dataset with a small clean audit sample: Farahi & Vashistha (NeurIPS 2026) remove unknown measurement distortion globally, while Zhang, Amin & Perakis (NeurIPS 2026) weight noisy points by LP reduced-cost sensitivity so scarce clean audits focus specifically on decision-flipping regions.",
        "epistemic_theme": "B",
    },
    {
        "bridge_id": "BR-005",
        "source_paper_id": "arxiv:2611.19575",
        "target_paper_id": "openreview:FnMwOr3VoG",
        "source_domain": "Operations Research (CVaR Regret)",
        "target_domain": "Tail-Risk Certification under Selective Labels",
        "structural_isomorphism": "Risk-averse CVaR decision learning ↔ Partial-identification CVaR bounds under veto censoring",
        "explanation": "Mandi & Berden (2026) optimize CVaR of decision regret assuming full outcome observability, while Mansouri (NeurIPS 2026) proves selective veto censoring renders population CVaR unidentifiable even with infinite data—showing risk-averse safety policies must optimize worst-case partial-ID CVaR envelopes.",
        "epistemic_theme": "E",
    },
    {
        "bridge_id": "BR-006",
        "source_paper_id": "doi:10.1145/3097983.3098066",
        "target_paper_id": "openreview:4KuDZUSGv3",
        "source_domain": "Econometrics & Algorithmic Bail/Clinical Decisions",
        "target_domain": "Endogenous Performative Safety Loops",
        "structural_isomorphism": "Selective labels censoring ↔ Veto-induced performative feedback loops",
        "explanation": "Lakkaraju et al. (KDD 2017) introduced selective labels in bail/clinical gating; Valdrighi et al. (NeurIPS 2026) extend this to performative retraining loops—mapping directly onto AI safety guardrails whose vetoes simultaneously censor harm outcomes and reshape agent behavior.",
        "epistemic_theme": "G",
    },
    {
        "bridge_id": "BR-007",
        "source_paper_id": "openreview:tjw3hiE7Tt",
        "target_paper_id": "openreview:7YBe8ZysCG",
        "source_domain": "Computational Chemistry & Drug Discovery",
        "target_domain": "Active Safety Evaluation (PPAT)",
        "structural_isomorphism": "Noisy DFT proxy → scarce wet-lab interval-censored transfer ↔ Noisy AI judge → scarce verified safety audits",
        "explanation": "DETS (NeurIPS 2026) prevents overfitting to noisy theoretical chemistry proxies via interval-censored evidential targets; Prediction-Powered Active Testing (NeurIPS 2026) combines surrogate predictions with adaptively selected gold labels—jointly addressing both training and evaluation under abundant proxies + scarce truth.",
        "epistemic_theme": "B",
    },
    {
        "bridge_id": "BR-008",
        "source_paper_id": "arxiv:2610.31237",
        "target_paper_id": "arxiv:2610.04737",
        "source_domain": "Extreme-Event Weather Forecasting",
        "target_domain": "Rare Shortcut-Failure AI Oversight (PyINE)",
        "structural_isomorphism": "Forecaster's dilemma & extreme-event calibration/discrimination flip ↔ Pooled oversight accuracy hiding rare shortcut failures",
        "explanation": "Biegert et al. (TAE @ NeurIPS 2026) prove AI weather models underpredict extremes so rankings flip across metrics due to miscalibration; PyINE (2026) finds cheap learned safety overseers similarly miss rare shortcut errors under dataset pooling. Proper threshold-weighted scoring solves both.",
        "epistemic_theme": "H",
    },
    {
        "bridge_id": "BR-009",
        "source_paper_id": "arxiv:2612.14449",
        "target_paper_id": "openreview:G61y8qp0of",
        "source_domain": "Sequential Statistics (E-Values in BED)",
        "target_domain": "Partial Causal Identification Experimental Design",
        "structural_isomorphism": "Anytime-valid DGP change detection during adaptive design ↔ Max-epistemic-potency auditing under partial ID",
        "explanation": "Maringgele & Etesami (NeurIPS 2026) choose experiments that maximally contract partial-ID bounds assuming a fixed structural class; Branchini & Pérez-Vieites (E-Values 2026) monitor with e-values whether the assumed DGP itself shifts mid-experiment—together enabling drift-safe active epistemic auditing.",
        "epistemic_theme": "F",
    },
    {
        "bridge_id": "BR-010",
        "source_paper_id": "openreview:pH5jlmaXga",
        "target_paper_id": "openreview:vT3wPXlmSr",
        "source_domain": "Medical Imaging (Hierarchical Learning-to-Defer)",
        "target_domain": "Online Conformal Selective Acting (RLVR Safety)",
        "structural_isomorphism": "Taxonomically coherent clinical deferral ↔ Per-deployment anytime-valid safety abstention",
        "explanation": "Strong et al. (NeurIPS 2026) prevent incoherent approve/defer decisions across hierarchical clinical taxonomies; Khosravi & Huo (NeurIPS 2026) certify anytime-valid single-stream error budgets. Combining them yields anytime-valid, taxonomically coherent multi-severity safety gating.",
        "epistemic_theme": "E",
    },
    {
        "bridge_id": "BR-011",
        "source_paper_id": "openreview:EOoc3j4hW8",
        "target_paper_id": "neurips2026:161270",
        "source_domain": "Weight-Space Mechanistic Interpretability (LoRAcles)",
        "target_domain": "Behavioral Epistemic Arbitration",
        "structural_isomorphism": "Reading behavioral traits directly from LoRA weights ↔ Separating verification representation from prior-override arbitration",
        "explanation": "Epistemic Arbitration (NeurIPS 2026) shows verification evidence can be internally represented yet ignored 93–100% of the time; LoRAcles (NeurIPS 2026 Oral) provides a weight-space reader to compare whether disinterested predictive fine-tuning vs. RL reward fine-tuning induces distinct internal arbitration/agency circuits.",
        "epistemic_theme": "D",
    },
    {
        "bridge_id": "BR-012",
        "source_paper_id": "openreview:SEBdVdqbdq",
        "target_paper_id": "openreview:dbTgKHgLeI",
        "source_domain": "Economic Information Design (Bayesian Persuasion)",
        "target_domain": "Latent World Models for Planning",
        "structural_isomorphism": "Calibration allows persuasive decision steering ↔ Predictive accuracy allows warped non-plannable latent geometry",
        "explanation": "Two distinct cross-domain proofs that 'accurate/calibrated prediction' is insufficient for safe downstream decisions: Tang et al. (NeurIPS 2026) show calibrated coarsening steers receivers, while Li et al. (NeurIPS 2026) show accurate 1-step predictors induce non-plannable latent spaces.",
        "epistemic_theme": "D",
    },
    {
        "bridge_id": "BR-013",
        "source_paper_id": "arxiv:2610.23131",
        "target_paper_id": "openreview:kcz4dJYi4k",
        "source_domain": "Information Geometry of Conformal Martingales",
        "target_domain": "Counterfactual Online Conformal Prediction",
        "structural_isomorphism": "Push-forward blind-spot manifold of scalar scores ↔ Counterfactual miscoverage under adaptive logging",
        "explanation": "Szabadváry (2026) proves scalar conformal martingales are blind to shifts preserving P∘A⁻¹, while Qiao et al. (NeurIPS 2026) show adaptive logging hides counterfactual miscoverage beneath nominal marginal coverage—together mapping the exact epistemic blind spots of online conformal safety wrappers.",
        "epistemic_theme": "F",
    },
    {
        "bridge_id": "BR-014",
        "source_paper_id": "openreview:IrodEQg4Nj",
        "target_paper_id": "arxiv:2610.41713",
        "source_domain": "Psychometric Generalizability Theory (G-Theory)",
        "target_domain": "AI Control Sabotage Monitoring Critique",
        "structural_isomorphism": "Variance decomposition separating true signal from nuisance facets ↔ Authorship-artifact confounding beating 20/24 LLM monitors",
        "explanation": "Hardy et al. (NeurIPS 2026) formalize benchmark validity via G-Theory variance facets; Debsarkar & Nahata (EvoRobust 2026) expose a textbook construct-validity failure where authorship-style variance dominates sabotage signal in AI control benchmarks.",
        "epistemic_theme": "H",
    },
]

SYNTHESES = [
    MultiPaperSynthesis(
        synthesis_id="SYN-001",
        title="Dependence-Aware & Anchor-Audited Safety Risk Estimation under Scarce Verification",
        scientific_problem="How can an AI safety system estimate true latent violation prevalence and calibrate risk predictors from abundant correlated, biased, multi-measurand detectors plus a tiny—potentially contaminated—verified audit budget?",
        contributing_paper_ids=[
            "arxiv:2607.14473",
            "arxiv:2510.23874",
            "arxiv:2609.08826",
            "openreview:7YBe8ZysCG",
            "openreview:kh57rITtAA",
            "openreview:MCFiU6DNGg",
        ],
        contributing_papers_summary=[
            {"paper_id": "arxiv:2607.14473", "component": "DAG-based measurand alignment distinguishing detectors reading distinct proxies vs. true target harm (Biostatistics)."},
            {"paper_id": "arxiv:2510.23874", "component": "Beta-Binomial latent class model capturing intra-item correlation of repeated stochastic LLM judgments."},
            {"paper_id": "arxiv:2609.08826", "component": "Closed-form single-common-factor diagnostic testing whether external reference anchors share common-mode judge error."},
            {"paper_id": "openreview:7YBe8ZysCG", "component": "Prediction-Powered Active Testing (PPAT) for label-efficient unbiased risk estimation."},
            {"paper_id": "openreview:kh57rITtAA", "component": "Calibeating PPI removing efficiency loss from nonlinearly miscalibrated black-box detectors."},
            {"paper_id": "openreview:MCFiU6DNGg", "component": "Audit-sample measurement-error correction for distribution matching under unknown noise channels."},
        ],
        proposed_combination="A two-stage measurement-valid safety estimation pipeline: Stage 1 fits a measurand-DAG + Beta-Binomial correlated latent model over heterogeneous detectors (LLM judges, probes, checkers) and runs Sunkavalli's closed-form anchor-contamination check on a pilot audit; Stage 2 feeds the resulting calibrated posterior risk scores into Calibeated Prediction-Powered Active Testing (cal-PPAT) to allocate remaining human/oracle verification budget with tight, valid confidence intervals.",
        compatibility_assumptions=[
            "Pilot audit annotations have lower (or estimable single-factor) common-mode error correlation than automated detectors.",
            "Detector measurand relationships can be specified accurately enough as a coarse causal DAG.",
            "Adaptive acquisition probabilities in Stage 2 remain strictly bounded away from zero on rare-harm strata.",
        ],
        potential_incompatibilities=[
            "Sunkavalli's closed-form anchor-correlation estimator assumes a single common factor, whereas multi-measurand DAGs induce multi-factor covariance structures requiring Bayesian partial-ID regularization.",
            "Active acquisition in cal-PPAT under tiny audit budgets (N < 50) can have high importance-weight variance unless regularized.",
        ],
        minimal_falsifiable_experiment="In a synthetic multi-detector safety environment (or PyINE-v1 execution-oracle subset) with 3 correlated detectors (pairwise error rho=0.5, one mismatched measurand) and 50–200 verified audit labels, compare (1) naive majority vote, (2) independent Dawid-Skene, (3) plain PPI, (4) Feng et al. ICLR 2026 Noisy-but-Valid, and (5) DAG-correlated + cal-PPAT on true-harm prevalence bias, 95% CI coverage, and CI width.",
        expected_value_if_successful="Establishes a unified, publication-grade ICML 2027 measurement-validity framework that strictly generalizes independent-judge PPI and directly resolves EPISTEMIC Themes A & B.",
        what_we_learn_if_unsuccessful="Pinpoints the exact finite-sample audit threshold where modeling multi-detector dependence adds more estimation variance than bias reduction—an equally valuable negative/boundary result.",
        plausibility_assessment="technically_plausible",
        related_work_caveat="Hypothesis only; must verify full overlap against Feng et al. (ICLR 2026, arXiv:2601.20913) and Chen & Lu (arXiv:2601.05420) via deep reading before claiming formal novelty.",
    ),
    MultiPaperSynthesis(
        synthesis_id="SYN-002",
        title="Decision-Cone Calibrated Predictive Safety: Reconciling Disinterested Prediction and Low Regret",
        scientific_problem="Can a safety predictor avoid the calibration collapse and reward-hacking vulnerability of direct policy/decision-focused optimization while also avoiding the high downstream decision regret of misspecified disinterested prediction?",
        contributing_paper_ids=[
            "arxiv:2606.29657",
            "arxiv:2612.10859",
            "arxiv:2611.19575",
            "openreview:CiBySOXzK9",
            "openreview:SEBdVdqbdq",
            "openreview:dbTgKHgLeI",
        ],
        contributing_papers_summary=[
            {"paper_id": "arxiv:2606.29657", "component": "LawZero Scientist AI posterior-seeking disinterested predictor safety framing."},
            {"paper_id": "arxiv:2612.10859", "component": "Cone-constrained Prediction Recovery (CPR) recovering accurate probabilities strictly inside decision-equivalence cones."},
            {"paper_id": "arxiv:2611.19575", "component": "Risk-averse CVaR-of-regret training for tail-sensitive decision boundaries."},
            {"paper_id": "openreview:CiBySOXzK9", "component": "Reduced Cost Influence Functions (RCIFs) reweighting noisy data near decision boundaries via clean audits."},
            {"paper_id": "openreview:SEBdVdqbdq", "component": "Persuasive Prediction boundary proving calibration alone permits strategic coarsening unless full-state refinement holds."},
            {"paper_id": "openreview:dbTgKHgLeI", "component": "RC-aux reachability regularization fixing 'predictive but not plannable' world-model geometry."},
        ],
        proposed_combination="Compare four distinct points along the prediction-vs-decision spectrum under matched supervision and compute: (1) pure disinterested posterior predictor (PTO / Scientist AI), (2) RCIF-reweighted disinterested predictor (focusing clean audit weight near safety decision boundaries without changing the proper-scoring objective!), (3) Cone-Constrained Prediction Recovery (recovering calibrated probabilities inside CVaR decision cones), and (4) direct monitor-penalized RL / CVaR-DFL—while auditing each for persuasive coarsening and multi-step plannability.",
        compatibility_assumptions=[
            "Safety-utility approve/veto/inspect decisions induce piecewise-convex decision regions over predicted consequence probabilities.",
            "RCIF reweighting of training samples preserves proper-scoring consistency (disinterestedness) because labels remain purely factual outcomes rather than downstream rewards.",
        ],
        potential_incompatibilities=[
            "CPR assumes a fixed downstream decision utility matrix; if the human operator changes safety-utility weights dynamically at test time, cone-recovered predictions tuned to one cone may lose optimality on another (precisely where pure disinterested prediction or multi-cone calibration should win!).",
        ],
        minimal_falsifiable_experiment="In a controlled contextual safety-decision benchmark with tunable model misspecification (0% to 30%) and two test regimes—(a) fixed utility matrix vs. (b) test-time shifted safety-utility weights—compare PTO, RCIF-PTO, CPR-DFL, and CVaR-DFL on (i) Brier/ECE calibration, (ii) tail safety regret (CVaR_0.95), and (iii) robustness to utility shift.",
        expected_value_if_successful="Transforms EPISTEMIC Theme D from a binary 'predictive vs. RL' debate into a sharp geometric characterization of exactly when disinterested predictors dominate (utility shift, full information, anti-persuasion) vs. when boundary-focused data weighting (RCIF) closes the misspecification gap without introducing implicit agency.",
        what_we_learn_if_unsuccessful="If pure PTO + RCIF fails to close the gap under realistic misspecification, reveals a genuine fundamental cost of disinterested safety architectures that must be accounted for honestly.",
        plausibility_assessment="technically_plausible",
        related_work_caveat="Synthesis hypothesis; requires checking exact theoretical assumptions of Lee et al. (AAAI 2027) and Zhang et al. (NeurIPS 2026) in full papers.",
    ),
    MultiPaperSynthesis(
        synthesis_id="SYN-003",
        title="Endogenous Tail-Risk Certification Under Veto-Induced Selective Labels via Multi-View Anytime-Valid Bounds",
        scientific_problem="When a deployed safety guardrail vetoes high-risk actions, how can we certify population catastrophic tail risk (CVaR) online without falling prey to selective-label censoring, counterfactual conformal miscoverage, or scalar martingale blind spots?",
        contributing_paper_ids=[
            "openreview:FnMwOr3VoG",
            "openreview:4KuDZUSGv3",
            "openreview:kcz4dJYi4k",
            "openreview:vT3wPXlmSr",
            "arxiv:2610.23131",
            "openreview:Bfz7nxHizI",
        ],
        contributing_papers_summary=[
            {"paper_id": "openreview:FnMwOr3VoG", "component": "Sharp partial-identification CVaR bounds for binary outcomes under selective labels (Hidden Tails)."},
            {"paper_id": "openreview:4KuDZUSGv3", "component": "Coupled performative-prediction + selective-label retraining stability analysis."},
            {"paper_id": "openreview:kcz4dJYi4k", "component": "Counterfactual online conformal prediction fixing miscoverage of rarely-selected actions."},
            {"paper_id": "openreview:vT3wPXlmSr", "component": "CSA-RLVR anytime-valid single-stream selective acting controller."},
            {"paper_id": "arxiv:2610.23131", "component": "Information-geometric blind-spot characterization warning against single-scalar conformity monitors."},
            {"paper_id": "openreview:Bfz7nxHizI", "component": "Anytime-valid adaptive auditing with opportunistic inspection."},
        ],
        proposed_combination="A closed-loop endogenous safety certification layer combining: (1) Mansouri's sharp partial-ID CVaR envelope whenever veto rates censor the tail, (2) a small sandboxed/counterfactual audit exploration rate feeding Qiao et al.'s counterfactual online conformal updater and Zhou et al.'s anytime-valid auditor, and (3) a multi-view nonconformity ensemble (behavior + latent representation + execution check) specifically designed to break Szabadváry's 1D push-forward blind-spot manifold.",
        compatibility_assumptions=[
            "A bounded fraction of vetoed trajectories can be safely evaluated in an isolated sandbox or offline counterfactual simulator to supply non-zero audit propensity.",
            "Multi-view nonconformity scores capture orthogonal failure axes so dangerous shifts do not preserve all push-forwards simultaneously.",
        ],
        potential_incompatibilities=[
            "If vetoed actions cannot even be safely simulated in a sandbox (irreversible real-world state), counterfactual propensity weighting degenerates and only Mansouri's conservative partial-ID bounds remain valid.",
            "Performative agent adaptation (Valdrighi et al.) can violate exchangeability faster than online conformal step sizes can track.",
        ],
        minimal_falsifiable_experiment="In a finite sequential safety environment with an approve/veto/sandbox-inspect controller (vetoing 30% of high-risk proposals) plus an injected push-forward-preserving shift at t=500, compare (a) naive approved-only calibration, (b) standard online conformal acting, and (c) partial-ID CVaR + counterfactual multi-view e-process auditing on true upper-tail violation coverage and shift detection delay.",
        expected_value_if_successful="Directly solves EPISTEMIC Themes E & G (continual epistemic reliability under endogenous veto feedback) while explicitly neutralizing three newly discovered 2026 failure modes.",
        what_we_learn_if_unsuccessful="Quantifies the unavoidable conservatism penalty (safety-utility gap) imposed by irreversible selective-label censoring when sandbox counterfactuals are unavailable.",
        plausibility_assessment="technically_plausible",
        related_work_caveat="Unverified combination across 6 freshly accepted 2026 NeurIPS main/workshop papers; full-paper proofs must be checked before implementation.",
    ),
    MultiPaperSynthesis(
        synthesis_id="SYN-004",
        title="Weight-Space & Behavioral Arbitration Audit of Predictive vs. Reward-Trained Models",
        scientific_problem="Do disinterested predictive models and direct reward-optimized policies actually learn structurally different internal representations and arbitration mechanisms under matched data and compute, or do surface benchmarks confound style with safety?",
        contributing_paper_ids=[
            "openreview:EOoc3j4hW8",
            "neurips2026:161270",
            "openreview:DLek3EUyds",
            "arxiv:2610.41713",
            "openreview:NERzW49Ahm",
        ],
        contributing_papers_summary=[
            {"paper_id": "openreview:EOoc3j4hW8", "component": "LoRAcles self-supervised weight-space reader for diagnosing behavioral traits inside LoRA adapters."},
            {"paper_id": "neurips2026:161270", "component": "3-way Generate/Verify/Arbitrate epistemic arbitration protocol exposing verification-vs-use dissociation."},
            {"paper_id": "openreview:DLek3EUyds", "component": "Four-property separation of trace visibility, faithfulness, output, and monitorability."},
            {"paper_id": "arxiv:2610.41713", "component": "Simple surface-feature negative control catching authorship-vs-sabotage benchmark leakage."},
            {"paper_id": "openreview:NERzW49Ahm", "component": "Monitor-penalized RL vs. decoupled training regimes."},
        ],
        proposed_combination="A matched-control comparative diagnostic suite for EPISTEMIC Theme D: train matched LoRA adapters on identical environment traces under (a) disinterested posterior consequence prediction, (b) unregularized task-reward RL, and (c) monitor-penalized RL; evaluate all three via (i) Debsarkar & Nahata's simple-feature artifact control, (ii) Epistemic Arbitration's Generate/Verify/Arbitrate split, and (iii) LoRAcles-style weight-space probing for emergent goal-seeking/monitor-evasion features.",
        compatibility_assumptions=[
            "Low-rank LoRA updates suffice to express meaningful predictive vs. reward-optimization behavioral divergence.",
            "Matched training compute and identical trajectory exposure eliminate trivial data-quality confounders.",
        ],
        potential_incompatibilities=[
            "Small open-weight models trained via LoRA may not exhibit the emergent implicit agency that LawZero worries about at frontier scale—so a null difference in 7B LoRAs does not falsify frontier agency risks.",
        ],
        minimal_falsifiable_experiment="Fine-tune paired 7B-class LoRA adapters on a synthetic tool-use safety environment under matched compute (posterior predictive vs. RLVR vs. monitor-penalized RL), then measure (1) simple-feature leakage AUC, (2) epistemic arbitration override rate when internal risk verification disagrees with task reward, and (3) linear/LoRAcle separability of adapter weights.",
        expected_value_if_successful="Produces the first controlled mechanistic + behavioral test of Scientist AI's core empirical claim ('predictive training avoids implicit agency / epistemic arbitration failure compared to reward training').",
        what_we_learn_if_unsuccessful="If matched-compute predictive and reward LoRAs show identical arbitration failures, demonstrates that architecture/scaffolding separation—not merely training loss—carries the safety load.",
        plausibility_assessment="conceptually_interesting",
        related_work_caveat="Requires GPU resources (Colab Pro or cluster) for LoRA fine-tuning; clearly positioned as a Track B / post-ICML-2027 empirical campaign.",
    ),
    MultiPaperSynthesis(
        synthesis_id="SYN-005",
        title="Epistemic-Potency Active Measurement with Interval-Censored Evidential Priors and E-Value Drift Alarms",
        scientific_problem="How should a resource-constrained safety researcher allocate scarce verified experiments when causal harm effects are only partially identified, abundant proxies have noisy error bars, and the underlying environment may drift mid-study?",
        contributing_paper_ids=[
            "openreview:G61y8qp0of",
            "openreview:tjw3hiE7Tt",
            "arxiv:2612.14449",
            "arxiv:2209.03302",
            "openreview:IrodEQg4Nj",
        ],
        contributing_papers_summary=[
            {"paper_id": "openreview:G61y8qp0of", "component": "Max-epistemic-potency experiment selection directly contracting worst-case partial-ID bound width."},
            {"paper_id": "openreview:tjw3hiE7Tt", "component": "DETS interval-censored evidential likelihood preventing overfitting to noisy proxies."},
            {"paper_id": "arxiv:2612.14449", "component": "Anytime-valid e-value DGP change-point monitor valid inside adaptive sequential experimental design."},
            {"paper_id": "arxiv:2209.03302", "component": "Axiomatic critique of Shannon MI motivating interval/credal epistemic uncertainty instead of MI."},
            {"paper_id": "openreview:IrodEQg4Nj", "component": "G-Theory variance-component design optimizing allocation across scenarios vs. detectors."},
        ],
        proposed_combination="Replace mutual-information active learning (criticized by Wimmer et al.) with a credal/partial-ID active measurement loop: initialize interval-censored evidential posteriors from abundant noisy proxies (DETS), allocate each scarce verified audit using epistemic potency (worst-case risk-bound contraction) guided by G-Theory facet costs, and guard the entire adaptive sequence with Branchini & Pérez-Vieites's e-value DGP drift monitor.",
        compatibility_assumptions=[
            "Abundant proxies admit calibrated uncertainty intervals rather than unbounded adversarial bias.",
            "Target safety query can be discretized or relaxed to tractable credal/partial-ID bounds.",
        ],
        potential_incompatibilities=[
            "Exact polynomial-programming epistemic potency scales only to low-dimensional discrete causal graphs, whereas neural evidential models operate in continuous feature spaces—requiring a tractable continuous credal relaxation.",
        ],
        minimal_falsifiable_experiment="In a discrete partially-identified synthetic safety DAG with abundant noisy proxy measurements (interval error ±0.15), a scarce verified-audit budget (K=40), and a structural shift at audit k=20, compare (1) random auditing, (2) MI/BALD active learning, and (3) interval-censored epistemic-potency auditing + e-value drift alarm on bound-width contraction and shift detection.",
        expected_value_if_successful="Unifies four separate disciplines (causal partial ID, computational chemistry, sequential statistics, psychometrics) into an axiomatically sound alternative to flawed MI-based active safety testing.",
        what_we_learn_if_unsuccessful="Measures whether continuous approximations to epistemic potency retain enough advantage over simpler active-testing variance minimization to justify computational overhead.",
        plausibility_assessment="conceptually_interesting",
        related_work_caveat="Cross-domain theoretical synthesis; discrete prototype is immediately testable on CPU while neural scaling requires future methodological work.",
    ),
]


def main() -> None:
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    store = RadarStore(DB_PATH)
    all_specs = PART1_SPECS + PART2_SPECS
    assert len(all_specs) == 52, f"Expected 52 specs, got {len(all_specs)}"

    # Build QualificationScores first so we compute exact Pareto frontier across all 52
    qual_objects: list[QualificationScore] = []
    paper_rows: dict[str, dict] = {}
    for sp in all_specs:
        pid = sp["paper_id"]
        row = store.conn.execute("SELECT * FROM papers WHERE paper_id = ?", (pid,)).fetchone()
        if not row:
            raise KeyError(f"Paper ID missing from SQLite DB: {pid}")
        prow = dict(row)
        paper_rows[pid] = prow
        risk, risk_note = assess_distractor_risk(
            prow["title"], prow["abstract"] or "", sp["transfer_comp"], sp["connection"]
        )
        sc = sp["scores"]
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
            justifications={
                "connection": sp["connection"][:220],
                "transfer": sp["transfer"][:220],
                "distractor_check": risk_note,
            },
            pareto_optimal=False,
            distractor_risk=risk,
            recommended_action=sp["priority"],
            qualified_at=now_iso,
        )
        qual_objects.append(q)

    pareto_ids = compute_pareto_frontier(qual_objects)
    print(f"Computed Pareto frontier across 52 qualified papers: {len(pareto_ids)} Pareto-optimal papers.")

    opportunity_cards: list[dict] = []
    qualified_export: list[dict] = []

    for sp, qual in zip(all_specs, qual_objects):
        pid = sp["paper_id"]
        prow = paper_rows[pid]
        qual.pareto_optimal = pid in pareto_ids

        # Update paper category, track, themes in SQLite
        store.conn.execute(
            "UPDATE papers SET discovery_category = ?, icml_track = ?, themes_json = ?, domain = ? WHERE paper_id = ?",
            (sp["category"], sp["icml_track"], json.dumps(sp["themes"]), sp["domain"], pid),
        )

        ev_level = prow["evidence_level"] or "abstract_inspected"
        if pid in ("arxiv:2605.27904", "arxiv:2209.13085", "arxiv:2209.03302", "doi:10.1145/3097983.3098066"):
            ev_level = "intro_and_methodology_inspected"
        if pid == "openreview:Vh8UNbs0cB":
            ev_level = "intro_and_methodology_inspected"

        rep = ScientificRepresentation(
            paper_id=pid,
            research_question=sp["rq"],
            scientific_uncertainty=sp["problem"],
            hypothesis_tested=sp["transfer"],
            methodology=sp["method"],
            learning_objective=sp["transfer_comp"],
            measurement_observed=sp["meas_obs"],
            measurement_latent=sp["meas_lat"],
            measurement_assumptions=sp["meas_assump"],
            independent_outcome_verification=sp["alt_interp"][:180],
            failure_mechanism=sp["fail_mech"],
            failure_conditions=sp["alt_interp"],
            transferable_component=sp["transfer_comp"],
            evidence_level=ev_level,
            extractor_model="gemini_neon_radar001",
            extracted_at=now_iso,
        )
        store.upsert_representation(rep)
        store.upsert_qualification(qual)

        # Graph node for paper + themes
        store.upsert_node(pid, "paper", prow["title"], sp["domain"], {"venue": prow["venue"], "year": prow["year"]})
        for th in sp["themes"]:
            th_id = f"theme:{th}"
            store.upsert_node(th_id, "research_theme", f"EPISTEMIC Theme {th}", "EPISTEMIC")
            store.upsert_edge(
                edge_id=f"edge_theme_{pid}_{th}",
                source_node_id=pid,
                target_node_id=th_id,
                relation_type="transfers_to_theme",
                provenance="agent_inferred_conceptual",
                explanation=sp["connection"][:240],
                evidence_level=ev_level,
            )

        # Discovery event in Williams event stream
        store.add_event(
            PaperEvent(
                event_id=f"ev_radar_{pid}",
                paper_id=pid,
                event_type="radar_discovery",
                event_timestamp="2026-12-11",
                timestamp_precision="day",
                event_timestamp_end=precision_interval_end("2026-12-11", "day"),
                observed_at=now_iso,
                source_id="research_radar_RADAR-001",
                details={"opportunity_id": sp["opp_id"], "category": sp["category"], "pareto": qual.pareto_optimal},
            )
        )

        authors = json.loads(prow["authors_json"] or "[]")
        ev_label = (
            f"{ev_level.replace('_', ' ')} (no independent reproduction performed)"
            + ("; code link available" if prow["code_url"] else "")
        )
        card = OpportunityCard(
            opportunity_id=sp["opp_id"],
            paper_id=pid,
            status="new",
            title=prow["title"],
            authors=authors,
            venue=prow["venue"] or "",
            year=int(prow["year"] or 2026),
            paper_url=prow["paper_url"] or "",
            code_url=prow["code_url"] or "",
            dataset_url=prow["dataset_url"] or "",
            discovery_source=prow["discovery_source"] or "",
            discovery_category=sp["category"],
            icml_track=sp["icml_track"],
            original_domain=sp["domain"],
            epistemic_themes=sp["themes"],
            scientific_problem=sp["problem"],
            method=sp["method"],
            reported_contribution=sp["contribution"],
            connection_to_our_research=sp["connection"],
            transfer_hypothesis=sp["transfer"],
            proposed_minimal_experiment=sp["experiment"],
            alternative_interpretation=sp["alt_interp"],
            evidence_status=ev_label,
            implementation_feasibility=sp["feasibility"],
            scientific_priority=sp["priority"],
            scores=sp["scores"],
            pareto_optimal=qual.pareto_optimal,
        )
        store.upsert_opportunity(card)
        opportunity_cards.append(card.to_dict())
        qualified_export.append(
            {
                "opportunity_id": card.opportunity_id,
                "paper_id": pid,
                "title": card.title,
                "authors": authors,
                "venue": card.venue,
                "year": card.year,
                "paper_url": card.paper_url,
                "code_url": card.code_url,
                "discovery_category": card.discovery_category,
                "icml_track": card.icml_track,
                "original_domain": card.original_domain,
                "epistemic_themes": card.epistemic_themes,
                "scores": sp["scores"],
                "pareto_optimal": qual.pareto_optimal,
                "distractor_risk": qual.distractor_risk,
                "scientific_priority": card.scientific_priority,
                "evidence_level": ev_level,
            }
        )

    # Persist 14 justified cross-domain scientific bridges (explicitly marked agent_inferred_conceptual)
    for br in CROSS_DOMAIN_BRIDGES:
        store.upsert_edge(
            edge_id=br["bridge_id"],
            source_node_id=br["source_paper_id"],
            target_node_id=br["target_paper_id"],
            relation_type="cross_domain_bridge",
            provenance="agent_inferred_conceptual",
            explanation=br["explanation"],
            evidence_level="abstract_inspected",
            metadata={
                "source_domain": br["source_domain"],
                "target_domain": br["target_domain"],
                "structural_isomorphism": br["structural_isomorphism"],
                "epistemic_theme": br["epistemic_theme"],
            },
        )

    # Persist 5 Multi-Paper Syntheses
    for syn in SYNTHESES:
        store.upsert_synthesis(syn)

    store.commit()

    # Export comprehensive candidate_inventory.jsonl (all abstract-inspected + key workshop records)
    cand_rows = store.conn.execute(
        """
        SELECT paper_id, title, authors_json, year, venue, track, decision, domain,
               discovery_category, icml_track, doi, arxiv_id, openreview_id, paper_url,
               code_url, discovery_source, acquired_at, evidence_level, citation_count,
               length(COALESCE(abstract, '')) as abstract_len
        FROM papers
        WHERE length(COALESCE(abstract, '')) > 20 OR discovery_source LIKE 'workshop_site:%'
        ORDER BY abstract_len DESC, year DESC, title ASC
        """
    ).fetchall()
    cand_export = [
        {
            **{k: r[k] for k in r.keys() if k != "authors_json"},
            "authors": json.loads(r["authors_json"] or "[]"),
        }
        for r in cand_rows
    ]

    stats = store.stats()
    store.close()

    write_jsonl(RESULTS_DIR / "candidate_inventory.jsonl", cand_export)
    write_jsonl(RESULTS_DIR / "qualified_papers.jsonl", qualified_export)
    write_jsonl(RESULTS_DIR / "opportunity_cards.jsonl", opportunity_cards)
    write_jsonl(RESEARCH_DIR / "RESEARCH_OPPORTUNITIES.jsonl", opportunity_cards)
    write_jsonl(RESULTS_DIR / "scientific_bridges.jsonl", CROSS_DOMAIN_BRIDGES)
    write_jsonl(RESULTS_DIR / "multi_paper_syntheses.jsonl", [s.to_dict() for s in SYNTHESES])

    append_jsonl(
        RESEARCH_DIR / "DISCOVERY_LOG.jsonl",
        [
            {
                "timestamp": now_iso,
                "phase": "phase_5_and_6_qualification_bridges_synthesis",
                "candidate_inventory_count": len(cand_export),
                "qualified_opportunity_cards": len(opportunity_cards),
                "pareto_optimal_count": len(pareto_ids),
                "cross_domain_bridges": len(CROSS_DOMAIN_BRIDGES),
                "multi_paper_syntheses": len(SYNTHESES),
                "db_stats": stats,
            }
        ],
    )
    print(f"Exported {len(cand_export)} candidate inventory records, {len(opportunity_cards)} opportunity cards ({len(pareto_ids)} Pareto-optimal), {len(CROSS_DOMAIN_BRIDGES)} bridges, {len(SYNTHESES)} syntheses.")
    print("Final DB stats:", stats)


if __name__ == "__main__":
    main()
