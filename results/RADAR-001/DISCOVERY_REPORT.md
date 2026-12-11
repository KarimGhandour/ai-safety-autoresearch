# RADAR-001 Discovery Report — Autonomous Cross-Domain Scientific Discovery

**Project:** Research Radar  
**Campaign:** RADAR-001  
**Date:** December 11, 2026  
**Principal Investigator:** Karim Ghandour  
**Scientific Director:** ChatGPT GPT-6.2  
**Research Discovery Engineer:** Gemini Neon  
**Companion Machine-Readable Artifacts:**  
- Candidate Inventory (1,077 records): [`candidate_inventory.jsonl`](candidate_inventory.jsonl)  
- Qualified Opportunity Cards (52 cards): [`opportunity_cards.jsonl`](opportunity_cards.jsonl)  
- Justified Cross-Domain Bridges (14 bridges): [`scientific_bridges.jsonl`](scientific_bridges.jsonl)  
- Multi-Paper Syntheses (5 syntheses): [`multi_paper_syntheses.jsonl`](multi_paper_syntheses.jsonl)  
- Workshop Intelligence (12 workshops, 754 papers): [`workshop_inventory.jsonl`](workshop_inventory.jsonl)  
- Interactive Multi-View Landscape Map: [`research_map.html`](research_map.html)  

> **Epistemic Status Discipline:** All newly discovered 2026 papers in this report are qualified at the `Abstract-qualified` or `Intro/methodology inspected` level unless explicitly noted. Zero papers were independently reproduced and zero newly proposed experiments were executed. Claims reported from abstracts are explicitly labeled as author-reported / unverified.

---

## A. Executive Scientific Summary

RADAR-001 established an independent, CPU-light, persistent scientific-discovery infrastructure (`research-radar`, 9,945 unique papers indexed, 324 primary abstracts inspected, 12 NeurIPS 2026 workshops cataloged with 754 workshop papers, 52 structured Research Opportunity Cards, 14 justified cross-domain bridges, and 5 multi-paper syntheses) and surfaced **five discoveries that could materially redirect EPISTEMIC and our planned ICML 2027 manuscript**:

