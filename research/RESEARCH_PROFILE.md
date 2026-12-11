# Research Radar — Scientific Orientation Profile

**Profile Version:** 2.0 (Updated in RADAR-003)  
**Updated:** December 11, 2026  
**Principal Investigator:** Karim Ghandour  
**Scientific Director:** ChatGPT GPT-6.2  
**Research Discovery Engineer:** Gemini Neon  
**Related Research Program:** EPISTEMIC (Milestone `44e6e744d0d07ae969836f407d69ae5e352fc0b2`; read-only conceptual orientation—never clone, modify, or execute EPISTEMIC)

> This is a compact orientation profile, not a fixed agenda or a copy of EPISTEMIC experimental logs. Research Radar actively seeks contradictory findings, stronger classical baselines, novelty collisions, and structurally isomorphic methods outside explicit AI safety categories.

## Guiding Scientific Question (RADAR-003+)

> **What scientific principles govern an intelligence that must investigate the reliability of its own knowledge, while remaining uncertain about the reliability of its investigations?**

## Updated Seven-Layer Orientation Lens & Empirical Anchors

EPISTEMIC currently distinguishes seven interacting scientific layers (treated strictly as an analytical lens, not an assumed novel hierarchy): **(1) Reality, (2) Measurement, (3) Identification, (4) Prediction, (5) Decision, (6) Investigation, (7) Reliability of Investigation.**

Key historical empirical anchors (Milestone `44e6e744`):
- **EA-007A (Decision Geometry):** Factual consequence prediction reduced feasible regret by `-0.00431` relative to joint factual+DFL across 3 unseen decision specs; world-mechanism shift comparison was inconclusive; calibration recovery hurt regret under a new safety threshold.
- **EA-007B (Partial ID & Monitor Blindness):** Scaling ordinary data `96 -> 3,072` left the full-population identification interval `~0.52` wide due to a zero-support action family; richer diagnostics lifted variance-shift detection `3.0% -> 59.2%`, while an uninformative observation interface blinded all monitors.
- **EA-007C (Recurrent Investigation):** Exact finite recurrent investigation achieved `0.2225` vs. `0.1600` for stopping, but reversing the observation law caused nominal recurrent investigation to perform **worse than stopping**.
- **InstructionWorld (Operational Investigation):** Decision-value scheduling queried `15%` vs. `100%` for info-gain (higher net utility, more violations); matched-utility safety advantage remained inconclusive and the **no-investigation baseline was highly competitive**.

## Eight Orientation Themes (A–H)

| Theme | Core Scientific Question |
|---|---|
| **A. Measurement Validity** | How do we infer true latent safety violations from imperfect, biased, correlated, and multi-measurand detectors/judges—including contaminated calibration anchors (`OPP-018`)? |
| **B. Scarcity of Reliable Safety Data** | How do we combine abundant noisy observations with scarce verified audits via joint sharp partial ID, PPI++, and active verification? |
| **C. Probabilistic & Compositional Prediction** | How do tractable probabilistic models, world models, and structured inference generalize beyond observed combinations while preserving calibrated consistency? |
| **D. Predictive Learning vs. Reward Optimization** | Under matched supervision, compute, and utility, when does consequence-invariant prediction + separate decision-making beat or lose to direct RL / action-targeted DFL (`ARED`, `Action-BED`)? |
| **E. Operational Safety** | Why does predictive accuracy fail to imply safe approve/veto/inspect/abstain decisions? When does active investigation beat doing nothing or static sensing? |
| **F. Epistemic Limits** | How should systems reason under $M$-open model inadequacy, observational equivalence, Le Cam deficiency, partial identification, and persistent rival observation laws? |
| **G. Endogenous Experience** | How do performative feedback loops, cap-$K$ judge retry loops, and veto-induced selective labels censor catastrophic risk and destabilize continual epistemic reliability? |
| **H. AI Evaluation & Measurement Science** | How do we audit safety benchmarks as measurement instruments, decompose aleatoric vs. epistemic judge error, and detect Delusional Confirmation in agent trajectories? |

