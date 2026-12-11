# RADAR-003 — Cross-Domain Scientific Discoveries (Track B1–B8)

**Campaign:** RADAR-003  
**Allocation Discipline:** Approximately **38% of RADAR-003's discovery attention** was dedicated to genuinely cross-domain communities outside AI safety, including **~13% Serendipity allocation (B8)** deliberately preserved for long-horizon scientific foundations not forced onto EA-007D or the ICML 2027 deadline.  
**Evidence Standard:** Each discovery specifies its exact primary source, evidence level, structural similarity, transferable component, and realistic reasons the transfer could fail.

---

## B1. Robotics and Active Perception

Robotics has struggled for three decades with the physical embodiment of EPISTEMIC's problem: a robot must decide whether to move safely, re-sense, or distrust its own sensors—while every sensing motion consumes energy, takes time, and can alter the environment.

1. **Task-Driven Active Perception vs. Pure-Entropy Exploration (`AP2-POMDP`, IJCAI 2019; `Plan2Sense`, NeurIPS 2026 `openreview:g9ZhljQuww`; `abstract_inspected`):**
   - *Structural Similarity:* Standard robotics active perception ($\rho$-POMDP, POMDP-IR) maximizes state-belief entropy reduction—the robotics exact analogue of pure mutual-information exploration in LawZero Sec. 3.8.1 and InstructionWorld's 100%-querying info-gain baseline. `AP2-POMDP` and `Plan2Sense` separate **task-relevant information gathering** from wasteful global map uncertainty reduction.
   - *Transferable Component:* Decision-conditioned belief pruning that evaluates sensing actions strictly by their change to the optimal physical control policy.
   - *Transfer Failure Mode:* Assumes known physical camera/LiDAR noise models; fails silently under adversarial sensor spoofing or inverted observation polarity.
2. **Belief-Space Planning with Foundation Models as Uncertainty Estimators (`arXiv:2504.03245v1`; `abstract_inspected`):**
   - *Structural Similarity:* Uses VLMs/foundation models as belief-space uncertainty estimators for robotic manipulation, triggering replanning upon unexpected observations.
   - *Critical Limitation / Negative Evidence:* Explicitly assumes **clean observation likelihoods** during planning—demonstrating that even state-of-the-art robotic belief-space planners lack internal sensor-law skepticism and handle observation-model failure only reactively after surprise occurs.