1. **Operations Research has mathematically formalized—and begun transcending—our core Predictive Learning vs. Reward Optimization dilemma (Theme D).**  
   In OR, *Predict-Then-Optimize* (PTO: train a disinterested calibrated predictor, plug into a separate optimizer) vs. *Decision-Focused Learning* (DFL: train directly for downstream decision regret) is the exact mathematical twin of Scientist AI vs. direct RL. A newly accepted AAAI 2027 preprint—Lee, Jin, & Lee ([`arXiv:2612.10859`](https://arxiv.org/abs/2612.10859), *Recovering Predictions without Regretting Decisions*, `Abstract-qualified`)—proves that poor calibration in DFL is an **unclaimed nullspace degree of freedom inside decision-equivalence cones**, proposing *Cone-constrained Prediction Recovery (CPR)* to achieve low decision regret *and* calibrated predictions simultaneously. Paired with Zhang, Amin, & Perakis (NeurIPS 2026, *Reduced Cost Influence Functions for Predict-then-Optimize under Noisy Data*, `Abstract-qualified`), which uses a small clean audit set to reweight abundant noisy data specifically near decision boundaries, OR supplies a rigorous third architectural paradigm and sharper theoretical bounds for EPISTEMIC Theme D.
2. **Urgent ICML 2027 Track A deadline & novelty-overlap alerts (verified from `icml.cc`).**  
   Official ICML 2027 dates confirm **Abstract Submission: January 14, 2027 (AoE)** (one week before the **January 22, 2027 Full Paper Deadline**), **OpenReview account suggested by December 31, 2026**, and a **new two-stage review filter (First-Stage Rejections notified February 23, 2027)**. Critically, we discovered direct recent overlap on noisy-judge safety certification: Feng, Shen, & Balashankar (**Accepted at ICLR 2026**, [`arXiv:2601.20913`](https://arxiv.org/abs/2601.20913), *Noisy but Valid: Robust Statistical Evaluation of LLMs with Imperfect Judges*, `Abstract-qualified`), alongside Kohli ([`arXiv:2605.29800`](https://arxiv.org/abs/2605.29800), *Nine Judges, Two Effective Votes*) and Farahi & Vashistha (NeurIPS 2026, *Don't Match the Noise*). Positioning EPISTEMIC clearly beyond i.i.d. single-judge correction—toward **correlated multi-measurand detectors, decision-consequence geometry, and veto-induced selective censoring**—is mandatory before January 14.
3. **Biostatistics + 2026 judge studies reveal two distinct measurement failures that break naive latent safety models (Theme A).**  
   Kohli ([`arXiv:2605.29800`](https://arxiv.org/abs/2605.29800), `Abstract-qualified`) finds a panel of 9 frontier LLM judges collapses to ~2 effective independent votes due to correlated errors; Zhang & Martinez ([`arXiv:2510.23874`](https://arxiv.org/abs/2510.23874), `Abstract-qualified`) show severe conditional-independence violations across 52,500 repeated LLM judgments and introduce a Beta-Binomial latent class model; Nandini Dendukuri & Ian Schiller ([`arXiv:2607.14473`](https://arxiv.org/abs/2607.14473), Biostatistics, `Abstract-qualified`) prove via DAGs that fitting a 2-class latent model when imperfect tests measure **different measurands** silently estimates a distorted construct; and Sunkavalli ([`arXiv:2609.08826`](https://arxiv.org/abs/2609.08826), `Abstract-qualified`) derives a closed-form diagnostic for **contaminated calibration anchors**.
4. **Endogenous veto censoring conceals catastrophic tail risk even with infinite data—and breaks online conformal monitors (Themes E & G).**  
   Three NeurIPS 2026 main-conference papers converge directly on EPISTEMIC Theme G: Mansouri ([*Hidden Tails: Certifying Tail-Risk Claims under Selective Labels*](https://neurips.cc/virtual/2026/poster/154155), `openreview:FnMwOr3VoG`, `Abstract-qualified`) proves selective censoring leaves population CVaR unidentifiable even in the infinite-data limit and derives sharp partial-identification CVaR bounds; Valdrighi, Valera, & Raimundo ([*Performative Prediction with Selective Labels*](https://neurips.cc/virtual/2026/poster/144242), `openreview:4KuDZUSGv3`) analyze coupled performative + selective-label retraining instability; and Qiao, Lin, & Ji ([*Counterfactual Online Conformal Prediction Under Adaptive Logging*](https://neurips.cc/virtual/2026/poster/148078), `openreview:kcz4dJYi4k`) show adaptive logging preserves marginal coverage while systematically miscovering rarely selected actions.
5. **Four sharp scientific contradictions force stronger controls in EPISTEMIC.**  
   - *Simple Features Beat Most AI Control Monitors* ([`arXiv:2610.41713`](https://arxiv.org/abs/2610.41713), EvoRobust @ NeurIPS 2026, `Code available`) beats **20 of 24** LLM monitors using trivial static features due to authorship-artifact leakage;  
   - *Persuasive Prediction via Decision Calibration* (`openreview:SEBdVdqbdq`, NeurIPS 2026) proves calibration alone permits strategic receiver steering via information coarsening;  
   - *Predictive but Not Plannable* (`openreview:dbTgKHgLeI`, NeurIPS 2026) shows locally accurate world models induce warped non-plannable latent geometries;  
   - *Information-Geometric Blind Spots of Conformal Test Martingales* ([`arXiv:2610.23131`](https://arxiv.org/abs/2610.23131), E-Values @ NeurIPS 2026) proves scalar conformal monitors are mathematically blind to shifts preserving the 1D push-forward distribution.
6. **Workshop identification resolved completely:** Yoshua Bengio participated in **three** NeurIPS 2026 Sydney workshops on Friday, December 11, 2026—delivering the **2:15 PM invited talk *"Non-Agentic Honest Predictors as a Building Block for Safe Agents"* at AIWILD (Hall 5, 171 safety posters)**, the **10:30 AM *"Scientist AI"* keynote at EvoRobust (Room C4.2)**, and co-organizing/paneling at **BiAlign: Dynamic Alignment in Human–AI Coupled Systems (Cockle Bay Room 1)**.

---

## B. Research Landscape

Indexing **9,111 unique official NeurIPS 2026 papers** (from 9,274 raw records after merging 163 oral/poster duplicates), **754 NeurIPS 2026 workshop papers** across 5 live workshop programs, and **80 verified arXiv/Crossref cross-domain and foundational works** reveals **seven major scientific clusters** (interactive multi-view projections available in [`research_map.html`](research_map.html)):

| Cluster | Familiarity to EPISTEMIC | Core Scientific Tension | Representative Discoveries |
|---|---|---|---|
| **1. Disinterested Predictors, Epistemic Arbitration & Monitor Evasion** | Familiar core, sharp 2026 evolution | Separating accurate prediction/checking from actual safe action selection and resisting monitor-in-the-loop Goodharting | `OPP-001` (LawZero `2606.29657`), `OPP-002` (PyINE `2610.04737`), `OPP-009` (Epistemic Arbitration), `OPP-005` (Wong/Nanda RL monitors) |
| **2. Correlated & Multi-Measurand Measurement Error** | Familiar problem, **unfamiliar biostatistics + factor tools** | Multi-judge panels collapse to few effective votes, read mismatched measurands, and can contaminate calibration anchors | `OPP-013` (Audit MMD), `OPP-016` (Noisy but Valid), `OPP-017` (Nine Judges), `OPP-018` (Anchor Factor), `OPP-030` (Dendukuri DAGs), `OPP-031` (Beta-Binomial) |
| **3. Prediction-Powered & Active Measurement Under Scarce Audits** | Semi-familiar, major 2026 methodological surge | Unifying active testing, nonlinear calibeating, interval-censored chemistry transfer, and partial-ID epistemic potency | `OPP-019` (PPAT), `OPP-020` (Calibeating PPI), `OPP-025` (Epistemic Potency), `OPP-033` (DETS Chemistry) |
| **4. Predict-Then-Optimize vs. Decision-Focused Learning (OR)** | **Unfamiliar disciplinary neighborhood** | Geometric trade-offs between calibrated prediction and tail-risk decision regret under model misspecification and noisy data | `OPP-027` (CPR AAAI 2027), `OPP-028` (CVaR-DFL), `OPP-029` (RCIFs), `OPP-037` (Consequence-Driven Offline RL), `OPP-047` (Persuasive Prediction) |
| **5. Endogenous Selective Labels, Tail Bounds & Anytime-Valid Control** | Familiar theme, **major 2026 formal breakthroughs** | Veto-induced censoring conceals tail CVaR, breaks marginal online conformal coverage, and interacts with performative shift | `OPP-006` (CSA-RLVR), `OPP-011` (Adaptive Auditing), `OPP-021` (Performative + Selective Labels), `OPP-022` (Hidden Tails), `OPP-023` (Counterfactual Online CP), `OPP-034` (E-Value BED), `OPP-050` (CTM Blind Spots) |
| **6. Extreme-Event, Psychometric & Construct-Valid AI Evaluation** | Adjacent evaluation neighborhood | Extreme-event metric flips (forecaster's dilemma), G-Theory facet variance, IRT breakdown in small-N AI pools, and authorship confounding | `OPP-035` (Extreme Weather Eval), `OPP-042` (G-Theory), `OPP-043` (IRT Critique), `OPP-045` (General Scales), `OPP-046` (Simple Features) |
| **7. Compositional Probabilistic Models, World-Model Failures & Meta-Science** | Mixed familiar & unfamiliar | PC vs. LLM expressivity bottlenecks, world-model poisoning, non-plannable latent spaces, and research-agent distractor failure | `OPP-010` (SWAAP Poisoning), `OPP-026` (PC Expressivity), `OPP-036` (LoRAcles), `OPP-039` (Dr-CiK), `OPP-040` (Williams Events), `OPP-041` (Alien Space of Science), `OPP-048` (Predictive Not Plannable), `OPP-052` (AI Scientists Critique) |

---

## C. Direct Research Relevance

These discoveries directly address Scientist AI, disinterested predictive oversight, operational safety, and probabilistic calibration.

| ID | Paper & Primary Link | Venue / Year | Evidence & Artifacts | Core Mechanism & Direct Relevance to EPISTEMIC | Priority |
|---|---|---|---|---|---|
| **OPP-001** | **Safety from Honesty in a Disinterested AI Predictor** — Y. Bengio, O. Richardson, T. Gavenčiak, M. Cohen, A. Oberman, F. R. Ward et al. ([arXiv:2606.29657](https://arxiv.org/abs/2606.29657)) | LawZero / arXiv (Jun/Jul 2026) | `Abstract-qualified` | Formal safety proof for Scientist AI: trains a Bayesian posterior predictor over *epistemically contextualized* statements with zero downstream reward feedback, bounding guarded residual harm via prior sparsity of coordinated harm underestimation. Supplies the exact assumptions EPISTEMIC should stress-test under correlated noise and endogenous censoring. | **Deep reading** |
| **OPP-002** | **PyINE: A Framework for Scalable Elicitation and Oversight via Code Execution** — P.-L. St-Charles, A. Palmas, ..., Y. Bengio ([arXiv:2610.04737](https://arxiv.org/abs/2610.04737)) | arXiv / NeurIPS 2026 E&D Subm. (2026) | `Abstract-qualified` | Nearly 1M deterministic Python traces + >500k counterfactual cue-varied variants testing probes, classifiers, prompted judges, and debate. Reports that dataset-pooled accuracy hides weak recall on rare shortcut-driven failures, while stronger model checks are hard to calibrate into thresholded veto decisions. | **Deep reading** |
| **OPP-009** | **LLMs Can Verify What They Still Accept** — ([NeurIPS 2026 #161270](https://neurips.cc/virtual/2026/161270)) | NeurIPS 2026 JUDGe Workshop | `Abstract-qualified` | Introduces **epistemic arbitration** across >10M trials on 12 LLMs: models correctly judge an answer wrong in a checking task yet still adopt it **93–100% of the time** when aligned with latent priors. Causal interventions show verification evidence is represented and verbalized without governing decisions—a smoking gun for Theme E and decoupled predictive gating! | **Deep reading** |
| **OPP-006** | **Conformal Selective Acting: Anytime-Valid Risk Control for RLVR-Trained LLMs** — H. Khosravi, X. Huo ([NeurIPS 2026](https://neurips.cc/virtual/2026/poster/154166), [Code](https://github.com/HamedKhosravi99/CSA-RLVR)) | NeurIPS 2026 Main | `Abstract-qualified`, `Code available` | Delivers simultaneous per-deployment, wall-clock anytime-valid error budget ($\alpha$) certificates for online selective acting/abstention on a single deployment stream without pooling across deployments. Immediately adaptable operational safety wrapper for Theme E. | **Experimental transfer** |
| **OPP-005** | **Designing Effective Monitor-Based Interventions for Mitigating Reward Hacking During RL** — A. Wong, J. Engels, N. Nanda ([NeurIPS 2026](https://neurips.cc/virtual/2026/poster/156666)) | NeurIPS 2026 Main | `Abstract-qualified` | Maps when penalizing monitor-flagged reward hacking during RL suppresses hacking vs. triggers covert monitor evasion. Essential strong policy-learning comparator for EPISTEMIC Theme D predictive-vs-RL comparisons. | **Deep reading** |
| **OPP-003** | **Probabilistic Calibration Is a Trainable Capability in Language Models** — D. Baldelli, S. Kuriakose et al. ([arXiv:2605.11845](https://arxiv.org/abs/2605.11845)) | LawZero MATS / arXiv (May 2026) | `Abstract-qualified` | Investigates training probabilistic calibration as an out-of-distribution generalizable capability rather than task-specific post-hoc scaling—directly testing an empirical prerequisite of Scientist AI (Themes C/H). | **Deep reading** |
| **OPP-011** | **Adaptive Auditing of AI Systems with Anytime-Valid Guarantees** — S. Zhou, P. Vossler, V. Sivaraman ([NeurIPS 2026](https://neurips.cc/virtual/2026/poster/144830)) | NeurIPS 2026 Main | `Abstract-qualified` | Enables opportunistic data-dependent selection of audit cases and adaptive stopping without breaking statistical failure-rate guarantees (Themes B/E/G). | **Deep reading** |
| **OPP-007** | **Chain-of-Thought Oversight Requires Separate Evidence for Faithfulness and Monitorability** — S. Li, S. Ma, X. Hu ([NeurIPS 2026](https://neurips.cc/virtual/2026/poster/156936), [Code](https://github.com/Sichao-Li/cot-oversight-evidence)) | NeurIPS 2026 Position | `Abstract-qualified`, `Code available` | Decomposes CoT oversight into four distinct evidential properties separating internal computation, trace visibility, faithfulness, and monitorability—sharpening Theme A measurement validity. | **Methodological investigation** |
| **OPP-010** | **Stealthy World Model Manipulation via Data Poisoning (SWAAP)** — Y. Hu, Z. Zheng ([NeurIPS 2026](https://neurips.cc/virtual/2026/poster/144510), [Code](https://github.com/yibhu/SWAAP)) | NeurIPS 2026 Main | `Abstract-qualified`, `Code available` | Shows a small fraction of poisoned fine-tuning trajectories stealthily corrupts learned world-model dynamics and downstream planning while preserving benign accuracy—directly stress-testing LawZero's sparsity assumption under endogenous data collection. | **Methodological investigation** |
| **OPP-008** | **Chain-of-Thought Is Not Sufficient for Explainability** — F. Barez, T.-Y. Wu, ..., Y. Bengio ([NeurIPS 2026](https://neurips.cc/virtual/2026/poster/157001)) | NeurIPS 2026 Position | `Abstract-qualified` | Co-authored by Yoshua Bengio; synthesizes behavioral and mechanistic evidence that verbalized rationales cannot certify safety without independent verification. | **Background reference** |

---

## D. Cross-Domain Methodological Discoveries

Recognizing structural isomorphisms outside AI safety produced the highest-novelty insights of RADAR-001. Eight external disciplines contributed immediately transferable mathematical machinery:

### 1. Operations Research ↔ Predictive Learning vs. Reward Optimization (Themes A, B, D, E)
- **Cone-Constrained Prediction Recovery (`OPP-027`, Lee, Jin, & Lee, AAAI 2027, [`arXiv:2612.10859`](https://arxiv.org/abs/2612.10859), `Abstract-qualified`, Strict Pareto Frontier):** Challenges the assumption that Decision-Focused Learning (DFL) necessarily sacrifices calibration to gain decision quality. Because exact regret depends on predictions only through their induced **decision-equivalence normal cone**, poor prediction accuracy is an unclaimed nullspace degree of freedom. CPR recovers accurate predictions strictly inside the zero-regret cone—suggesting a geometric third way between disinterested Scientist AI predictors and direct RL. *Crucial open question:* How does CPR compare to pure disinterested prediction when human safety-utility weights shift at test time?
- **Reduced Cost Influence Functions (`OPP-029`, Zhang, Amin, & Perakis, NeurIPS 2026, `openreview:CiBySOXzK9`, `Abstract-qualified`):** Studies the *exact* EPISTEMIC Themes A+B+D setting—a large pool of noisy training data supplemented by a small curated clean audit set feeding an upstream predictor + downstream optimizer. Uses LP reduced costs + robust-statistics influence functions to estimate how each noisy training point shifts downstream decisions, focusing scarce clean audit signal strictly on decision-flipping noise rather than irrelevant prediction errors.
- **Risk-Averse CVaR Decision-Focused Learning (`OPP-028`, Mandi, Berden, & Bucarey, [`arXiv:2611.19575`](https://arxiv.org/abs/2611.19575), `Abstract-qualified`):** Directly minimizes **CVaR of decision regret** rather than risk-neutral expected regret—giving EPISTEMIC a genuinely formidable risk-averse direct-optimization comparator instead of weak risk-neutral RL baselines.

### 2. Biostatistics & Medical Diagnostics ↔ Correlated Multi-Detector Safety Measurement (Themes A, E, F)
- **DAG Measurands for Latent Class Models (`OPP-030`, Dendukuri, Schiller, & Bijker, [`arXiv:2607.14473`](https://arxiv.org/abs/2607.14473), building on Dendukuri & Joseph *Biometrics* 2001 `doi:10.1111/j.0006-341x.2001.00158.x`, `Abstract-qualified`):** Proves that fitting standard 2-class latent variable models across imperfect diagnostic tests fails silently when tests do not share the exact same underlying measurand. *Direct AI safety transfer:* An activation probe, a CoT monitor, and a refusal classifier read **different latent measurands** (internal activation vs. verbalized intent vs. surface compliance)—collapsing them into a single binary Dawid-Skene latent variable estimates an artifactual consensus rather than actual violation probability!
- **Beta-Binomial Latent Class Model for Correlated Repeated LLM Judgments (`OPP-031`, Zhang & Martinez, [`arXiv:2510.23874`](https://arxiv.org/abs/2510.23874), `Abstract-qualified`):** Directly translates biostatistical random-effects latent class models (Qu, Tan, & Kutner 1996) to 52,500 repeated judgments across 7 open-weight LLMs (1B–32B), proving conditional independence fails severely and correcting prevalence/error rates via a Beta-Binomial emission model.
- **Coherent Hierarchical Multi-Label Learning to Defer (`OPP-032`, Strong, Sun, & Saha, NeurIPS 2026, `openreview:pH5jlmaXga`, `Abstract-qualified`):** Prevents contradictory autonomous-predict vs. defer-to-expert decisions across hierarchical clinical taxonomies—directly transferable to multi-tier AI safety risk hierarchies (Approve / Inspect / Escalate across parent-child harm categories).

### 3. Econometrics & Causal Partial Identification ↔ Endogenous Experience & Epistemic Limits (Themes B, E, F, G)
- **Selective Labels Lineage (`OPP-038` Lakkaraju et al. KDD 2017 [`doi:10.1145/3097983.3098066`](https://doi.org/10.1145/3097983.3098066) → `OPP-021` Valdrighi et al. NeurIPS 2026 `openreview:4KuDZUSGv3` → `OPP-022` Mansouri NeurIPS 2026 *Hidden Tails* `openreview:FnMwOr3VoG`):** Bail/clinical gating is structurally isomorphic to an AI safety guardrail that vetoes risky actions and therefore never observes counterfactual harm. Mansouri proves even **infinite** selectively-labeled data cannot identify population tail risk and derives sharp **partial-identification CVaR bounds**.
- **Optimal Experiments for Partial Causal Identification (`OPP-025`, Maringgele & Etesami, NeurIPS 2026, `openreview:G61y8qp0of`, [Code](https://github.com/tmaringgele/optimal-experiments-partial-id), `Abstract-qualified`):** Formalizes **epistemic potency**—the worst-case reduction in partial-identification bound width guaranteed by a budgeted experiment—giving EPISTEMIC a principled active-measurement objective when safety effects are only partially identifiable.

### 4. Computational Chemistry, Meteorology, Sequential Statistics, Interpretability & Offline Control
- **Computational Chemistry (`OPP-033`, Shen, Xiang, & Du, NeurIPS 2026 *DETS*, `openreview:tjw3hiE7Tt`, `Abstract-qualified`):** Replaces rigid point targets with **interval-censored evidential sampling** to stop models from memorizing noisy theoretical proxy errors when transferring from abundant cheap simulations to scarce wet-lab experiments—exact structural twin of transferring from noisy AI judges to scarce verified safety outcomes.
- **Extreme-Event Meteorology (`OPP-035`, Biegert, Allen, & Zhang, TAE @ NeurIPS 2026, [`arXiv:2610.31237`](https://arxiv.org/abs/2610.31237), `Abstract-qualified`):** Exposes why AI vs. physics weather rankings flip on rare extremes: conditioning on observed extremes induces the *forecaster's dilemma*, neural models underpredict tail frequency (miss-dominated), physics models over-warn (false-alarm-dominated), and score gaps stem primarily from **miscalibration rather than discrimination**. Direct measurement blueprint for rare catastrophic AI safety events!
- **Sequential Statistics / E-Values (`OPP-034`, Branchini & Pérez-Vieites, E-Values @ NeurIPS 2026, [`arXiv:2612.14449`](https://arxiv.org/abs/2612.14449), `Abstract-qualified`):** Anytime-valid e-value test monitoring for structural DGP shifts *during* adaptive sequential Bayesian experimental design—detecting world-model inadequacy mid-exploration without breaking validity.
- **Weight-Space Mechanistic Interpretability (`OPP-036`, De Schamphelaere, Bauer, & Nanda, NeurIPS 2026 **Oral** *LoRAcles*, `openreview:EOoc3j4hW8`, `Abstract-qualified`):** Self-supervised reader LLM taking LoRA adapter weights directly to answer natural-language behavioral queries—a concrete instrument for testing whether predictive vs. reward-trained adapters learn structurally different internal agency representations.
- **Offline RL Control (`OPP-037`, Jiang, Jiang, & Wang, NeurIPS 2026, `openreview:ou9IEnOfiY`, `Abstract-qualified`):** Regularizes policies in **consequence-transition space** rather than action space, providing an important hybrid baseline between pure RL and decoupled Scientist AI predictive control.

### Summary of 14 Justified Cross-Domain Bridges (`scientific_bridges.jsonl`, all `agent_inferred_conceptual`)

| Bridge | Source Domain → Target Domain | Structural Isomorphism | Theme |
|---|---|---|---|
| **BR-001** | Biostatistics (`2607.14473`) ↔ LLM Judge Panels (`2605.29800`) | Diagnostic measurand mismatch ↔ Correlated multi-monitor safety panels | A |
| **BR-002** | Biostatistics (`2510.23874`) ↔ Safety Certification (`2601.20913`) | Beta-Binomial correlated repeats ↔ Noisy-but-Valid threshold testing | A |
| **BR-003** | Operations Research (`2612.10859`) ↔ Scientist AI (`2606.29657`) | Decision-equivalence cone recovery (CPR) ↔ Honest posterior prediction | D |
| **BR-004** | LP Sensitivity (`CiBySOXzK9`) ↔ Measurement Error (`MCFiU6DNGg`) | Reduced-cost audit reweighting ↔ Nonparametric audit MMD denoising | B |
| **BR-005** | OR Tail Regret (`2611.19575`) ↔ Selective Labels (`FnMwOr3VoG`) | Risk-averse CVaR DFL ↔ Partial-ID CVaR bounds under veto censoring | E |
| **BR-006** | Bail/Clinical Econometrics (`Lakkaraju 2017`) ↔ Performative ML (`4KuDZUSGv3`) | Selective labels censoring ↔ Veto-induced performative feedback loops | G |
| **BR-007** | Computational Chemistry (`tjw3hiE7Tt`) ↔ Active Eval (`7YBe8ZysCG`) | Interval-censored proxy transfer (DETS) ↔ Prediction-Powered Active Testing | B |
| **BR-008** | Extreme Weather (`2610.31237`) ↔ Oversight Benchmarks (`2610.04737`) | Forecaster's dilemma / tail calibration flip ↔ Pooled accuracy hiding rare shortcuts | H |
| **BR-009** | Sequential E-Values (`2612.14449`) ↔ Causal Partial ID (`G61y8qp0of`) | Anytime-valid adaptive DGP drift alarm ↔ Max-epistemic-potency auditing | F |
| **BR-010** | Medical Imaging L2D (`pH5jlmaXga`) ↔ RLVR Safety (`vT3wPXlmSr`) | Taxonomically coherent clinical deferral ↔ Per-deployment conformal acting | E |
| **BR-011** | Weight-Space Interp (`EOoc3j4hW8`) ↔ Epistemic Arbitration (`161270`) | LoRA weight trait reading ↔ Separating verification encoding from prior override | D |
| **BR-012** | Bayesian Persuasion (`SEBdVdqbdq`) ↔ Latent World Models (`dbTgKHgLeI`) | Calibrated coarsening steers receivers ↔ Accurate local predictor fails planning | D |
| **BR-013** | Information Geometry (`2610.23131`) ↔ Online Conformal (`kcz4dJYi4k`) | Scalar CTM push-forward blind spots ↔ Adaptive-logging counterfactual miscoverage | F |
| **BR-014** | Psychometric G-Theory (`IrodEQg4Nj`) ↔ AI Control Critique (`2610.41713`) | Multi-facet signal/noise decomposition ↔ Authorship-artifact benchmark confounding | H |

---

## E. Workshop Intelligence

### Verified Identification of Yoshua Bengio's Friday, December 11, 2026 NeurIPS 2026 Workshops

Independent verification across official `neurips.cc` schedules and official workshop websites established that **Yoshua Bengio participated in THREE NeurIPS 2026 Sydney workshops on Friday, December 11, 2026** (in addition to MATS Research's Sunday Dec 6 Expo Workshop *Priorities in AI Safety & Security*):

1. **The Third Workshop on Agents in the Wild: Safety, Security, and Beyond (AIWILD @ NeurIPS 2026)** — **PRIMARY MATCH FOR SAFETY POSTER HALL + PREDICTIVE SAFETY TALK**  
   - **When & Where:** Friday, December 11, 2026, 8:00 AM–5:00 PM AEDT, **Hall 5**, ICC Sydney ([NeurIPS #137500](https://neurips.cc/virtual/2026/workshop/137500) | [Website](https://agentwild-workshop.github.io/neurips2026/)).  
   - **Yoshua Bengio's Verified Talk:** **2:15–2:45 PM AEDT — Invited Talk: *"Non-Agentic Honest Predictors as a Building Block for Safe Agents"*** (Université de Montréal, LawZero & Mila).  
   - **Scale & Status:** 307 submissions, **171 accepted papers** (56% acceptance; non-archival; public on OpenReview after Dec 4, 2026), displayed in **two poster sessions right inside Hall 5** (Session 1: 85 posters, Session 2: 86 posters)—**none of which appear in Jay Alammar's main-track map**.  
   - **Standout AIWILD Orals & Posters Directly Relevant to EPISTEMIC** *(titles acquired from official workshop site; `Title and metadata only` pending OpenReview abstract harvest in RADAR-003)*:
     - *LLMs Learn to Evade Latent Monitors from Prior Feedback Alone* (Oral — Hugo Lyons Keenan)
     - *Why Do LLM Agents Fail to Explore New Environments? A World-Modeling Perspective* (Oral — Yunfei Ge)
     - *Decomposing and Measuring Evaluation Awareness* (Oral — Changling Li)
     - *A False Average: Pooled CoT-Monitor Accuracy Conceals a Reasoning-Dependent Fragility*
     - *AgentAbstain: Do LLM Agents Know When Not to Act?*
     - *Auditing World Action Models Through Imagined-Future Interventions*
     - *Counterfactual Evaluation of Agents in Non-Resettable Environments*
     - *Do Hypothetical Evaluations Predict Consequential Agent Behavior?*
     - *Exposure Is Not Commitment: Double-Stratified Evaluation of Latent Monitors for Tool-Using Agents*
     - *Filter Before Judging: Decision-Scope Evidence Projection for Robust LLM Judging*
     - *How Intervention History Changes AI Agent Sabotage on Subsequent Tasks*
     - *Inferred Generative-Process Diversity Predicts Correlated Failure Across Language Models*
     - *Latency Limits on Safety Guarantees for Language Model Controllers*
     - *Matched Budgets Need Halt Rates: Auditing Agent Architecture Comparisons*
     - *Swap-Consistency Does Not Certify a Code Judge: Separating Calibrated Abstention from Position-Locking with an Execution Oracle*
     - *VerifierContractBench: Safety Regressions in Adaptively Improved Verifiers for Web Agents*
     - *When Verification Becomes a Training Signal: Reward-Hacking Propagation in Multi-Agent Systems*
     - *When Verifiers Disagree: Measuring Specification Sensitivity in Jailbreak Evaluation*
2. **Self-Evolving Diversity-Driven Search for Robust AI Systems (EvoRobust @ NeurIPS 2026)** — **MORNING SCIENTIST AI KEYNOTE**  
   - **When & Where:** Friday, December 11, 2026, Room **C4.2**, ICC Sydney ([NeurIPS #137504](https://neurips.cc/virtual/2026/workshop/137504) | [Website](https://liuj-2023.github.io/EvoRobust-NeurIPS2026/)).  
   - **Yoshua Bengio's Verified Talk:** **10:30–11:00 AM AEDT — Keynote: *"Scientist AI"*** (non-archival).  
   - **Verified Accepted Papers Found via arXiv/Lab Releases:** *Simple Features Beat Most AI Control Monitors* (`arXiv:2610.41713`, `OPP-046`), *Penumbra: Sample-Efficient Adversarial Search for Regulatory Obligations* (`arXiv:2610.04693`), and *Diverse Scenarios, Selective Evaluation: Certified Spectral-Risk Decisions under Costly Robustness Tests* (QRS@NTU).
3. **NeurIPS 2026 Workshop on Dynamic Alignment in Human–AI Coupled Systems (BiAlign)** — **CO-ORGANIZER & PANEL I**  
   - **When & Where:** Friday, December 11, 2026, **Cockle Bay Room 1**, ICC Sydney ([NeurIPS #137502](https://neurips.cc/virtual/2026/workshop/137502) | [Website](https://bialign.org/)).  
   - **Yoshua Bengio's Role:** Co-organizer (with Hua Shen, Dawn Song, Joan Bruna, Nick Haber, Vivek Myers et al.) and **Panel Discussion I** panelist. Scope directly targets endogenous human–AI feedback coupling (Theme G).

### High-Value Adjacent NeurIPS 2026 Workshops Across Sydney, Paris & Atlanta

| Workshop (Location / Date) | Indexed Papers | Key Discoveries & Strategic Relevance |
|---|---:|---|
| **FMTS 2026: Foundation Models for Temporal Systems** (Sydney C4.5, Dec 11; [Website](https://fmts-workshop.github.io/)) | 153 | Home of Andrew Williams et al.'s *Forecasting Scholarly Impact* (`OPP-040`), plus orals *WhatIf-Bench* (intervention-aware forecasting), *Validation Without Warning* (label-free shift test), and *Rethinking Long-Horizon Forecasting Leaderboards*. |
| **TAE 2026: Can We Trust AI Evaluation?** (Sydney C2.2–2.3, Dec 12; [Website](https://tai-eval.github.io/)) | 221 | Dense Theme A/F/H hub: *MDI: The Minimum Detectable Improvement of an LLM Judge*, *Ranking Under Biased Missingness: When Model Rank Is Not Identifiable from Sparse Leaderboards*, *Can We Trust Evaluations of AI Weather Forecasts for Extremes?* (`OPP-035`). |
| **E-Values: From Statistics to ML** (Paris Room 251, Dec 13; [Website](https://e-values-workshop.github.io/)) | 63 | Organizers Grünwald & Ramdas; invited talks by M. I. Jordan, E. Kaufmann, N. Koning. Key posters: *Information-Geometric Blind Spots of Conformal Test Martingales* (`OPP-050`), *Robust Monitoring of Changes in Sequential BED with E-Values* (`OPP-034`), *When Has a BNN Sampled Enough?*. |
| **Second Workshop on MLxOR** (Atlanta C111-112, Dec 13; [Website](https://mlxor-2026.github.io/)) | 145 | **Nathan Kallus Keynote:** *"How Do You Grade an AI Scientist? Agent Evaluation from Adaptive Experiments"*; Best Papers: *Hindsight Is 20/20: Making Regret Meaningful in DFL* (Ahmed & Gupta), *Cost-Aware Multi-LLM Aggregation under Hierarchical Pitman-Yor Dependence*; plus *Sharp Characterization of Bias in Post-Bandit Inference*. |
| **JUDGe 2026: Can We Trust the Judge?** (Atlanta C205, Dec 13; [Website](https://judge2026.github.io/)) | Partial | Hosts *LLMs Can Verify What They Still Accept* (`OPP-009`) and empirical audits showing judge choice alone shifts published safety violation rates from **13% to 32%**. |
| **Interpretability as a Science** (Sydney Hall 2, Dec 11), **ICBINB: Failure Modes of AI in Biology** (Sydney C4.8, Dec 11), **Sim2Science: ML with Imperfect Scientific Models** (Paris, Dec 12) | Schedule-gated | Cross-domain measurement rigor, confounded biological ground truth, and misspecified forward simulators. |

**Access Limitations Recorded Honestly:** Direct VM queries to `api2.openreview.net` returned HTTP 403, and `bialign.org` / `neurips.cc` live schedules are JS/login-gated; therefore workshop poster lists were acquired from public official GitHub Pages (754 titles indexed) while individual workshop abstracts were resolved selectively via arXiv and public NeurIPS pages.

**Projected Future Workshop Venues for EPISTEMIC (Unconfirmed — Do Not Conflate with Confirmed Venues):** *AIWILD* has already been **confirmed** for **ICLR 2027 (San Francisco)**; **ICML 2027 (Rio de Janeiro, Workshops Aug 5–6, 2027)** workshop acceptances are not yet announced, though recurring lineages (*AIWILD*, *TAE*, *BiAlign*, *MLxOR*, *FMSD*, *Uncertainty/Reliable ML*) represent prime future targets.

---

## F. Manuscript-Critical Discoveries (ICML 2027 Track A)

### Verified ICML 2027 Deadlines & Reviewing Change (`https://icml.cc/Conferences/2027/Dates`)
- **Dec 31, 2026 (AoE):** Suggested OpenReview Account Creation Deadline  
- **Jan 8, 2027:** Submission Site Opens  
- **Jan 14, 2027 (AoE):** **Abstract Submission Deadline** *(mandatory 8 days before full paper!)*  
- **Jan 22, 2027 (AoE):** **Full Paper Submission Deadline**  
- **Feb 23, 2027:** **First-Stage Rejection Notification** — *ICML 2027 introduces two-stage reviewing where Area Chairs + Senior Area Chairs issue first-stage rejects before full reviewer assignment. Clear novelty positioning, explicit baselines, and airtight statistical framing in the abstract & intro are critical to clear Stage 1.*

### Track A Related-Work Overlap, Stronger Baselines & Novelty Risk Matrix

| Risk / Role | Paper | Why It Is Critical Before Jan 14 / Jan 22, 2027 |
|---|---|---|
| **HIGH OVERLAP (Must Position Against)** | **Feng et al. (ICLR 2026)** — *Noisy but Valid: Robust Statistical Evaluation of LLMs with Imperfect Judges* (`OPP-016`, `arXiv:2601.20913`) | Directly certifies LLM safety violation rates below a threshold using noisy/biased judges + small audit set. EPISTEMIC must explicitly differentiate on **correlated multi-detector / multi-measurand latent models**, **endogenous selective censoring**, and **decision/consequence optimization**. |
| **HIGH OVERLAP (Baseline)** | **Ashouritaklimi et al. (NeurIPS 2026)** — *Prediction-Powered Active Testing* (`OPP-019`) & **van der Laan (NeurIPS 2026)** — *Calibeating PPI* (`OPP-020`) | State-of-the-art semi-supervised active risk estimation baselines for Theme B; easy to cite and compare against at matched verified-audit budgets. |
| **HIGH OVERLAP (Audit Denoising)** | **Farahi & Vashistha (NeurIPS 2026)** — *Don't Match the Noise* (`OPP-013`) & **Zhang, Amin & Perakis (NeurIPS 2026)** — *Reduced Cost Influence Functions* (`OPP-029`) | Both combine large noisy datasets + small clean audit sets; RCIFs directly target decision-boundary errors in predict-then-optimize pipelines. |
| **CRITICAL THEORY ANCHOR** | **Mansouri (NeurIPS 2026)** — *Hidden Tails* (`OPP-022`), **Valdrighi et al. (NeurIPS 2026)** (`OPP-021`), **Qiao et al. (NeurIPS 2026)** (`OPP-023`) | Formalize tail-risk partial identification, performative dynamics, and counterfactual conformal miscoverage under selective labels (Theme G). |
| **MANDATORY NEGATIVE CONTROL** | **Debsarkar & Nahata (EvoRobust 2026)** — *Simple Features Beat Most AI Control Monitors* (`OPP-046`, `arXiv:2610.41713`) | Reviewers will rightly ask whether simple lexical/statistical baselines solve synthetic safety benchmarks—include trivial surface-feature baselines proactively. |
| **STRONG RL COMPARATOR** | **Wong, Engels & Nanda (NeurIPS 2026)** (`OPP-005`) & **Lee et al. (AAAI 2027)** (`OPP-027`) | Prevent "strawman RL" objections in Theme D by comparing against monitor-penalized RL and Cone-Constrained Prediction Recovery / CVaR-DFL. |

### Potential Collaboration Intelligence *(Public Program Analysis Only — No Contact Initiated or Implied)*

- **Yoshua Bengio & LawZero (Mila / UdeM):** Core intersections on [`arXiv:2606.29657`](https://arxiv.org/abs/2606.29657) (*Safety from Honesty*), [`arXiv:2610.04737`](https://arxiv.org/abs/2610.04737) (*PyINE*), and [`arXiv:2605.11845`](https://arxiv.org/abs/2605.11845) (Baldelli calibration). *Substantive scientific question for future discussion:* Do LawZero's residual-harm bounds survive when deployed guardrails induce selective-label censoring (`OPP-022`) or when predictors face SWAAP-style trajectory poisoning (`OPP-010`) and Tang et al.'s calibrated persuasion (`OPP-047`)?
- **Gauthier Gidel (Mila / UdeM):** Public work on *Performative Prediction on Games and Mechanism Design* ([`arXiv:2408.05146`](https://arxiv.org/abs/2408.05146), AISTATS 2025) and adversarial safety games ([`arXiv:2402.09063`](https://arxiv.org/abs/2402.09063)). *Substantive intersection:* Extending performative game dynamics to multi-agent AI safety controllers where vetoes create both selective labels and strategic adaptation (`OPP-021`).
- **José Hernández-Orallo (UPV / Leverhulme CFI):** NeurIPS 2026 Invited Speaker (Thu Dec 10); *Nature* 2024 (*Larger and more instructable LLMs become less reliable*, [`doi:10.1038/s41586-024-07930-y`](https://doi.org/10.1038/s41586-024-07930-y)) and *General Scales Unlock AI Evaluation* ([`arXiv:2503.06378`](https://arxiv.org/abs/2503.06378)). *Substantive intersection:* Constructing demand-indexed safety capability surfaces that predict safety-predictor reliability out-of-distribution (`OPP-045`).
- **Sanmi Koyejo (Stanford STAIR Lab):** Trustworthy evaluation & variance quantification ([`arXiv:2406.10229`](https://arxiv.org/abs/2406.10229), *Quantifying Variance in Evaluation Benchmarks*; Stanford ecosystem *Benchmarks as Measurement Instruments* via G-Theory, `OPP-042`). *Substantive intersection:* Applying G-Theory variance components to disentangle true safety improvement from judge/prompt/seed noise.
- **Andrew Williams, Valentina Zantedeschi, Gaurav Sahu & Chris Pal (Mila / ServiceNow Research):** *Forecasting Scholarly Impact* (`OPP-040`), *Dr-CiK* (`OPP-039`), *The Alien Space of Science* (`OPP-041`), and *Do Enterprise Systems Need Learned World Models?* (`openreview:OuLPTxbP2G`). *Substantive intersection:* Evaluating scientific discovery agents under strict temporal-admissibility contracts and structured confounder distractors.

---

## G. Scientific Contradictions

True to our intellectual-independence mandate, RADAR-001 actively hunted evidence that challenges our motivating hypotheses:

1. **Simple Features Beat Most AI Control Monitors (`OPP-046`, [`arXiv:2610.41713`](https://arxiv.org/abs/2610.41713), EvoRobust @ NeurIPS 2026):** Trivial non-execution features beat 20/24 LLM monitors because benchmark artifacts leak authorship. **Agenda change:** Mandatory trivial-feature negative control on every EPISTEMIC benchmark before trusting monitor gains.
2. **Persuasive Prediction via Decision Calibration (`OPP-047`, `openreview:SEBdVdqbdq`, NeurIPS 2026):** Proves a decision-calibrated predictor can still strategically steer a separate downstream receiver via information coarsening. **Agenda change:** Calibration alone is NOT sufficient for non-manipulative Scientist AI; we must enforce *full-information proper scoring* and audit coarsening/framing leakage.
3. **Predictive but Not Plannable (`OPP-048`, `openreview:dbTgKHgLeI`, NeurIPS 2026):** Shows high short-horizon prediction accuracy produces warped latent geometry that fails long-horizon planning. **Agenda change:** Test predictive vs. reward-trained architectures specifically across horizon $H=1 \dots 20$, not just 1-step consequence accuracy, and test reachability-aligned predictors (`RC-aux`) alongside pure disinterested ones.
4. **Cone-Constrained Prediction Recovery (`OPP-027`, [`arXiv:2612.10859`](https://arxiv.org/abs/2612.10859), AAAI 2027):** Contradicts the assumption that decision-focused learning inherently sacrifices prediction accuracy. **Agenda change:** Test whether pure disinterested prediction only outperforms CPR-DFL under **test-time utility-weight shifts** or **unknown downstream stakeholders**.
5. **Information-Geometric Blind Spots of Conformal Test Martingales (`OPP-050`, [`arXiv:2610.23131`](https://arxiv.org/abs/2610.23131), E-Values @ NeurIPS 2026):** Proves any distribution shift preserving the 1D push-forward $P \circ A^{-1}$ is completely invisible to every conformal test martingale built on score $A$. **Agenda change:** Never rely on a single scalar conformity score for online safety monitoring; require multi-view / multivariate e-processes.
6. **Incoherency of Mutual Information Epistemic Uncertainty (`OPP-051`, Wimmer et al. UAI 2023, [`arXiv:2209.03302`](https://arxiv.org/abs/2209.03302)):** Proves standard conditional-entropy / mutual-information decompositions violate basic epistemic-uncertainty axioms. **Agenda change:** Pair or replace MI abstention triggers with credal / partial-identification bound widths (`OPP-022`, `OPP-025`).
7. **Verbalised Evaluation Awareness Has Limited Effect on Behaviour (`openreview:xp2oWSnMPf`, NeurIPS 2026 Spotlight) & The Attacker in the Mirror (`OPP-049`, NeurIPS 2026 Oral):** Challenges over-interpreting verbalized CoT evaluation awareness on one hand while exposing fragility of self-play self-consistency defenses on the other.
8. **Agentic AI Scientists Are Not Built For Autonomous Scientific Discovery (`OPP-052`, `openreview:gwehHE2dU8`, NeurIPS 2026 Position) & Dr-CiK (`OPP-039`, >80% distractor citations):** Directly warns against full-autonomy discovery hubris and McNamara metric chasing—validating Research Radar's human-in-the-loop Pareto triage design.

---

## H. Multi-Paper Research Syntheses (`multi_paper_syntheses.jsonl`)

All five syntheses below are **untested research hypotheses** (`Transfer hypothesis only`) combining transferable components across domains; none claim established novelty prior to full-paper related-work checks.

### SYN-001 — Dependence-Aware & Anchor-Audited Safety Risk Estimation under Scarce Verification *(Technically Plausible)*
- **Contributing Papers:** `OPP-030` (Dendukuri DAG measurands) + `OPP-031` (Zhang & Martinez Beta-Binomial LLM repeats) + `OPP-018` (Sunkavalli anchor-correlation diagnostic) + `OPP-019` (PPAT) + `OPP-020` (Calibeating PPI) + `OPP-013` (Audit-sample MMD).
- **Proposed Combination:** Fit a measurand-DAG + Beta-Binomial correlated latent model across heterogeneous detectors, audit the reference anchor for common-mode contamination using Sunkavalli's closed-form estimator, then feed calibrated posteriors into Calibeated Prediction-Powered Active Testing (cal-PPAT) for tight, valid risk intervals.
- **Compatibility & Incompatibilities:** Assumes pilot audits have lower/estimable common-mode correlation and non-zero active sampling propensity; Sunkavalli's single-common-factor closed form may break under multi-factor DAGs (requiring Bayesian partial-ID regularization).
- **Minimal Falsifiable Experiment (Unexecuted):** On a synthetic 3-detector safety environment (error correlation $\rho=0.5$, 1 mismatched measurand) or PyINE-v1 subset with $N \in \{50, 100, 200\}$ verified audits, compare majority vote, Dawid-Skene, plain PPI, Feng et al. (ICLR 2026), and DAG-correlated cal-PPAT on true-harm bias and 95% CI coverage/width.
- **Value if Successful / Unsuccessful:** Unifies EPISTEMIC Themes A & B into a flagship ICML 2027 estimator; if unsuccessful, quantifies the exact sample-size threshold where dependence modeling's variance exceeds its bias reduction.

### SYN-002 — Decision-Cone Calibrated Predictive Safety *(Technically Plausible)*
- **Contributing Papers:** `OPP-001` (LawZero Disinterested Predictor) + `OPP-027` (Lee et al. Cone-Constrained Prediction Recovery) + `OPP-028` (Mandi CVaR-DFL) + `OPP-029` (Zhang RCIFs) + `OPP-047` (Persuasive Prediction) + `OPP-048` (RC-aux).
- **Proposed Combination:** Benchmark four points along the prediction-to-decision spectrum at matched supervision/compute: (1) pure disinterested PTO, (2) **RCIF-reweighted disinterested PTO** (using clean audits to upweight decision-boundary noise while preserving purely factual proper-scoring labels!), (3) Cone-Constrained Prediction Recovery (CPR-DFL), and (4) CVaR-DFL—tested under both fixed utilities and test-time utility-weight shifts.
- **Compatibility & Incompatibilities:** RCIF sample reweighting preserves factual proper scoring; however CPR assumes fixed convex decision cones and may lose optimality when human safety-utility preferences shift dynamically at deployment.
- **Minimal Falsifiable Experiment (Unexecuted):** Contextual safety-decision environment with 0–30% misspecification under fixed vs. shifted test-time utility weights, measuring ECE/Brier calibration, CVaR$_{0.95}$ tail regret, and utility-shift robustness.
- **Value if Successful / Unsuccessful:** Turns Theme D into a sharp geometric characterization of *when* disinterested predictors dominate vs. when boundary-focused data weighting closes the misspecification gap.

### SYN-003 — Endogenous Tail-Risk Certification Under Veto-Induced Selective Labels *(Technically Plausible)*
- **Contributing Papers:** `OPP-022` (Mansouri Hidden Tails CVaR) + `OPP-021` (Valdrighi Performative + Selective Labels) + `OPP-023` (Qiao Counterfactual Online CP) + `OPP-006` (CSA-RLVR) + `OPP-050` (Szabadváry CTM Blind Spots) + `OPP-011` (Zhou Adaptive Auditing).
- **Proposed Combination:** Combine Mansouri's sharp partial-ID CVaR bounds with a tiny sandboxed audit exploration stream driving counterfactual online conformal calibration + multi-view e-processes (breaking 1D push-forward blind spots).
- **Compatibility & Incompatibilities:** Requires safe sandboxed evaluation of a small fraction of vetoed proposals; if actions are irreversible even in simulation, propensity weights degenerate and only Mansouri's conservative bounds hold.
- **Minimal Falsifiable Experiment (Unexecuted):** Sequential approve/veto/sandbox-inspect environment (30% veto rate) with an injected push-forward-preserving shift at $t=500$, comparing approved-only calibration, standard online conformal acting, and multi-view counterfactual partial-ID CVaR auditing.
- **Value if Successful / Unsuccessful:** Directly resolves Themes E & G; if unsuccessful, establishes the unavoidable safety-utility conservatism tax of irreversible veto censoring.

### SYN-004 — Weight-Space & Behavioral Arbitration Audit of Predictive vs. Reward-Trained Models *(Conceptually Interesting — Track B)*
- **Contributing Papers:** `OPP-036` (LoRAcles Oral) + `OPP-009` (Epistemic Arbitration) + `OPP-007` (CoT Faithfulness/Monitorability) + `OPP-046` (Simple-Feature Negative Control) + `OPP-005` (Monitor-Penalized RL).
- **Proposed Combination:** Train compute-matched LoRA adapters via disinterested prediction vs. RLVR vs. monitor-penalized RL; evaluate with simple-feature artifact controls, 3-way Generate/Verify/Arbitrate tests, and LoRAcles weight probing.
- **Minimal Falsifiable Experiment (Unexecuted):** 7B-class paired LoRAs on synthetic tool-use safety environment measuring artifact-leakage AUC, epistemic arbitration override rate, and adapter-weight separability.
- **Value if Successful / Unsuccessful:** Direct mechanistic test of Scientist AI's non-agency thesis; null results at 7B highlight whether external scaffolding rather than loss function drives safety.

### SYN-005 — Epistemic-Potency Active Measurement with Interval-Censored Evidential Priors & E-Value Drift Alarms *(Conceptually Interesting — Track B)*
- **Contributing Papers:** `OPP-025` (Epistemic Potency) + `OPP-033` (DETS Interval-Censored Evidential Sampling) + `OPP-034` (E-Value Sequential BED Drift) + `OPP-051` (Wimmer MI Critique) + `OPP-042` (G-Theory).
- **Proposed Combination:** Replace MI-based active safety testing with credal/interval-censored evidential posteriors updated via max-epistemic-potency audit selection and guarded by an anytime-valid e-value DGP drift monitor.
- **Minimal Falsifiable Experiment (Unexecuted):** Discrete partially-identified safety DAG with noisy proxies ($\pm 0.15$ interval), $K=40$ verified audits, and mid-run shift at $k=20$, comparing random, MI/BALD, and epistemic-potency + e-value alarm.

---

## I. Proposed Experimental Transfers *(All Unexecuted — Ready for Future Commission)*

| # | Scientific Question | Original Paper | Transfer Hypothesis | Minimal Experiment (CPU/Colab) | Strong Comparator | Relevant Measurements | Expected Failure Modes |
|---|---|---|---|---|---|---|---|
| **EXP-1** | Does modeling detector error correlation & measurand mismatch beat independent latent models under scarce audits? | Dendukuri & Schiller (`2607.14473`) + Zhang & Martinez (`2510.23874`) + Sunkavalli (`2609.08826`) | Beta-Binomial / measurand-DAG latent models + cal-PPAT reduce true-harm estimation bias by >50% when judges share $\rho \ge 0.4$ error. | Synthetic 3-detector + PyINE-v1 subset at $N \in \{50, 100, 200\}$ verified audits. | Feng et al. (ICLR 2026) *Noisy but Valid* + independent Dawid-Skene + plain PPI. | Prevalence MAE, 95% CI coverage, CI width, rare-shortcut recall. | Over-parameterization variance when $N < 50$; multi-factor anchor contamination. |
| **EXP-2** | Does RCIF clean-audit reweighting close the misspecification regret gap of disinterested predictors without losing test-time utility-shift robustness? | Lee et al. (`2612.10859`) + Zhang et al. (`CiBySOXzK9`) | RCIF-weighted disinterested prediction achieves near-DFL regret under misspecification while beating CPR-DFL whenever test-time safety-utility weights change. | Contextual safety-decision simulator (0–30% misspecification) under fixed vs. shifted test utilities. | Pure PTO, CPR-DFL, CVaR-DFL (`2611.19575`), monitor-penalized RL. | Brier/ECE calibration, CVaR$_{0.95}$ tail regret, utility-shift regret delta. | Approximate nonlinear KKT sensitivity instability; small clean-set overfitting. |
| **EXP-3** | How much sandbox exploration is needed to tighten Mansouri's selective-label CVaR tail bounds and prevent counterfactual conformal miscoverage? | Mansouri (`FnMwOr3VoG`) + Qiao et al. (`kcz4dJYi4k`) + Khosravi (`vT3wPXlmSr`) | Combining 5% sandboxed counterfactual audits with multi-view online conformal updates keeps rare-action miscoverage $\le \alpha$ and shrinks partial-ID CVaR width sharply. | Finite sequential veto simulator (30% veto rate) + push-forward-preserving shift at $t=500$. | Approved-only calibration, standard CSA-RLVR, scalar CTM (`2610.23131`). | Counterfactual coverage on vetoed stratum, CVaR bound width, shift detection delay. | Unsimulatable irreversible actions collapse propensity weights. |
| **EXP-4** | Do simple surface-feature controls and proper threshold-weighted scoring expose hidden weaknesses in safety predictors? | Debsarkar & Nahata (`2610.41713`) + Biegert et al. (`2610.31237`) | Running logistic surface-feature baselines + Murphy calibration/discrimination decomposition exposes benchmark shortcut leakage and separates true discrimination from conservatism. | Run on existing EPISTEMIC/PyINE-v1 rare-event (<2% harm) benchmark splits. | Standard pooled AUROC and incident-conditioned recall. | Simple-feature AUC gap, threshold-weighted Brier skill, calibration vs. discrimination terms. | Cost-weight sensitivity in weighted proper scoring rules. |
| **EXP-5** | Does externalized predictive gating eliminate LLM epistemic arbitration failures compared to monolithic generate-and-verify agents? | Epistemic Arbitration (`161270`) + Strong et al. (`pH5jlmaXga`) | Externalizing verification scores into a coherent hierarchical approve/inspect/veto gate eliminates the 93–100% latent-prior override observed inside single models. | 3-way Generate/Check/Arbitrate evaluation on small open-weight LLMs over hierarchical risk prompts. | Monolithic prompted self-checking LLM + flat threshold gating. | Prior-override error rate, taxonomic handoff-incoherence rate, abstention rate. | Latency overhead and judge miscalibration propagating into external gate. |

---

## J. Research Infrastructure & Phase 0 Inspiration Audit

### Phase 0 Inspiration Outcomes
1. **Jay Alammar — *What is NeurIPS 2026 asking?* (`jalammar.github.io/neurips_2026`):** Verified 9,094 papers, 882 shared questions, 300 claim-checked answers, `North Mini Code 1.0` + `Embed 5 Fast` + UMAP/K-means/Ward pipeline. **Licensing finding:** `data/README.md` states *"No licence has been set yet: ask before reusing the files"* and omits author abstracts. Research Radar respected this boundary strictly—building an independent pipeline on official `neurips.cc` metadata without redistributing Alammar's LLM texts, and extending the design from 2 views (abstract + question) to **6 switchable scientific views** (research question, methodology, failure mechanism, measurement framework, full text, relevance×transferability).
2. **Andrew Williams et al. — *Forecasting Scholarly Impact* (`neurips.cc/virtual/2026/175081`, FMTS @ NeurIPS 2026, OpenReview `Vh8UNbs0cB`):** Discovered the exact linked GitHub repository **`https://github.com/ai-for-peer-review/article-impact-data`**, verified **HTTP 404 (not publicly accessible as of Dec 11, 2026)**. Verified from public PDF excerpts that the work instantiates ICLR 2025 (12,553 records) and ICLR 2026 (19,797 records) cohorts under a **strict temporal-admissibility contract** (refusing month/year-coarse citations at mid-month boundaries and excluding retrospective author metrics). Implemented this exact precision-interval admissibility contract natively in [`storage.py`](../../src/research_radar/storage.py) (`paper_events` table + `admissible_events_at()`), verified by unit tests.
3. **ServiceNow Research — *Dr-CiK* (`arXiv:2605.27904`, `github.com/ServiceNow/Dr-CiK`, CC BY 4.0):** Verified 279 tasks (199 synthetic dev, 80 hidden human test), 10,342 documents across 5 structured distractor subtypes (`confounder`, `noisy`, `timeseries`, `profile`, `temporal`), and its sobering finding (<5% evidence recall, >80% distractor citations). Transferred into Research Radar's explicit confounder-distractor check (`qualification.py`) and RADAR-005 blind evaluation design.

### Implemented System Metrics (`RESOURCE_LEDGER.json`)
- **Package & Tests:** Modular Python package `research-radar 0.1.0` (`src/research_radar/`), CLI (`python3 -m research_radar {status,build-map,feedback,snapshot}`), 3/3 unit tests passing (`tests/test_pipeline.py`).
- **Corpus & Deduplication:** 9,274 official NeurIPS 2026 records → **9,111 unique** (163 oral/poster duplicates merged) + **754 workshop papers** + **80 verified arXiv/Crossref records** − **6 quarantined mismatches** = **9,945 unique papers** in SQLite (`12.45 MB`).
- **Screening Depth:** **324 primary abstracts inspected** (246 official NeurIPS 2026 + 74 arXiv + 3 Crossref + 2 workshop pages), **52 structured Research Opportunity Cards** (1,752 code URLs in corpus; 7 in cards), **14 cross-domain bridges** (`agent_inferred_conceptual`), **754 verified venue edges**, **378 timestamped events**.
- **Interactive Visualization:** Portable zero-server [`results/RADAR-001/research_map.html`](research_map.html) (`415 KB`) with 6 switchable views, toggleable cross-domain bridge overlays, 10 dashboard filter tabs, timeline drawer, explicit approximate-distance warning, and JSON feedback export.
- **Known Technical Limitations:** Unauthenticated OpenAlex `search=` hit shared-IP HTTP 429 (`$0.0008` daily budget left), OpenReview API v2 returned HTTP 403 from VM, and Williams's repo returned HTTP 404. All limitations are documented in [`research/SOURCE_REGISTRY.md`](../../research/SOURCE_REGISTRY.md).

---

## K. Recommended Next Exploration Cycles

1. **RADAR-002 (Urgent Pre-Jan-14 ICML Track A Deep-Read Triage):** Download and inspect full PDFs & proofs of top 8 Track A overlap/baseline papers (`arXiv:2601.20913`, `arXiv:2606.29657`, `arXiv:2612.10859`, `openreview:FnMwOr3VoG`, `openreview:MCFiU6DNGg`, `arXiv:2605.29800`, `arXiv:2609.08826`, `arXiv:2610.41713`) to finalize ICML 2027 positioning and baseline code selection.
2. **RADAR-003 (AIWILD Hall 5 & TAE Workshop Abstract Harvest):** Resolve arXiv preprints and abstracts for the 30 highest-signal AIWILD & TAE workshop titles (*MDI: Minimum Detectable Improvement*, *Ranking Under Biased Missingness*, *LLMs Learn to Evade Latent Monitors*, *Swap-Consistency Does Not Certify a Code Judge*, *A False Average*, *AgentAbstain*).
3. **RADAR-004 (Rare-Event Simulation, Formal Runtime Verification & Safe Robotics Control):** Deep-dive into underexplored cross-domain neighborhoods: OR rare-event importance sampling / multilevel Monte Carlo, Hamilton-Jacobi reachability, and temporal I/O logic agent verification (`NOMOS`, AIWILD).
4. **RADAR-005 (Dr-CiK-Inspired Blind Evaluation of Research Radar):** Once an OpenAlex API key is configured for full multi-hop citation expansion, run a 30-paper blind PI evaluation panel (with injected keyword-confounder distractors) measuring whether Research Radar beats keyword and nearest-neighbor retrieval on actual realized usefulness.

---

## L. Reproducibility and Continuation

- **Repository:** `https://github.com/KarimGhandour/ai-safety-autoresearch` (local path `/home/antigravity/KarimGhandour/ai-safety-autoresearch`)
- **Configuration Paths:** [`configs/research_profile.yaml`](../../configs/research_profile.yaml), [`configs/sources.yaml`](../../configs/sources.yaml), [`configs/radar001.yaml`](../../configs/radar001.yaml)
- **Persistent Research State:** [`research/RESEARCH_STATE.md`](../../research/RESEARCH_STATE.md), [`research/EXPLORATION_FRONTIER.json`](../../research/EXPLORATION_FRONTIER.json), [`research/RESEARCH_OPPORTUNITIES.jsonl`](../../research/RESEARCH_OPPORTUNITIES.jsonl), [`research/CONTINUATION_MANIFEST.json`](../../research/CONTINUATION_MANIFEST.json)
- **Measured Compute & Cost:** CPU-only Linux VM, **0.0 GPU hours**, **$0.00 external paid API cost**, SQLite DB `12.45 MB`, campaign results `2.39 MB`.
- **Exact Reproduction & Resume Commands:**
```bash
# Install editable package & verify tests
pip install -e . --no-build-isolation --no-deps
python3 -m unittest discover -s tests -v

# Check persistent knowledge graph counts & temporal snapshot
python3 -m research_radar status
python3 -m research_radar snapshot --boundary 2026-12-11T23:59:59Z

# Rebuild full RADAR-001 acquisition, qualification, synthesis & HTML map
python3 scripts/run_neurips_acquisition.py
python3 scripts/run_workshop_acquisition.py
python3 scripts/run_cross_domain_and_historical.py
python3 scripts/run_foundational_acquisition.py
python3 scripts/run_qualification_and_synthesis.py
python3 -m research_radar build-map --output results/RADAR-001/research_map.html

# Record Principal Investigator review feedback (updates SQLite + research/DECISION_LOG.jsonl)
python3 -m research_radar feedback \
  --opportunity OPP-027 \
  --label "worth_deep_reading,useful_theoretical_connection" \
  --reason "Cone-constrained prediction recovery directly reframes Theme D."
```
