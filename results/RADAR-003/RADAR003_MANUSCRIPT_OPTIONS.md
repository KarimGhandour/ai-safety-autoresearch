# RADAR-003 — Coherent 8-Page ICML 2027 Manuscript Options (Strictly $\le$ 3 Formulations)

**Campaign:** RADAR-003  
**Target:** ICML 2027 Main Track — **8 pages** (Abstract: **Jan 14, 2027 AoE**; Full Paper: **Jan 22, 2027 AoE**; ~34 days remaining for abstract, ~42 days for full paper as of Dec 11, 2026).  
**Rule Observed:** Strictly **3 mutually distinct, self-contained manuscript formulations**—no bloated "kitchen-sink" ontology papers, no assuming unproven EA-007D outcomes, and explicit accounting for the Dec 7, 2026 **ARED (`arXiv:2612.11038`)** novelty collision.

---

## Option 1 (RECOMMENDED FOR HIGHEST DEFENSIBLE NOVELTY): *When to Investigate, When to Calibrate, and When to Stop: Consequence-Invariant Predictive Oversight Under Uncertain Observation Laws*

1. **Core Thesis & Sharp 1-Sentence Claim:**  
   *Separating a consequence-invariant probabilistic predictor from an adaptive, safety-constrained investigation controller (`STOP` / `OBSERVE` / `CALIBRATE`) yields superior worst-case safety–utility reuse across unseen downstream decision specifications compared to both single-utility action-targeted design (ARED / Action-BED) and pure information-gain exploration—while explicitly delineating the regimes where doing nothing is optimal.*
2. **Exact Mathematical & Empirical Scope:**  
   - **Focus:** Layers 4–7 (Prediction $\to$ Decision $\to$ Investigation $\to$ Observation-Law Reliability), tightly scoped around **three concrete mechanisms**: (a) consequence-invariant prediction under unseen safety thresholds (EA-007A), (b) non-myopic vs. myopic sequential investigation with adaptive `STOP` against no-investigation baselines (EA-007C + `CUBE-NM`), and (c) calibration under persistent rival/inverted observation laws (Counterexamples 1–2 + controlled `CALIBRATE` tests).
   - **Explicitly excludes:** Full $M$-open hypothesis synthesis (`EXPAND`), RL motivated-reasoning proofs, and full selective-label tail-CVaR theory (keep selective-label partial ID concise or leave to Option 2).
3. **Primary Closest Prior Art & Exact Non-Overlapping Delta:**  
   - **Closest competitors:** ARED (`2612.11038`, Dec 2026), Action-BED (`2606.23662`), Bovy et al. RPOMDPs (`2405.04941`), Active Fault Diagnosis (`2108.05091`), LawZero Scientist AI (`2606.29657`, `2502.15657` Sec. 3.8.1).
   - **Exact Delta:** (i) **Utility-shift / consequence invariance** (ARED & Action-BED couple $(\pi_{\mathcal{X}}, \pi_{\mathcal{A}})$ to a single unconstrained loss and collapse on swapped thresholds); (ii) **adaptive cost-aware `STOP` vs. no-investigation** (ARED fixes horizon $T$); (iii) **formal separation of persistent vs. rectangular ambiguity (CE-1) and precommitment vs. conditional-safety dynamic consistency (CE-2)**; and (iv) **honest boundary characterization** of when investigation does *not* beat zero-investigation.
4. **Essential Theoretical Results Needed (Achievable in 8 Pages):**  
   - **Proposition 1 (CE-1 Formalized):** Under stagewise $(s,a)$-rectangular ambiguity, the optimal value of `CALIBRATE` collapses to $0$, whereas under persistent (full-sticky) observation ambiguity, `CALIBRATE -> OBSERVE` strictly beats both `OBSERVE`-only and `STOP` + `abstain`.
   - **Proposition 2 (CE-2 Formalized):** Under persistent non-rectangular observation ambiguity, ex-ante precommitment strictly outperforms dynamically consistent investigation on mean utility while violating per-context conditional safety—linking directly to ARED's ex-ante minimax vs. safety-constrained oversight.
   - **Proposition 3 (Le Cam $\mathcal{D}$-Restricted Sufficiency Link):** Connects representation/monitor deficiency $\delta_{\mathcal{D}}(M, E)$ to the exact decision-value of an investigation step across a *family* $\mathcal{D}$ of downstream safety thresholds (explicitly credited to Le Cam 1964 / Torgersen 1991).