3. **Multimodal Covariance Steering with Active Probing (`arXiv:2602.14540v1`; `abstract_inspected`):**
   - *Structural Similarity:* Dual-control formulation coupling chance-constrained trajectory steering with active probing inputs that disambiguate multimodal hypothesis branches (e.g., unknown friction or obstacle intent) while guaranteeing safety probability bounds.
   - *Transferable Component:* **Chance-constrained active probing**—designing low-risk investigative probes that explicitly maintain hard trajectory safety during the investigation itself (addressing EPISTEMIC's gap where *investigations themselves can carry risk*!).
   - *Transfer Failure Mode:* Relies on Gaussian-mixture linearized dynamics; transferring to discrete language/agent action spaces requires discrete belief-space relaxation.

---

## B2. Scientific Machine Learning and Autonomous Laboratories

Autonomous laboratories confront the *exact* scientist dilemma: Bayesian optimization maximizes a scalar objective without building testable causal understanding or actively trying to falsify its own beliefs.

1. **SynAgent — Verify–Falsify Hypothesis-Driven Materials Synthesis (`arXiv:2609.18598v1`, Sept 16, 2026; Izumi Takahara, Kazunori Nishio, Akira Aiba, Shigeru Kobayashi, Univ. of Tokyo & Rigaku Corp.; `full_paper_inspected`):**
   - *Problem & Method:* Physical self-driving laboratory for $\text{LiCoO}_2$ (001) thin-film deposition integrating multimodal XRD patterns and SEM micrographs. Instead of scalar black-box BO, SynAgent maintains an explicit, revisable natural-language model of synthesis mechanisms, dynamically synthesizes data-analysis skills, and executes a **verify–falsify protocol**: deliberately selecting experimental conditions **predicted to fail** as well as conditions predicted to succeed to counteract confirmation bias and anchoring.
   - *Reported Finding (18 physical experiments):* Discovered an abrupt crystallization threshold and narrow optimal growth window ($650\text{–}690\,^\circ\text{C}$) while producing a human-auditable scientific explanation.
   - *Structural Transfer to EPISTEMIC:* Directly informs EPISTEMIC's `CROSS-CHECK` / `EXPAND` action design! A purely Bayesian utility maximizer rarely tests regions it already believes to be high-risk or settled; an explicit **falsification budget** testing predicted-failure boundary points exposes misspecified observation laws and hidden cliffs before deployment.
   - *Transfer Failure Mode:* In physical safety oversight, deliberately executing "predicted-to-fail" actions on live targets is unsafe—falsification tests must be restricted to **safe off-line reference probes (`CALIBRATE`) or sandboxed counterfactuals**, not live hazardous deployments!
2. **PRIS — Active Refutation for Scientific Discovery (`arXiv:2609.01209v2`, Nov 2026; `abstract_inspected`):**
   - *Method & Reported Result:* Uses active refutation to learn physical plausibility laws over candidate crystal structures, cutting expensive DFT quantum-chemistry evaluations by **67.3%** while retaining **99.2%** of valid target discoveries.
   - *Transferable Component:* Framing investigation as **active refutation of plausibility boundaries** (eliminating implausible hypotheses cheaply before invoking expensive high-fidelity oracles), closely paralleling hierarchical cheap-monitor $\to$ expensive-audit cascades.

---

## B3. Medicine and Diagnostic Decision-Making

**Clinical biostatistics is arguably the single closest mature empirical literature to EPISTEMIC.** Physicians routinely decide whether to treat immediately, abstain/watchfully wait, order a costly imperfect diagnostic test, or question the calibration of the assay itself—using historical cohorts crippled by verification bias and imperfect gold standards.

1. **Simultaneous Verification Bias and Imperfect Gold Standards (`arXiv:2012.11215v3`, Gabriel Ziegler, Univ. of Edinburgh; `full_paper_inspected`):**
   - *Exact Contribution:* Proves sharp closed-form partial-identification bounds for PPV (**Prop. 2**, Cor. 1–2), NPV (**Prop. 3**, Cor. 3–4), and **Combined Multi-Test Sequences** (**Prop. 4**) when patients receive the reference test $y$ selectively ($t=1$, verification bias) AND the reference test itself is imperfect.
   - *Structural Mapping:* Maps 1-to-1 onto safety-monitor auditing (`SchwinnL/LLMJudgeReliability` StrongREJECT-filtered evaluation, and EPISTEMIC's audit of a fast monitor against an imperfect human/LLM reference judge).
   - *Transfer Failure Mode:* Bounds can be wide in the assumption-free case `(C)` without monotonicity or known sensitivity floors on the reference test's false-negative rate.
2. **Differential Verification Bias & Conditional Test Dependence (`PMC3115446`; `PMC6788703` systematic review; `abstract_inspected`):**
   - *Core Insight:* Distinguishes **incomplete verification** (untested cases missing) from **differential verification** (positive screens get an invasive gold standard while negative screens get cheap clinical follow-up—*two different reference measurands*!). Shows that treating differential reference standards as equivalent creates severe bias whenever test errors correlate conditionally on disease spectrum (**spectrum bias**).
   - *Transfer to EPISTEMIC:* Directly reinforces RADAR-002's measurand-DAG warning (`OPP-030`): evaluating safety actions that pass a guardrail via passive user-complaint logs while evaluating vetoed actions via human red-teamers creates **differential verification bias** across two distinct measurands!
3. **Robust POMDP for Personalized Lung Cancer Screening (`arXiv:2609.12007v1`, Sept 2026; Tong Li, Iakovos Toumazis et al., Univ. of Houston & MD Anderson; `intro_and_methodology_inspected`):**
   - *Method & Result:* Places $\ell_1$-norm ambiguity sets around lung-cancer progression transitions on NLST smoker cohorts and solves via robust PBVI. Outperforms the nominal ENGAGE screening policy in out-of-sample QALYs and reduces lung-cancer deaths across perturbed progression parameters, at the cost of extra LDCT scans and false positives.
   - *Crucial Limitation:* Explicitly fixes LDCT test sensitivity/specificity at nominal values—leaving **diagnostic-instrument uncertainty** unmodeled, a direct mirror of why EPISTEMIC needs observation-kernel robustness rather than transition robustness alone.

---

## B4. Industrial Reliability and Control Theory — Active Fault Diagnosis (AFD)

**MAJOR CROSS-DOMAIN DISCOVERY:** Control theory's **Active Fault Diagnosis (AFD)** community has mathematically solved—for dynamical physical systems—the exact epistemic distinction between *(a) a dangerous underlying process state*, *(b) a failed sensor*, *(c) a failed actuator*, and *(d) an unmodeled external disturbance*, while enforcing **hard runtime safety constraints** during the diagnosis!

1. **Distributionally Robust Nonlinear Active Fault Diagnosis (`arXiv:2108.05091v1`, Ioannis Tzortzis & Marios M. Polycarpou, KIOS CoE, Univ. of Cyprus; `full_paper_inspected`):**
   - *Method & Theorem III.3:* Models candidate healthy/faulty system & sensor modes $i \in \{0, \dots, n_f - 1\}$ with **distributionally uncertain output densities** inside a Total Variation (TV) ball around nominal Gaussian approximations. Designs an auxiliary probing input $u$ minimizing an analytical upper bound (**Theorem III.3, Eq. 9**) on pairwise overlap $1 - d_{\text{TV}}(\tilde{f}^{[i]}, \tilde{f}^{[j]})$ across all fault hypotheses while keeping the closed-loop system inside safe operating bounds.
2. **Closed-Loop Set-Membership & Chance-Constrained AFD (Raimondo et al. 2016, *Automatica*; Mesbah et al. 2017; Heirung & Mesbah 2019, *Annu. Rev. Control*; `abstract_inspected` / foundational references):**
   - *Core Idea:* Injects minimal-energy "separating inputs" that guarantee disjoint reachable output zonotopes across candidate fault models (finite-time guaranteed isolation!) while preserving chance-constrained / Control Barrier Function (CBF) runtime safety.
   - *Why This Matters Deeply for EPISTEMIC:*
     - Provides a **much cleaner, stronger classical baseline** than unconstrained learned investigation controllers: before training a neural epistemic controller, EPISTEMIC should ask whether **set-membership / TV-separation active probing** on candidate observation laws already achieves near-optimal calibration under hard safety constraints!
     - Directly formalizes *safe investigation*: the investigative probe itself must satisfy runtime safety invariants.
   - *Transfer Failure Mode:* Classical AFD assumes continuous low-dimensional state-space equations and finite known fault catalogs; adapting to high-dimensional discrete agent/LLM environments requires surrogate low-dimensional sufficient statistics (connecting directly to A4 Le Cam deficiency!).

---

## B5. Rare-Event Simulation and Reliability Engineering

1. **Multifidelity Risk and Reliability Analysis (`arXiv:2611.05087v1`, Nov 3, 2026; Anirban Chaudhuri & Karen Willcox, UT Austin; `intro_and_methodology_inspected`):**
   - *Method:* Synthesizes three distinct multifidelity paradigms for estimating rare failure probabilities $P_f$ and tail risk ($\text{CVaR}_\alpha$) when a high-fidelity oracle is expensive and low-fidelity surrogates are biased: (i) **Multifidelity Control Variates (MFCV / MFMC)** (exact unbiasedness via variance reduction, analogous to PPI/PPAT); (ii) **Multifidelity Importance Sampling (MFIS)** (uses cheap surrogate to build biasing distribution, then reweights exact oracle evaluations—*critically requires support coverage!*); and (iii) **Multifidelity Active Learning (MFAL)** (adaptively queries high-fidelity oracle near the failure limit-state boundary $g(x)=0$).
   - *Critical Epistemic Distinction Enforced:* Chaudhuri & Willcox's taxonomy makes explicit why **importance sampling CANNOT discover rare failure mechanisms outside the proposal's support**—separating (1) efficient simulation of a known rare mechanism (MFIS / Finkel & O'Gorman 2026 *JAMES* **TEAMS** multilevel splitting, 5–10× speedup), from (2) learning a missing failure boundary (MFAL / RESuM ICLR 2025), and (3) certifying tail risk under model uncertainty.
2. **Bi-Level Epistemic Allocation Between Simulation and Physical Experimentation (*Reliab. Eng. Syst. Saf.* v254, 2025; `abstract_inspected`):**
   - *Structural Similarity:* Explicitly models the exact two-level resource tradeoff between **running more internal model simulations (`THINK`)** to shrink numerical/Monte-Carlo error vs. **acquiring a physical laboratory test (`OBSERVE`/`CALIBRATE`)** to shrink model-form epistemic uncertainty!
   - *Transferable Component:* Variance-of-variance / expected value of partial perfect information decomposition that stops internal compute (`THINK`) the moment model-form uncertainty dominates Monte Carlo variance—preventing "delusional over-thinking" inside a misspecified model!

---

## B6. Information Theory and Representation Learning

1. **D-JEPA — A Decision-Aligned Latent World Model (`arXiv:2609.24749v1`, Sept 21, 2026; Shuaijun Liu, Chengyu Wu, Qifu Wen, Feiyang You, Chenglong Zhang, Shuyang Hao, Xi Lin, Ningxin Su, HKUST-GZ / BU / SJTU; `full_paper_inspected`):**
   - *Core Diagnosis (Sec. 3: The Decision-Local Prediction Gap):* *"A predicted future can look closer to the goal yet lead to a worse action."*
   - **Proposition 1 (Global Agreement and Decision Error):** Proves formally that globally accurate latent predictive agreement (low world-model MSE / cosine error) **cannot guarantee correct action selection**—small prediction errors aligned with the decision boundary flip optimal actions while large orthogonal prediction errors are harmless.
   - *Method:* Retains complete-set JEPA predictive representations while learning bounded decision-aligned relational corrections focused on the decision-relevant subset.
   - *Comparison vs. Simple Statistical Representations & EPISTEMIC:* D-JEPA directly validates EPISTEMIC's three-way separation between **semantic similarity $\neq$ predictive relevance $\neq$ decision relevance**. However, just like Action-BED (`2606.23662`) and `OPP-028`/`OPP-029`, aligning a latent world model to *one* downstream decision boundary risks losing **consequence invariance** when the safety threshold or utility changes! Simple structured statistical representations (e.g., calibrated sufficient-statistic probability vectors preserving restricted Le Cam deficiency across a *family* $\mathcal{D}$ of thresholds) remain a mandatory baseline against JEPA-style learned world models (`DT-JEPA` `2610.32657`, `TD-JEPA` ICLR 2026, `Do-JEPA` ICLR 2027).

---

## B7. Agent Trajectories and LLM Evaluation

1. **Agentic Uncertainty Quantification (`arXiv:2601.15703v1`, Jan 22, 2026; Jiaxin Zhang, Caiming Xiong, Chien-Sheng Wu, Prafulla Kumar Choubey, Kung-Hsiang Huang, Salesforce AI Research; `full_paper_inspected`):**
   - *Contribution:* Decouples long-horizon agent reliability into **Forward Uncertainty Propagation** (System 1: Uncertainty-Aware Memory `UAM` retaining verbalized confidence & explanations to dampen the "Spiral of Hallucination") and **Inverse Uncertainty Calibration** (System 2: Uncertainty-Aware Reflection `UAR` triggering targeted tool switching or retrieval), paired with trajectory-level calibration metrics.
   - **Goldmine Failure Taxonomy (Sec. 4):** Classifies agent reflection trajectories into 4 regimes: *(1) Validation* (high $\to$ high, success), *(2) True Correction* (low $\to$ high, success), ***(3) Delusional Confirmation (low $c_{\text{init}} \to$ high $c_{\text{final}}$, FAILURE!)***, and *(4) Unresolved Doubt*.
   - *Transfer to EPISTEMIC:* **"Delusional Confirmation"** is the exact LLM-agent manifestation of uncalibrated self-investigation—reflecting (`THINK`) without external verification (`CALIBRATE`) inflates agent confidence while preserving error! Measuring the Delusional Confirmation Rate on investigation trajectories is an immediately transferable process-evaluation metric.
2. **AgentAbstain (`arXiv:2607.10059`, NeurIPS 2026 Oral; `github.com/AntiQuality/agentabstain`, MIT; `abstract_inspected` / repo verified):**
   - Evaluates tool-using agents across 8 abstention scenarios with paired answerable/unanswerable tasks, directly testing *when an agent knows it does NOT know enough to act*.
3. **DeepVerifier (ACL 2026 Findings, Wan et al.; `abstract_inspected`), TraceML (NeurIPS 2026 Datasets), & Princeton Shadow Evaluations (`abstract_inspected`):**
   - *DeepVerifier* maps a 555-failure taxonomy of Deep Research Agents (`DeepVerifier-4K`) distinguishing valid evidence-gathering processes from lucky final answers; *Shadow Evaluations* shows frontier agents can execute engineering loops while failing open-ended scientific judgment—validating why EPISTEMIC must measure intermediate epistemic states rather than final accuracy alone.

---

## B8. Serendipity Allocation (~13% — Long-Horizon Foundations Outside Current Scope)

Deliberately stepping outside both AI safety and EA-007D's immediate experimental grid yields **two deep mathematical traditions** that could reshape EPISTEMIC's post-ICML theoretical trajectory:

1. **Economics of Information & Axiomatic Rational Inattention (Sims 2003, 2006; de Oliveira, Denti, Mihm, Ozbek 2017, *J. Econ. Theory*; Robson, Samuelson, Steiner 2023, *AER: Insights*; `foundational literature / abstract_inspected`):**
   - *Unexpected Structural Connection:* Economists studying **Rational Inattention (RI)** prove representation theorems characterizing *which* observation-acquisition strategies can arise from an agent paying a Blackwell-monotone information cost $C(E)$ across arbitrary menus of downstream decision problems!
   - *Why It Matters Long-Term:* **de Oliveira et al. (2017)** characterize menu-dependent costly information acquisition axiomatically via Blackwell dominance, while **Robson, Samuelson & Steiner (2023)** prove a striking duality between **Shannon/KL information acquisition costs**, **KL model-misspecification robustness**, and **long-run evolutionary/stochastic growth**! For Scientist AI, this hints at a principled axiomatic cost functional over *families of future downstream decision menus*—potentially resolving the tension between consequence invariance (zero task coupling) and decision-focused acquisition (single-task coupling) via **menu-level rational inattention**!
   - *Why Not Forced Into ICML 2027:* Developing menu-level rational inattention under partial identification is a full theoretical paper in its own right; preserve as a post-ICML foundational track.
2. **Nonparametric Imprecise Probability & Credal Hypothesis Testing (`arXiv:2410.12921v2`, Chau, Schrab, Gretton, Sejdinovic, Muandet, AISTATS 2025; `full_paper_inspected`):**
   - *Unexpected Structural Connection:* Connects the imprecise-probability / credal-set community (Walley 1991; Augustin et al. 2014) directly to modern RKHS kernel testing via **Kernel Credal Discrepancy (KCD)** (Table 1; Prop. 1; Thm. 5 adaptive sample splitting).
   - *Why It Matters Long-Term:* Almost all of ML safety treats epistemic uncertainty as either a single probability distribution or a scalar variance. Credal sets natively represent **partial identification AND model ambiguity simultaneously**, and KCD provides the first sample-based, nonparametric statistical test of whether newly observed empirical trajectories violate an agent's credal belief set ($H_{0,\in}: P_{\text{real}} \in \mathcal{C}_{\text{agent}}$)—offering a clean mathematical foundation for **open-world $M$-open falsification** across arbitrary structured data (graphs, text embeddings, agent trajectories)!
