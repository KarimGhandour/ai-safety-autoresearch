# RADAR-003 — NeurIPS 2026 Workshop Intelligence & ICML 2027 Watchlist (Track C6)

**Campaign:** RADAR-003  
**Date:** December 11, 2026  
**Scope:** Re-examination of the 8 priority NeurIPS 2026 workshops indexed in RADAR-001/002 (`AIWILD`, `EvoRobust`, `BiAlign`, `JUDGe`, `TAE`, `MLxOR`, `E-Values`, `FMTS`), plus **2 newly discovered NeurIPS 2026 workshops** (*Verification in the Age of AI Scientists* and *World Models in Physical AI*), alongside an updated **ICML 2027 Workshop Watchlist**.

---

## Epistemic Provenance & Access Limitations (Strictly Observed)

1. **Accepted List $\neq$ Confirmed Live Presentation:** Appearance on an official NeurIPS 2026 workshop schedule or OpenReview accepted list establishes *accepted-submission status*, NOT independent verification that a physical poster was presented on December 11–12, 2026, unless corroborated by live session records.
2. **Invited Talks $\neq$ Peer-Reviewed Papers:** Keynotes (including Yoshua Bengio's December 11, 2026 Scientist AI keynote at AIWILD in Sydney) are explicitly logged as *invited talks*, not peer-reviewed workshop papers.
3. **OpenReview API v2 Access Limitation:** Direct API requests from the VM to `api2.openreview.net` and `openreview.net/pdf?id=...` returned **HTTP 403 Forbidden** throughout RADAR-003. Workshop metadata and newly discovered submissions were verified strictly through public `neurips.cc/virtual/2026/` pages, workshop websites (`ai4sciencecommunity.github.io/neurips26`, etc.), arXiv companion preprints, and verified OpenReview web snippets—never extrapolated beyond inspected sources.
4. **Data Hygiene Catch:** During RADAR-003's SQLite workshop audit, one noisy scraped row from RADAR-001 (`title:dbc789c928f7`, corrupted non-paper header fragment in `workshops_and_emerging`) was flagged and quarantined from RADAR-003 synthesis totals.

---

## 1. High-Signal Newly Verified Workshop Intelligence (NeurIPS 2026)

### 1.1 TAE — Workshop on Trustworthy AI Evaluation (NeurIPS 2026, Dec 11–12)
**Status:** Highest single-workshop signal concentration for EPISTEMIC's measurement & partial-identification foundations! Four newly verified TAE submissions directly intersect Track A7 and Track D:
- **`openreview:uChoQnR1tj` — Sean Richardson, Amanda Coston, Ashesh Rambachan, *"The Evaluation Gap: Joint Bounds under Distribution Shift, Selective Labels, and Outcome Measurement Error"*** (`accepted_workshop_paper`, verified summary): Proves **Lemma 1** (naive single-obstacle composition fails coverage at 85.2%) and **Prop. 4** (closed-form sharp joint identified set across $\Gamma_R, \Gamma_D, \Gamma_C$). Directly resolves RADAR-002's open question on combining selective labels with noisy safety judges!
- **`openreview:4iEUFDVg1I` — *"Can You Trust a Label-Free Reliability Estimate? An Estimability Threshold for Judge and Detector Panels Under Decision-Induced Censoring"*** (`accepted_workshop_paper`, verified summary): Proves a Fisher-information saturation threshold under decision-induced censoring; shows a 7-judge panel on HLE fails at *every* prevalence and locates the exact supervised-censoring vs. label-free-misspecification crossover (**61%** on HLE; **1.4%–9.2%** on fraud).
- **`openreview:k5GtuNv7Zo` — *"Does the Proxy Preserve the Decision? A Stopping-Policy Audit of Multiple-Choice Reformulations of Incremental QA"*** (`accepted_workshop_paper`, `title_and_metadata_only` + title audit): Directly investigates when proxy evaluation reformulations preserve downstream stopping policies—a direct neighbor to RADAR-002's decision-equivalence audit and `D-JEPA` Prop. 1.
- **`openreview:uPtp2butrm` — *"When Calibration Records Cannot Support Routing: A Denominator and Artifact Audit"***, **`9h1KJUT0H5` — *"When the Judge Drifts: Separating Safety Behavior from Its Measurement Along a GRPO Trajectory"***, **`hJSglPtUSg` — *"Selection-Induced Optimism in Multi-Benchmark Evaluation"***, **`8WCklLWbgg` — *"Swap-Consistency Diagnostics"***, and **`arXiv:2608.31016` — *"Omission Blindness in LLM Safety Evaluators"***: Collectively document a converging workshop consensus that static LLM judges suffer drift under optimization, denominator mismatch under routing/abstention, and systematic omission blindness.

### 1.2 AIWILD — AI Safety in the Wild (NeurIPS 2026, Sydney, Dec 11, 2026)
- **Confirmed Scientist AI Keynote Context:** Confirmed site of **Yoshua Bengio's December 11, 2026 Scientist AI & predictive learning keynote** (`invited_talk`, NOT peer-reviewed paper), alongside safety poster sessions.
- **High-Relevance Indexed / Newly Audited Submissions (`accepted_workshop_papers`, poster presentation status unconfirmed beyond accepted list):**
  - **`08a807e6ab7f` — *"Beyond Watching: Active Behavioral Monitoring for Agentic Oversight"***: Shifts safety monitoring from passive log watching to active behavioral probing—exact operational cousin of EPISTEMIC's `CALIBRATE` / Active Fault Diagnosis!
  - **`f10f611e7210` — *"Filter Before Judging: Two-Stage Screening Under Imperfect Monitors"***: Operationalizes selective verification (`t=1` gating before judging), connecting directly to Ziegler (`2012.11215`) and *A Coin Flip for Safety* (`2603.06594`).
  - **`2607057db52a` — *"Attacking the Oversight: Adversarial Exploitation of Monitor Blind Spots"***: Empirical companion to LawZero's `2612.04113` undetected-violation analysis.
  - **`a372d822d2c9` — *"Approval-Bound Actions Under Partial Observability"***: Studies gated approve/veto/escalate policies in agentic deployments.

### 1.3 MLxOR — Machine Learning meets Operations Research (NeurIPS 2026)
- **`arXiv:2610.01980` — *"The Curvature of Regret in Contextual Linear Optimization"*** (`accepted_workshop_paper` / preprint, `abstract_inspected`): Analyzes local curvature of predict-then-optimize regret around optimal vertices, clarifying *when* small prediction errors cause discontinuous decision jumps versus zero regret—directly complementing `OPP-027` (CPR) and `OPP-029` (RCIF).

### 1.4 EvoRobust — Evolving Robustness (NeurIPS 2026)
- **`arXiv:2610.04693` — *"Penumbra: Sample-Efficient Adversarial Search for Regulatory Obligations"*** (`accepted_workshop_paper` / preprint, `abstract_inspected`): Studies sample-efficient adversarial probing near regulatory compliance boundaries—connecting active probing to rare safety/compliance boundary discovery.

### 1.5 FMTS — Foundation Models for Time Series (NeurIPS 2026)
- **`openreview:rhsRpOP2EG` — *"Clustered Misses in Probabilistic Forecasters"*** & **`openreview:BVUnEArGbD` — *"One-Step Accuracy vs. Closed-Loop Simulation Fidelity"*** (`accepted_workshop_papers`, `abstract_inspected`): Expose two exact EPISTEMIC failure patterns in temporal world models: (1) marginal calibration hiding temporally *clustered* tail misses (sequential risk accumulation!), and (2) high one-step prediction accuracy failing to preserve multi-step rollout fidelity (mirroring EA-007A's world-mechanism shift gap).

### 1.6 BiAlign (Sydney, Dec 11), JUDGe (Atlanta, Dec 12), and E-Values (NeurIPS 2026)
- **BiAlign (Bidirectional Human–AI Alignment, Sydney Dec 11):** OpenReview venue confirmed live; focuses on human–AI co-adaptation and performative feedback loops (direct thematic bridge to endogenous experience, though full PDF access blocked by OpenReview 403).
- **JUDGe (Evaluating & Improving LLM Judges, Atlanta Dec 12):** OpenReview venue confirmed live; strong companion venue to `OPP-017`, `OPP-018`, `OPP-031`, and `2603.06594`, investigating judge bias, panel calibration, and meta-evaluation.
- **E-Values & Anytime-Valid Inference (NeurIPS 2026):** Directly hosts the statistical machinery (e-processes, test supermartingales, anytime-valid sequential stopping) needed to extend LawZero's `bengio25a` Lemma 4.1 supermartingale to composite/imprecise observation laws (Track C4) and fix `OPP-050`'s conformal test martingale blind spots!

### 1.7 Newly Discovered NeurIPS 2026 Workshops (Added to Registry!)
1. **Verification in the Age of AI Scientists** (`ai4sciencecommunity.github.io/neurips26`, NeurIPS 2026; `website_inspected`, non-archival): Directly focuses on verifying claims, falsifying hypotheses, and auditing autonomous research pipelines—a primary emerging community uniting Scientist AI, SciML autonomous labs (`SynAgent` `2609.18598`), and statistical evaluation!
2. **World Models in Physical AI** (NeurIPS 2026; `program_inspected`): Covers belief-space planning, predictive latent world models (`D-JEPA`), and active sensing under physical uncertainty—high cross-domain relevance to Track B1/B6.

---

## 2. Emerging Workshop Themes Across NeurIPS 2026

Synthesizing across all 10 tracked workshops reveals **four sharp methodological shifts** not yet visible in Jay Alammar's main-track topic map:
1. **Death of Naive Static LLM Judges:** Across TAE, JUDGe, AIWILD, and TMLR/Journal Track (`J2Yg9vJcYb`), workshops are rapidly converging on formal impossibility/saturation results for uncalibrated judge panels under censoring, retry loops, and anchor contamination.
2. **Shift from Passive Monitoring to Active Probing:** Both AIWILD (`Beyond Watching`) and robotics/control (`Plan2Sense`, Active Fault Diagnosis) are moving toward **active behavioral probing**—treating oversight as an experimental design problem rather than passive classification.
3. **Joint Multi-Obstacle Identification:** TAE (`uChoQnR1tj`, *The Evaluation Gap*) marks the transition from single-factor sensitivity analysis to **sharp joint identification** across shift, censoring, and measurement error.
4. **Anytime-Valid & Credal Falsification:** E-Values and Verification for AI Scientists are bringing sequential test supermartingales and $M$-open refutation protocols into ML safety and autonomous science.

---

## 3. ICML 2027 Publication & Workshop Watchlist

**Main-Track Deadlines (Confirmed):**
- OpenReview account/registration cutoff: **December 31, 2026** (verify official ICML 2027 author portal).
- Abstract submission: **January 14, 2027 AoE**.
- Full paper submission: **January 22, 2027 AoE**.

**ICML 2027 Workshop Target Watchlist** *(Explicitly distinguishing Confirmed vs. Projected Future Editions — ICML 2027 workshop acceptances are NOT announced as of December 11, 2026!)*:

| Workshop Target / Recurring Series | Confirmation Status (as of Dec 11, 2026) | Historical Precedents | Strategic Fit for EPISTEMIC Follow-Up / Satellite Work |
|---|---|---|---|
| **AI for Science / Autonomous Scientific Discovery** | **Projected future edition** (unconfirmed for ICML 2027) | NeurIPS 2026 *Verification in the Age of AI Scientists*; ICML AI4Science series | Strong fit for `CALIBRATE`/`EXPAND` abductive falsification & Scientist AI comparisons |
| **Reliable / Trustworthy Evaluation & Measurement** | **Projected future edition** (unconfirmed) | NeurIPS 2026 **TAE** & **JUDGe** | Ideal venue for joint selective-label + noisy-judge partial ID and `SchwinnL` audit extensions |
| **Safe & Robust Decision-Making / AI Control** | **Projected future edition** (unconfirmed) | NeurIPS 2026 **AIWILD** & **EvoRobust**; ICML 2025/2026 safety workshops | Strong fit for active behavioral probing & matched-utility safety-investigation evaluations |
| **Sequential Decision-Making, Experimental Design & Uncertainty** | **Projected future edition** (unconfirmed) | NeurIPS 2026 **E-Values**, **MLxOR**; ICML Active Learning / UQ workshops | Best technical audience for ARED vs. consequence-invariant investigation & e-process safety bounds |
| **ICML 2027 Main Track** | **Confirmed** (Jan 14 / Jan 22, 2027 AoE) | Primary target of EPISTEMIC campaign | Requires airtight differentiation from ARED (`2612.11038`) + external validation beyond synthetic grids (see `RADAR003_MANUSCRIPT_OPTIONS.md`) |