5. **Essential Experimental Evidence & External Validation (No Assumed EA-007D Outcomes!):**  
   - Existing verified EPISTEMIC anchors: **EA-007A** (unseen utility specs `-0.00431` + honest world-shift null), **EA-007C** (exact recurrent vs. inverted-law collapse), **InstructionWorld** (15% vs. 100% query efficiency + honest matched-utility parity against no-investigation).
   - Required external validation (if commissioned independently): **TestBED (`2611.06633`)** head-to-head against **ARED** under unseen test-time threshold shifts + adaptive `STOP` cost curves, AND **AFABench `CUBE-NM` + `PhysioNet 2012` (`2508.14734`)** with controlled sensor-polarity reversal comparing No-Investigation, Static, Random, Pure EIG, Nominal AFA, and `CALIBRATE`-aware robust acquisition.
   - Any completed EA-007D results (D1/D3) slot in cleanly *only if* confirmed prospectively.
6. **Biggest Remaining Rejection Risk:**  
   - Reviewers still viewing the gap over ARED (`2612.11038`) as incremental unless the **unseen-utility-shift failure of ARED** and **adaptive `STOP` advantage** are demonstrated decisively on TestBED/AFABench (not only custom synthetic worlds).
7. **Realism Before Jan 14 / Jan 22, 2027 AoE:**  
   - **Moderate–High (Feasible if focused immediately).** Both TestBED (Apache-2.0) and AFABench (MIT) are lightweight Python/PyTorch suites runnable on CPU/Colab within days; Propositions 1–3 are already algebraically verified.
8. **Explicitly Deferred Post-ICML:**  
   - Full $M$-open credal falsification (`2410.12921`) & abductive hypothesis expansion (`EXPAND`); e-process generalization of `bengio25a` Lemma 4.1; menu-level rational inattention theory (Track B8).

---

## Option 2 (HIGHEST STATISTICAL RIGOR & EXTERNAL EMPIRICAL GROUNDING): *Auditing What You Cannot See: Joint Partial Identification and Active Verification Under Selective Labels and Imperfect Safety Monitors*

1. **Core Thesis & Sharp 1-Sentence Claim:**  
   *When safety guardrails simultaneously censor unexecuted actions and observe only correlated, imperfect monitor scores on executed actions, ordinary data scaling fails to shrink true decision ambiguity—requiring joint sharp partial-identification bounds coupled with contamination-tested active audit allocation (`CALIBRATE` / verification) to certify safety feasibility.*
2. **Exact Mathematical & Empirical Scope:**  
   - **Focus:** Layers 1–3 + 5–7 (Measurement $\to$ Identification $\to$ Decision Feasibility $\to$ Active Auditing). Unifies EA-007B's zero-support identification width (`~0.52` despite `96->3072` scaling) and monitor-blindness findings (`3.0% -> 59.2%`) with `uChoQnR1tj` (*The Evaluation Gap*), `OPP-022` (*Hidden Tails*), `OPP-018` (anchor contamination), `OPP-031` (`ljer` correlated judges), and `2603.06594` (*A Coin Flip for Safety*).
   - **Explicitly excludes:** General POMDP recurrent control, LawZero System-2 GFlowNets, and utility-shift DFL comparisons (EA-007A).
3. **Primary Closest Prior Art & Exact Non-Overlapping Delta:**  
   - **Closest competitors:** Richardson, Coston, Rambachan (`uChoQnR1tj`, TAE @ NeurIPS 2026), Ziegler (`2012.11215`), Hidden Tails (`OPP-022`), Sunkavalli (`OPP-018`), Zhang & Martinez (`OPP-031`), Qiu & Stoye (`2601.17648`).
   - **Exact Delta:** Moves from **static ex-post bounding** (`uChoQnR1tj`, `2012.11215`) to **sequential decision-relevant active audit allocation** targeting **safety feasibility certification** ($\overline{\text{CVaR}}_\alpha \le \tau$ or $\overline{P}(\text{harm}\mid x,a) \le \tau$), explicitly accounting for **Qiu–Stoye's variance-vs-identification threshold** ($k$ vs. $1.253\sigma$) and **contaminated calibration anchors (`OPP-018`)**!
