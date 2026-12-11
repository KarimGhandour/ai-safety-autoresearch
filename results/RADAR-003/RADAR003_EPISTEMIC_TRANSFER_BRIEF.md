# RADAR-003 — Prioritized EPISTEMIC Methodological Transfer Brief (Strictly $\le$ 5 Recommendations)

**Campaign:** RADAR-003  
**Policy & Boundaries:** Strictly **5 prioritized, experimentally actionable recommendations** for future PI-commissioned work in EPISTEMIC. **Zero experiments were executed in EPISTEMIC**, zero files in `KarimGhandour/epistemic-predictor` were cloned or modified, and Codex's parallel campaign `EAR002-EA007D-001` was neither duplicated, interrupted, nor assumed to have completed.

---

## Priority 1 — Head-to-Head Consequence-Invariance & Adaptive-`STOP` Benchmark Against ARED (`arXiv:2612.11038`) on `TestBED` (`arXiv:2611.06633`)
- **Expected Scientific Value:** **CRITICAL (Decisive for ICML 2027 Option 1 Novelty Defense).**
- **Source Provenance:** Kerrigan, Huang, Rainforth (`2612.11038v1`, `full_paper_inspected`); Kerrigan, Hedman, Iqbal, Rainforth (`2611.06633v1`, `github.com/testbed-benchmark/testbed`, Apache-2.0); Rossa, Phillips, Rainforth (`2606.23662v2` App. G.1.3 Table 21).
- **Exact Methodological Transfer:**
  1. Adopt Oxford's open-source `TestBED` (`Source Location` and `Temporal Discounting`) as a neutral third-party simulator environment.
  2. Implement **ARED** (KL-regularized min–min–max LSE, `2612.11038` Prop. 4), **Action-BED**, **Sibson $\alpha$-MI (`2603.14094`)**, **No-Investigation**, and **Random** baselines alongside a decoupled consequence-invariant predictor + adaptive `STOP`/`CALIBRATE` scaffold.
  3. Add two stress tests absent from ARED: (a) **unseen test-time safety-threshold / utility swaps** (testing whether ARED's single-loss coupling collapses like Action-BED Table 21 while decoupled robust investigation transfers); and (b) **per-query investigation cost with adaptive `STOP`** (testing whether adaptive stopping beats fixed-horizon ARED and justifies itself against `No-Investigation`).
- **Pre-Registered Falsifier:** If ARED matches or outperforms decoupled robust investigation across *both* unseen safety-threshold swaps and cost-penalized adaptive stopping, abandon the consequence-invariant investigation superiority claim immediately!
- **Feasibility:** Low–Moderate effort (Apache-2.0 PyTorch suite; fast CPU/Colab runs).

---

## Priority 2 — Joint Selective-Label + Noisy-Judge Sharp Partial-ID Bounds & Anchor-Contamination Pre-Test (`uChoQnR1tj` + `2012.11215` + `OPP-018`) on `VerifyBench/ljer` (`OPP-031`)
- **Expected Scientific Value:** **VERY HIGH (Directly Resolves RADAR-002's Biggest Open Gap & Anchors ICML Option 2).**
- **Source Provenance:** Richardson, Coston, Rambachan (TAE @ NeurIPS 2026 `uChoQnR1tj`); Ziegler (`2012.11215v3`, Props. 2–4); Sunkavalli (`OPP-018`, `2609.08826v1`, Thm. 1 & Cor. 1); Zhang & Martinez (`OPP-031`, `2510.23874v5`, `github.com/google-research/ljer`, Apache-2.0); Agrahari & Joji (`J2Yg9vJcYb`, PPI++ vs. $1/J^2$ Rogan–Gladen).
- **Exact Methodological Transfer:**
  1. Replace any naive composed selective-label + noisy-judge bounds (proved invalid at `85.2%` coverage by `uChoQnR1tj` Lemma 1) with **joint sharp bounds (`uChoQnR1tj` Prop. 4 / Ziegler `2012.11215` Props. 2–4)** parameterized jointly by missingness sensitivity $\Gamma_D$ and measurement error $\Gamma_C$.
  2. Require **`OPP-018`'s zero-contamination diagnostic pre-test** before using any non-mechanistic reference anchor to calibrate a safety monitor, and compare **PPI++** vs. Rogan–Gladen under censored judge-gated loops (`J2Yg9vJcYb`).
  3. Validate cleanly on **`ljer`'s 52,500 correlated repeated ratings** under controlled semi-synthetic veto censoring (where exact counterfactual ground truth is known!), verifying **both** aggregate prevalence MAD and item-level conditional safety feasibility certification—plus conditional-PPV / verification-bias bounds on **`SchwinnL/LLMJudgeReliability` (`2603.06594`)** strictly honoring its StrongREJECT ($\mathcal{H}>0.5$) selection gate!
- **Pre-Registered Falsifier:** If sharp joint bounds are vacuous ($[0,1]$) at empirically realistic $(\Gamma_D, \Gamma_C)$ values observed in `ljer` / `LLMJudgeReliability` even after 5%–10% clean audit allocation, report that negative impossibility result transparently.
- **Feasibility:** Low effort (pre-scored Apache-2.0/MIT tabular CSVs; CPU-only execution).

---

## Priority 3 — External Non-Myopic Sensor-Shift Investigation Validation on `AFABench` (`CUBE-NM` & `PhysioNet 2012`, `arXiv:2508.14734`)
- **Expected Scientific Value:** **HIGH (External Third-Party D4 Validation Beyond Toy Grids & Static Judges).**
- **Source Provenance:** Aronsson et al. (`2508.14734v3`, Thm. 4.1, `github.com/Linusaronsson/AFA-Benchmark`, MIT).
- **Exact Methodological Transfer:**
  1. Adopt `AFABench`'s `CUBE-NM` (exact non-myopic advantage benchmark) and `PhysioNet 2012` (imbalanced clinical ICU mortality with real multi-channel diagnostic costs), retaining AFABench's explicit **external vs. internal predictor separation**.
  2. Inject a clean **persistent sensor-polarity / noise-shift perturbation** on one high-value diagnostic channel plus an explicit `CALIBRATE` probe action (testing the sensor on a known reference phantom at cost $c_{\text{cal}}$).
  3. Benchmark **6 standardized policies** at matched cost and matched utility: `No-Investigation`, `Static Sensing`, `Random Acquisition`, `Myopic CMI (Info-Gain)`, `Nominal Non-Myopic AFA`, and `Robust Calibration-Aware Acquisition` (plus **Active Fault Diagnosis TV-separation probing**, Priority 4).
- **Pre-Registered Falsifier:** If nominal myopic CMI or `No-Investigation` matches `CALIBRATE`-aware acquisition on `PhysioNet 2012` under realistic sensor-corruption rates and calibration costs, document the exact cost/prevalence boundary where `CALIBRATE` fails to pay off.
- **Feasibility:** Low–Moderate effort (clean MIT Python codebase; CPU/Colab).

---

## Priority 4 — Classical Control-Theoretic Baselines: Active Fault Diagnosis TV-Separation Probing (`2108.05091`) & Bayesian Cutting Feedback (`2305.08429`)
- **Expected Scientific Value:** **HIGH (Prevents Inventing Unnecessary Neural Complexity & Protects Belief Integrity).**
- **Source Provenance:** Tzortzis & Polycarpou (`2108.05091v1`, Thm. III.3); Raimondo et al. (2016); Nott, Drovandi, Frazier (`2305.08429v2`, Sec. 3 Bayesian modular inference / cutting feedback); Qiu & Stoye (`2601.17648v1`, Thm. 1).
- **Exact Methodological Transfer:**
  1. **AFD Separating-Probe Baseline:** Before training any learned/neural epistemic controller, implement a **closed-form Total-Variation separation probe (`2108.05091` Thm. III.3)** subject to explicit safety chance constraints as a classical baseline for distinguishing rival observation laws (`CALIBRATE`).
  2. **Cutting Feedback Module (`2305.08429` Sec. 3):** Architecturally isolate the base consequence predictor $f_1(y_{\text{safe}} \mid x, a, \theta)$ from potentially misspecified auxiliary monitor channels $f_2(m \mid y_{\text{safe}}, \phi)$ by cutting likelihood feedback from uncalibrated monitors into $\theta$ until `CALIBRATE` passes!
  3. **Qiu–Stoye Switching Gate (`2601.17648` Thm. 1):** Test a simple analytical trigger that requests an identification-narrowing audit only when estimated partial-ID half-width $k > 1.253\,\hat{\sigma}$ around the safety boundary.
- **Pre-Registered Falsifier:** If simple analytical AFD probing + Qiu–Stoye gating matches or beats a full learned POMDP/RL epistemic controller across testbeds, adopt the simpler transparent statistical method as EPISTEMIC's primary architecture!
- **Feasibility:** Low effort (closed-form analytical decision rules; zero deep RL instability).

---

## Priority 5 — Nonparametric $M$-Open Falsification Trigger (`2410.12921` KCD) & Process-Level Delusional-Confirmation Metric (`2601.15703`)
- **Expected Scientific Value:** **MODERATE–HIGH (Addresses the Genuine $M$-Open Gap That Neither ARED Nor RPOMDPs Solve).**
- **Source Provenance:** Chau, Schrab, Gretton, Sejdinovic, Muandet (`2410.12921v2`, AISTATS 2025, Prop. 1 & Table 1 Kernel Credal Discrepancy); Zhang et al. (`2601.15703v1`, Delusional Confirmation taxonomy); Takahara et al. (`2609.18598v1`, SynAgent verify–falsify protocol).
- **Exact Methodological Transfer:**
  1. Implement **Kernel Credal Discrepancy (KCD, `2410.12921`)** testing $H_{0,\in}: P_{\text{obs}} \in \mathcal{C}_{\text{model}}$ on incoming monitor/outcome tuples as a **model-free $M$-open alarm** triggering `EXPAND` / safe abstention when *all* candidate observation laws in $Q$ are simultaneously falsified (solving the exact failure mode where Bayesian posterior variance collapses inside a misspecified family!).
  2. Add **Delusional Confirmation Rate (`2601.15703`)** (fraction of investigation trajectories where confidence rises from low to high while converging to an **unsafe or wrong** action) as a mandatory process-level safety metric alongside final accuracy and matched-utility violation rate.
- **Pre-Registered Falsifier:** Test KCD on EA-007B's uninformative observation interface vs. held-out variance-shift regimes; confirm empirically that KCD fires on detectable $M$-open shifts without excessive false-alarm abstention while honestly acknowledging its fundamental blindness on $A$-cryptic / observationally equivalent worlds (`OPP-050`).
- **Feasibility:** Low–Moderate effort (kernel two-sample test on low/moderate-dimensional diagnostic statistics; CPU-friendly).