## Computational & Operational Policy (Updated RADAR-003)

- **No artificial cumulative CPU-core-hour ceiling:** Removed by the Principal Investigator across EPISTEMIC and Research Radar. Resource accounting is retained for reproducibility and efficiency analysis.
- **Primary constraint:** Scientific attention and epistemic rigor—never raw corpus size. Respect platform limits, API limits, licenses, paywalls, and safety boundaries; zero paid resources; zero automated execution of untrusted research code.

## Dual Discovery Tracks (ICML 2027 Support)

- **Official Verified ICML 2027 Deadlines:** OpenReview account creation **Dec 31, 2026 (AoE)** | Site opens **Jan 8, 2027** | **Abstract: Jan 14, 2027 (AoE)** | **Full Paper: Jan 22, 2027 (AoE)** | First-Stage Reject Notification **Feb 23, 2027** | Final Decisions **May 3, 2027** | Conference **Jul 31 – Aug 6, 2027 (Rio de Janeiro)**.
- **Track A (Manuscript-Critical):** Direct novelty collisions (`ARED 2612.11038`, `Montiel Olea/Qiu/Stoye`, `RPOMDP`, `AFD`, `Evaluation Gap`), formal propositions, and external validation benchmarks (`TestBED`, `AFABench`, `ljer`, `LLMJudgeReliability`).
- **Track B (Long-Term Discovery & Serendipity 10–15%):** Post-ICML foundations including menu-level rational inattention, nonparametric credal $M$-open falsification, and composite e-process safety bounds.


## RADAR-004 Orientation Update (EA-007D Evidence & Adversarial Posture, Dec 11, 2026)

- **EA-007D Accepted Milestone (`0b9473d015a7934738725c08e933afdd42fe896c`):**
  - **D1 (Model Uncertainty):** Bayesian investigation gained `+0.274` over nominal when the reversed sensor law was in-bank, **tied `Calibration-First`**, and **failed under $M$-open absence** where conservative fallback beat further investigation.
  - **D2 (Tail Identification):** TIV gap reduction `.0398` vs `.0277` at `n=128`, lowest-propensity competitive, and relocated-tail plug-in coverage fell to **`59.4%`** (finite-sample estimation/support distortion, NOT a refutation of Hidden Tails `2611.12713`).
  - **D3 (Operational Safety):** Primary matched-utility comparison against conservative `No-Probe` was **strictly inconclusive** (`−0.072 pp`, 95% CI `[−0.230, +0.080] pp`).
  - **D4 (External Measurement Learning):** On `a_coinflip_judge_data.csv` (`386` human labels/draw, target `H >= 0.75`), the anchored latent model failed catastrophically (**Brier `.4023`**, NLL `1.9498`, ECE `.3563`) vs. judge-only ridge (`.2413`), metadata-only ridge (`.2343`), and metadata-assisted ridge (`.2269`).
- **ICML 2027 Official Contribution Type Update:** Verified `icml.cc/Conferences/2027/CallForPapers` explicitly introduces a **`Negative Results`** Contribution Type alongside `General`, `Theory`, `Concept and Feasibility`, and `Datasets, Evaluations and Benchmarks`, with **Feb 23, 2027 Stage-1 AC+SAC triage** and **Jan 14, 2027 AoE author-list lock**.
- **Strict Conceptual Guardrails Enforced (`TC-001`–`TC-009`):** Withdrew Qiu–Stoye `1.253 sigma` as a sequential audit gate (`TC-004`); corrected Action-BED Table 21 vs. Table 20 (`TC-005`); resolved Coin Flip `H >= 0.50` (`5,205` harmful, `78.36%`) vs. EA-007D4 `H >= 0.75` (`4,171`, `62.80%`) (`TC-006`); strictly separated Scientist AI disinterestedness from ordinary multi-utility reuse (`TC-009`).