4. **Essential Theoretical Results Needed:**  
   - **Proposition 1 (Audit vs. Ordinary Sampling Crossover):** Adapting Qiu–Stoye (`2601.17648` Thm. 1) & `uChoQnR1tj` Prop. 4, derives exact conditions under which one controlled audit narrowing partial-ID width $k$ strictly dominates $N \to \infty$ additional selectively censored noisy observations.
   - **Proposition 2 (Anchor-Contamination Breakdown of Active Auditing):** Incorporating `OPP-018` Cor. 1, proves that allocating audits using an ordinal anchor sharing common error factor $\sigma_c^2$ with the monitor fails to collapse identification bias regardless of panel size $K$, establishing a mandatory mechanistic-anchor / pre-test gate.
   - **Proposition 3 (Monitor-Blindness Stratification):** Uses restricted Le Cam deficiency to distinguish fixable representation garbling (EA-007B `3.0% -> 59.2%`) from fundamentally uninformative observation interfaces.
5. **Essential Experimental Evidence & External Validation:**  
   - Existing verified EPISTEMIC anchor: **EA-007B** (`96->3072` scaling vs. `~0.52` ID width; monitor-blindness `3.0%->59.2%` vs. uninformative interface).
   - **Exceptional Real-World External Data Fit:** (i) **`VerifyBench / ljer` (`2510.23874`, 52,500 correlated ratings, Apache-2.0)** with controlled veto censoring (known ground truth verifies exact sharp-bound coverage vs. naive `uChoQnR1tj` Lemma 1 failure!); (ii) **`LLMJudgeReliability` (`2603.06594`, MIT)** auditing StrongREJECT-gated PPV & `JudgeStressTest` correlated failure strata; and (iii) **`ControlArena` logged trajectories** (if available) or EA-007D D2/D4 once completed.
6. **Biggest Remaining Rejection Risk:**  
   - Overlapping too closely with `The Evaluation Gap` (`uChoQnR1tj`, TAE @ NeurIPS 2026) and `Hidden Tails` (`OPP-022`) if active audit allocation looks like a minor greedy heuristic layered atop their bounds, or losing the broader "Scientist AI / epistemic intelligence" narrative.
7. **Realism Before Jan 14 / Jan 22, 2027 AoE:**  
   - **HIGH (Fastest, Cleanest CPU Execution!).** All primary datasets (`ljer`, `LLMJudgeReliability`, `ChaosNLI`) are tabular/pre-scored CSVs requiring zero LLM training or GPU clusters; statistical guarantees are rock-solid and hard for ICML reviewers to dismiss!
8. **Explicitly Deferred Post-ICML:**  
   - Recurrent multi-step POMDP investigation (`EA-007C`), utility-shift DFL vs. consequence invariance (`EA-007A`), and $M$-open hypothesis discovery.

---

## Option 3 (HIGH-RISK / HIGH-IMPACT EMPIRICAL BENCHMARK & BOUNDARY PAPER): *When Does Investigation Pay? An Empirical and Decision-Theoretic Evaluation of Epistemic Oversight Against Strong Classical Baselines*

1. **Core Thesis & Sharp 1-Sentence Claim:**  
   *Contrary to the implicit assumption that richer epistemic controllers or pure information-gain agents universally improve AI safety, systematic matched-utility evaluation reveals sharp structural regimes where doing nothing or static sensing matches active investigation—and isolates the exact three conditions (non-myopic gating, persistent observation-law ambiguity, and zero-support selective censoring) under which selective investigation yields verified gains.*
2. **Exact Mathematical & Empirical Scope:**  
   - **Focus:** Unifies **EA-007A, EA-007B, EA-007C, and InstructionWorld** with **cross-domain external environments** (`AFABench CUBE-NM` + `PhysioNet`, `TestBED`, `VerifyBench/ljer`, `LLMJudgeReliability`) into a disciplined **negative + positive scientific boundary-mapping study** against strong classical baselines (`No-Investigation`, `Static Sensing`, `Random Acquisition`, `Pure Info-Gain`, `Active Fault Diagnosis TV-Probing`, `Action-BED / ARED`).
3. **Primary Closest Prior Art & Exact Non-Overlapping Delta:**  
   - **Closest competitors:** `AFABench` (`2508.14734`), `TestBED` (`2611.06633`), `Simple Features Beat Most AI Control Monitors` (`OPP-046`), `Below the Reliability Floor` (`J2Yg9vJcYb`).
   - **Exact Delta:** First unified cross-environment diagnostic study pitting **epistemic safety investigation** against **zero-investigation and strong classical baselines at matched utility**, exposing both *harmful over-investigation under inverted observation laws* and *delusional confirmation* (`2601.15703`).
4. **Essential Theoretical Results Needed:**  
   - Compact unifying **Decision-Value vs. Investigation-Cost Decomposition** combining ARED Thm. 3, Qiu–Stoye $1.253\sigma$ threshold, and CE-1 (rectangularity failure) as a predictive *diagnostic checklist* explaining why each empirical regime succeeds or fails!
5. **Essential Experimental Evidence & External Validation:**  
   - Requires a **complete, pre-registered cross-benchmark evaluation matrix** spanning at least 4 distinct regimes (synthetic exact, `AFABench`, `TestBED`, real judge data `ljer`/`LLMJudgeReliability`) with matched-utility Pareto curves and strict null/negative reporting.
6. **Biggest Remaining Rejection Risk:**  
   - ICML main-track reviewers sometimes penalize diagnostic/negative-result synthesis papers as *"lacking a single clean winning algorithm"* unless the diagnostic framework itself yields a sharp, actionable decision rule that wins reliably in the identified non-trivial regimes!
7. **Realism Before Jan 14 / Jan 22, 2027 AoE:**  
   - **Moderate** (higher experimental breadth than Option 1 or Option 2; requires clean, fast execution across 3–4 external suites without overfitting).
8. **Explicitly Deferred Post-ICML:**  
   - Full theoretical optimality proofs for general continuous non-rectangular POSGs and large-scale LLM agent training.

---

## Side-by-Side Decision Aid for PI & Scientific Director

| Criterion | Option 1 (Consequence-Invariant Investigation vs. ARED) | Option 2 (Joint Partial ID + Active Auditing) | Option 3 (Boundary Map: When Does Investigation Pay?) |
|---|---|---|---|
| **Core Audience** | BED, Scientist AI, Safe RL / POMDPs | Causal Inference, Statistical ML, Trustworthy Eval | AI Safety Evaluation, Active Learning, Benchmarking |
| **Main Novelty Threat** | ARED (`2612.11038`) — *must beat on utility shift & `STOP`* | `Evaluation Gap` (`uChoQnR1tj`) — *must win on active auditing & anchor checks* | Seen as "just a benchmark / negative paper" without crisp theory |
| **Strength of External Data Ready Today** | High (`TestBED` + `AFABench`) | **Highest** (`ljer` 52.5k + `LLMJudgeReliability` 6.6k + `ChaosNLI`) | High (requires breadth across 4 suites) |
| **Alignment with EA-007D (when finished)** | Directly absorbs D1 + D3 | Directly absorbs D2 + D4 | Absorbs D1–D4 if clean |
| **Jan 22, 2027 Feasibility** | **Moderate–High** | **High** | Moderate |

**Strategic Recommendation:** If Codex's parallel EA-007D yields strong positive separation on **D1/D3 (rival observation laws + operational utility)**, pursue **Option 1** supplemented with a concise `TestBED`/`AFABench` external test against ARED. If D1/D3 shows subtle or mixed operational margins while **D2/D4 (partial ID + external judge auditing)** shines cleanly, pivot immediately to **Option 2**—which has the cleanest statistical guarantees, fastest CPU validation on `ljer` + `LLMJudgeReliability`, and lowest collision risk with ARED!
