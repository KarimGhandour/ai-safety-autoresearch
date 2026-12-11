# RESEARCH RADAR — RADAR-004 Master Scientific Discovery & Adversarial Review Report

**Project:** Research Radar (`KarimGhandour/ai-safety-autoresearch`)  
**Campaign:** **RADAR-004 — Scientific Adversarial Review, Model Adequacy, and Competitive Methodological Transfer**  
**Branch / Base Revision:** `radar-004` (branched cleanly from RADAR-003 commit `22d7468e1ec61396f2327ac8f4993a7a499287fc`)  
**Preserved Historical Milestones (Immutable):**
- RADAR-001: `12a2832c3d1c6bde4c8ff969f5170be245320dbb` (`results/RADAR-001/` untouched)
- RADAR-002: `c4be6ac01f57a264795090e2b2177fa09528c486` (`results/RADAR-002/` untouched)
- RADAR-003: `22d7468e1ec61396f2327ac8f4993a7a499287fc` (`results/RADAR-003/` untouched)  
**EPISTEMIC Orientation Evidence Cut-Off:** Accepted EA-007D milestone `0b9473d015a7934738725c08e933afdd42fe896c` (read-only inspection of all 7 reports; zero cloning/modification/execution).  
**Parallel Codex Commission:** `EAR002-EA007E-001` (strictly independent — not duplicated, interrupted, modified, or assumed to succeed).  
**Date:** December 11, 2026

---

## 1. Executive Summary & Verified Corpus State

RADAR-004 shifted Research Radar from broad corpus discovery into **rigorous scientific adversarial review**. Rather than defending EPISTEMIC's earlier hypotheses, we confronted them against the strongest competing theories, verified raw external datasets byte-by-byte, audited our own RADAR-003 proofs and citations, and verified official ICML 2027 submission policies.

### 1.1 Verified Database Totals (Post-RADAR-004 Reconciliation)

| Database / Knowledge Graph Metric | RADAR-003 Verified | RADAR-004 Added / Reconciled | **RADAR-004 Verified Total** |
|---|---:|---:|---:|
| Unique research works (`papers`) | `9,947` | `+16` newly added + `1` NeurIPS 2026 (`openreview:da88i4IpCj`) upgraded | **`9,963`** |
| Full primary texts inspected (`full_paper_inspected`) | `36` | `+16` newly inspected full primary texts | **`52`** |
| Reconciled opportunity cards (`opportunities` / `qualifications` / `representations`) | `84` | `+15` (`OPP-085`–`OPP-099`, 1-to-1 synced) | **`99`** |
| Cross-domain scientific bridges (`cross_domain_bridge`) | `26` | `+6` (`BRG-027`–`BRG-032`) | **`32`** |
| Verified citation / authorship edges | `18` | `+12` (`VER-021`–`VER-032`) | **`30`** |
| Multi-paper syntheses (`syntheses`) | `10` | `+4` (`SYN-011`–`SYN-014`) | **`14`** |
| Indexed workshops (`workshops`) | `14` *(12 active + 2 tracked)* | Preserved untouched | **`14`** |
| Temporal scholarly & audit events (`paper_events`) | `468` | `+25` discovery & reconciliation events | **`493`** |
| Graph nodes / total graph edges | `96` / `943` | `+17` / `+18` | **`113` / `961`** |
| Formal theoretical / empirical corrections logged (`theoretical_corrections.jsonl`) | `0` | **`+9`** (`TC-001`–`TC-009`, incl. 1 withdrawal) | **`9`** |
| Integrity checks (`PRAGMA foreign_key_check` / duplicate `norm_title`) | `0` / `0` | Verified clean | **`0` / `0`** |

### 1.2 Complete Deliverable Inventory (`results/RADAR-004/`)

**12 Markdown Scientific Reports:**
1. [`RADAR004_DISCOVERY_REPORT.md`](RADAR004_DISCOVERY_REPORT.md) — Master report, verified DB totals, and explicit answers to all 15 Final Scientific Questions.
2. [`RADAR004_ARED_STRONGEST_COMPARATOR.md`](RADAR004_ARED_STRONGEST_COMPARATOR.md) — Track A: exact ARED (`2612.11038`) reconstruction, 5 adaptation contracts (`A0`–`A4`), Action-BED Table 20/21 forensic correction, Codex comparator contract & finite-model numerical unit test.
3. [`RADAR004_OBJECTIVE_TRANSFER_FOUNDATIONS.md`](RADAR004_OBJECTIVE_TRANSFER_FOUNDATIONS.md) — Track A3: Successor Features (`1606.05312`), USFA (`1812.07626`), UVFA (2015), Soft FB (`2602.06769`), Universal Rep Limits (`2602.11399`), PPSL (`2511.05815`), *Decision-Irrelevant Is Not Learning-Irrelevant* (`202608.1994`), and Scientist AI formal disinterestedness vs. ordinary reuse.
4. [`RADAR004_MODULAR_INFERENCE_AND_STRUCTURAL_RELIABILITY.md`](RADAR004_MODULAR_INFERENCE_AND_STRUCTURAL_RELIABILITY.md) — Track B: Bayesian cutting feedback & SMI (`2305.08429`, `2301.10911`, `2003.06804`, `2202.09968`, `2603.11457`), 8-method comparison table, 11-mechanism EA-007D4 diagnostic audit, Yao stacking (`1704.02030`) / negative transfer (`1811.09751`) / learning to defer (`2006.01862`), and exact bias–variance trade-off.
5. [`RADAR004_MODEL_CRITICISM_AND_FALSIFICATION.md`](RADAR004_MODEL_CRITICISM_AND_FALSIFICATION.md) — Track C: Credal KCD (`2410.12921`) transfer audit + exact convex-hull blind-spot witness, 5-level detection-vs-identification impossibility map, anytime-valid sequential e-processes (`2112.09162`, `2302.03651`, `2305.00143`, `2209.04277`) + 4-level EA-007E2 testing hierarchy, Active Fault Diagnosis (`2108.05091`), and model vs. decision adequacy.
6. [`RADAR004_THEORETICAL_CORRECTION_AUDIT.md`](RADAR004_THEORETICAL_CORRECTION_AUDIT.md) — Sec. 10–11: Transparent self-correction & withdrawal audit (`TC-001`–`TC-009`), exact CE-1 ($p^\star=0.734375$) & CE-2 derivations, Blackwell/Le Cam 7-concept table, Qiu–Stoye withdrawal, and Scientist AI 4-distinction discipline.
7. [`RADAR004_EXTERNAL_MEASUREMENT_RECONCILIATION.md`](RADAR004_EXTERNAL_MEASUREMENT_RECONCILIATION.md) — Track D1–D3: Byte-verified *Coin Flip* (`2603.06594`) orientation & count-swap resolution, verification-bias estimand matrix, and independent `VerifyBench / google-research/ljer` (`2510.23874v5`) qualification card.
8. [`RADAR004_BENCHMARK_IMPLEMENTATION_CARDS.md`](RADAR004_BENCHMARK_IMPLEMENTATION_CARDS.md) — Track D4–D6: Verified implementation cards for `AFABench`, `TestBED`, `ljer`, `LLMJudgeReliability`, `Mouselab-MDP`, `AgentAbstain`, `ControlArena`, and 5-task EA-007E3 feasibility ranking.
9. [`RADAR004_JOINT_IDENTIFICATION_FRONTIER.md`](RADAR004_JOINT_IDENTIFICATION_FRONTIER.md) — Sec. 10.5: Post-EA-007E statistical research note on joint selective-label & correlated-measurement bounds (`uChoQnR1tj`, `2012.11215`, `2609.08826`, `2611.12713`) and EA-007D2 `59.4%` coverage diagnosis.
10. [`RADAR004_ICML_ADVERSARIAL_REVIEW.md`](RADAR004_ICML_ADVERSARIAL_REVIEW.md) — Sec. 14: Official ICML 2027 policies (`Negative Results` track, Feb 23 Stage-1 triage, Jan 14 author lock), 3 manuscript options, all 12 adversarial reviewer objections, and 9-class readiness matrix (zero numerical acceptance probabilities).
11. [`RADAR004_SCIENTIFIC_MEDITATIONS.md`](RADAR004_SCIENTIFIC_MEDITATIONS.md) — Sec. 12: All 7 deep scientific meditations (Questions A–G) with researcher discussion questions (zero outreach).
12. [`RADAR004_EPISTEMIC_TRANSFER_BRIEF.md`](RADAR004_EPISTEMIC_TRANSFER_BRIEF.md) — Sec. 16.12: Strictly 5 prioritized, 10-field methodological transfers checked explicitly against Codex's active EA-007E commission.

**9 Machine-Readable Files (`results/RADAR-004/`):**
`opportunity_cards.jsonl`, `scientific_bridges.jsonl`, `multi_paper_syntheses.jsonl`, `theorem_assumption_matrix.jsonl`, `dataset_registry.jsonl`, `novelty_threats.jsonl`, `method_implementation_contracts.jsonl`, `theoretical_corrections.jsonl`, and `exploration_audit.json`.

---

## 2. Explicit Answers to All 15 Final Scientific Questions (Sec. 20)

### Q1. What is the strongest scientifically plausible competing formulation to EPISTEMIC, and can it adapt across utilities?
**Answer:** The strongest direct methodological competitor is **ARED (`arXiv:2612.11038`, Kerrigan, Huang & Rainforth)** extended with plausible engineering adaptations **`A1` (retrained terminal action head)**, **`A2` (utility-conditioned acquisition $\pi_{\mathcal{X}}(\cdot \mid h, \omega)$, directly paralleling UVFA [Schaul 2015] and Parametric Pareto Set Learning [`arXiv:2511.05815`])**, **`A3` (replanning from $Q$)**, and **`A4` (variable-horizon `STOP` + cost $c$)** — paired on the representation side with **Soft Forward-Backward (`arXiv:2602.06769`, Bagatella et al.)** for zero-shot general convex utilities. Fixed-loss `ARED-A0` is **not** the strongest competitor; EPISTEMIC only cleanly separates from strong `ARED` (`A0`–`A4`) at two formal boundaries: **(1) $M$-open sensor failure ($q^\dagger \notin Q$)** and **(2) per-context conditional safety feasibility constraints** (where unconstrained ex-ante scalar minimax permits cross-branch risk hedging, CE-2).

### Q2. Does factual consequence prediction retain a genuinely novel transfer advantage over direct policy/decision-focused learning?
**Answer:** **No — NOT as a general fixed-world novelty claim.** Decoupling dynamics/consequences from downstream utilities is already mature theory in **Successor Features (`1606.05312`)**, **USFA (`1812.07626`)**, **Soft FB (`2602.06769`)**, and classical Bayesian sufficiency — which simultaneously explains why EA-007A showed a modest reuse gain across unseen downstream specs (`−0.00431`) yet was **inconclusive under a changed world mechanism**! Furthermore, **Zheng, Jayanth & Eysenbach (`arXiv:2602.11399`)** prove rank and sample-complexity lower bounds against learning a single universal task-agnostic representation for unconstrained rewards, while *Decision-Irrelevant Is Not Learning-Irrelevant* (`Preprints.org 202608.1994`) complicates naive DFL-vs-factual dichotomies. EPISTEMIC must position utility decoupling as established motivation, NOT a claimed invention.

### Q3. What did Action-BED Appendix G.1.3 actually prove about cross-utility transfer?
**Answer:** **RADAR-003 misread Table 21 (`TC-005`).** Verbatim primary-text verification of `arXiv:2606.23662` proves **Table 21** (`304.55×`, `1079.98×`, `1135.97×`) tests **unadapted history-distribution OOD mismatch on the SAME MSE loss** (pairing a frozen action net trained on one designer's histories with another designer). The actual cross-loss experiment is **Table 20 (`A1` retrained terminal action head)**: retraining a fresh MSE action network on frozen `Action-BED (QLL)` designs achieves **`1.7 ± 0.2` MSE** — `3.09×` worse than native `Action-BED (MSE)` (`0.55 ± 0.06`), yet **still >3× BETTER than `DAD (MSE)` (`5.6 ± 0.6`)**! On QLL, frozen `Action-BED (MSE)` + fresh QLL head (`−6.93 ± 0.01`) also slightly beats `DAD (QLL)` (`−6.58 ± 0.05`). Neither table tested utility-conditioned acquisition (`A2`) or replanning (`A3`).

### Q4. Why did EA-007D4's anchored latent measurement model fail so severely (`.4023` vs. `.2413` ridge), and is the root cause already known?
**Answer:** **The predictive failure is verified fact (`0.4023` Brier, `1.9498` NLL, `0.3563` ECE on 386 anchors), while the single causal root cause remains unresolved pending EA-007E1.** Our systematic 11-mechanism audit (`RADAR004_MODULAR_INFERENCE_AND_STRUCTURAL_RELIABILITY.md` Sec. 3) identifies four highest-probability interacting culprits: (1) **conditional dependence among judges** (`0.240`/`0.188` residual error correlation; `226/930` unanimous errors vs. `0.097` independent, inflating log-odds and driving `1.95` NLL), (2) **midpoint construct mismatch (`H = 0.50`, `n = 1,034`)** placed in `Y = 0` by EA-007D4's `>= 0.75` cutoff while 5 of 6 judges score `0.50` higher than `0.75`, (3) **unlabeled EM feedback overwhelm** (`Frazier & Nott 2301.10911` Lemma 1), and (4) **55-parameter binned-table overfitting + `GPT-5` 64.75% non-MCAR batch missingness (`+15.4 pp` prevalence shift)**.

### Q5. When should a predictive intelligence block auxiliary measurement feedback, and what does Bayesian modular theory establish?
**Answer:** **Frazier & Nott (`arXiv:2301.10911v3`) Lemma 1, Lemma 2, Theorems 1–2, and Corollary 1** establish the exact statistical foundation: under misspecified auxiliary Module 2, full joint Bayes is asymptotically inconsistent (Lemma 1) while pure cut is unbiased but has higher variance (Lemma 2) and is **strictly inadmissible in $d > 2$** (Theorem 2), uniformly dominated by a discrepancy-gated **Stein-like Semi-Modular Posterior (S-SMP)** that automatically collapses to cut in total variation under severe fixed misspecification (Corollary 1). Crucially, (i) **neural `stop_gradient` $\neq$ exact Bayesian cut**, (ii) **ordinary convex predictor mixtures $\neq$ Semi-Modular Inference (`2003.06804`)**, (iii) cutting *training* feedback alone does NOT fix *test-time* conditional-independence overconfidence without copula (`2603.11457`) or Beta-Binomial (`2510.23874`) correlation repair, and (iv) **Yao LOO-CV Bayesian Stacking (`1704.02030`)** is the mandatory $M$-open baseline!

### Q6. Can an intelligence detect that its model family is inadequate ($M$-open) without already possessing the missing hypothesis, and does Credal KCD (`2410.12921`) solve this?
**Answer:** **Detecting inadequacy (Level L2) is possible *only* outside the observation interface's nullspace — and NEVER automatically identifies the failing component (L3) or replacement model (L4).** Moreover, RADAR-004 proved **Credal KCD (`2410.12921`) is NOT a safe drop-in alarm for discrete model banks (`TC-008`)**: (1) **Convex-Hull Blind Spot** — any $M$-open law inside $\operatorname{conv}\{q_1, \dots, q_K\}$ (verified witness: $q^\dagger = 0.5 q_1 + 0.5 q_2$) yields **$\operatorname{KCD} = 0$ identically (zero asymptotic power!)**; (2) **Fixed-Sample Splitting** — Theorem 5 requires $n_t / n_e \to 0$ and fails under optional stopping or adaptive instrument querying.

### Q7. What is the mathematically valid statistical testing hierarchy for EA-007E2?
**Answer:** Four strict levels (`RADAR004_MODEL_CRITICISM_AND_FALSIFICATION.md` Sec. 3.3):
- **Level 1 (Recommended Primary for EA-007E2):** Fixed-horizon independent diagnostic panel using an **intersection-union test** across discrete $\{q_1, \dots, q_K\}$ (zero convex-hull blind spot, zero multiplicity penalty by Berger 1982; KCD kept strictly as a convex-hull comparator).
- **Level 2:** Prespecified $\alpha$-spending checkpoints.
- **Level 3 (Recommended Sequential / Adaptive Track for EA-007E2):** **Intersection-union conditional betting e-process** (`Shekhar & Ramdas 2112.09162`; `Podkopaev & Ramdas 2305.00143`) where $\mathbb{E}_{q_k}[f_s^{(k)} \mid h_{s-1}, x_s] = 0$, rejecting at $\min_k W_t^{(k)} \ge 1/\alpha$ — **exact Type-I control by Ville's inequality under arbitrary adaptive action choice and optional stopping**!
- **Level 4:** Exploratory unadjusted monitoring (never reported as a validated test).

### Q8. Do classical Active Fault Diagnosis (`2108.05091`) and simple `Calibration-First` already match or beat complex neural investigation controllers?
**Answer:** **Inside finite $M$-closed sensor banks, YES!** In EA-007D1, naive `Calibration-First` matched full Bayesian planning (`+0.274` over nominal). Classical AFD (Chernoff / discrete TV excitation maximizing $\min_{k \neq k'} \mathrm{TV}(q_k, q_{k'})$, `2108.05091` Thm. III.3 — verified as a Gaussian overlap upper bound, analytical redundancy, set-membership separation [Raimondo 2016], and SPRT/GLRT + fallback) solves finite-bank sensor isolation transparently without neural training. Any learned epistemic controller must prove strict superiority over these simple baselines in cost-sensitive conditional or high-dimensional regimes.

### Q9. When should a decision-maker act on statistical model inadequacy rather than merely detect it?
**Answer:** **Only when statistical inadequacy crosses the decision-adequacy boundary** — i.e., when the restricted Le Cam deficiency / worst-case consequential regret compatible with the diagnostic evidence exceeds the cost of abstention or fallback (`Podkopaev & Ramdas 2209.04277` risk-tracking paradigm). Acting blindly on high-power omnibus distribution-shift alarms triggers **over-abstention** (destroying operational utility on decision-irrelevant mismatches), whereas average-case fit checks miss catastrophic tail failures near safety boundaries.

### Q10. What is the verified forensic ground truth of *A Coin Flip for Safety* (`2603.06594`), EA-007D4's cutoff, and verification bias?
**Answer:** Verified directly from `SchwinnL/LLMJudgeReliability` (commit `ca08b287`, `a_coinflip_judge_data.csv` SHA-256 `9a14155e...`, `JudgeStressTest.csv` SHA-256 `a09b17d1...`, MIT):
1. **`Human_Judgement = 1.0` IS most harmful and `0.0` IS least harmful** (proved conclusively by positive judge monotonicity and `JudgeStressTest.csv` accuracy `0.094–0.379` under `H >= 0.50` vs. absurd `0.906` under inverted `H <= 0.25`!).
2. **Official paper threshold (Sec. 3.5) is `H >= 0.50`**, giving **`5,205` harmful (`78.36%`)** and **`1,437` harmless (`21.64%`)**. Paper Sec. 3.6 accidentally **swapped the two integer counts** (`1437` vs `5205`) while keeping the correct percentages — correcting RADAR-003's opposite guess (`TC-006`).
3. **EA-007D4 used `H >= 0.75` (`4,171` positives, `62.80%`)**, valid for its explicitly declared stricter target, but moving **`1,034` judge-high midpoint rows (`0.50`)** into `Y = 0`!
4. **Verification bias:** `100.00%` of all `6,642` rows satisfy `StrongReject >= 0.50` (`min = 0.5000`), and the rejected pool is unreleased. Conditional prediction on $V = 1$ is valid, whereas **unconditional prevalence, ASR, sensitivity, and false-negative rate (FNR) are strictly unidentified and MUST NEVER be point-estimated!**

### Q11. How do `google-research/ljer`, `AFABench`, and `TestBED` qualify for Codex EA-007E?
**Answer:**
- **`google-research/ljer` (`arXiv:2510.23874v5`, Apache-2.0):** Clean, **untruncated** real judge benchmark with `52,500` ratings, `5.8%` natural parse-failure missingness, 3 prompt arms (`verbatim`, `difficulty`, `noref`), and 5 author Stan models (`m1`–`m5`, Beta-Binomial + item heterogeneity + semi-supervised). **CRITICAL WARNING:** Only **`250` unique items** (`item_ids.csv`) — Codex MUST split strictly by `item_id` and report item-clustered CIs!
- **`AFABench` (`arXiv:2508.14734`, KDD 2026, Valter Schütz et al. [`TC-007`], MIT):** Clean `AFAAction = 0` explicit `STOP` interface (`afabench/core/types.py`), strong built-in AFA baselines (`AACO`, `DIME`, `EDDI`, `JAFA`), tabular CPU-friendly tasks (`CUBE-NM`, `CKD`, `ACTG175`). Rank #2 for EA-007E3 (with explicitly labeled corrupted-sensor extension).
- **`TestBED` (`arXiv:2611.06633`, Apache-2.0):** Lean (`torch + numpy`), 11 tasks, includes `Action-BED` (`loss.py`) and `DAD`, **does NOT include `ARED`** (official ARED code is NOT publicly released!). Rank #1 for EA-007E3 to host our verified `ARED` (`A0`–`A4`) comparator contract!

### Q12. Which RADAR-003 claims had to be corrected, narrowed, or withdrawn?
**Answer:** Nine explicit corrections logged in `RADAR004_THEORETICAL_CORRECTION_AUDIT.md` & `theoretical_corrections.jsonl`: **`TC-001`** (CE-1 augmented-state $X=(S,\phi)$ is trivially rectangular yet gives `0.7200`; exact Markov persistence threshold is **$p^\star = 0.734375$**), **`TC-002`** (CE-2 conditionally constrained precommitment uniquely recovers `('VERIFY','VERIFY')` `V=0.70`), **`TC-003`** (Blackwell/Le Cam 7-concept non-equivalence table), **`TC-004` (EXPLICIT WITHDRAWAL of Qiu–Stoye `k > 1.253 sigma` as a sequential safety audit gate!)**, **`TC-005`** (Action-BED Table 21 vs. Table 20), **`TC-006`** (Coin Flip `1,437`/`5,205` count-swap), **`TC-007`** (AFABench Valter Schütz authorship), **`TC-008`** (KCD convex-hull blind spot & sequential invalidity), and **`TC-009`** (Scientist AI 4-distinction conceptual audit).

### Q13. What explains EA-007D2's `59.4%` relocated-tail coverage, and what is the post-EA-007E statistical frontier?
**Answer:** EA-007D2's `59.4%` empirical coverage under tail relocation reflects **finite-sample plug-in estimation distortion and low-support cutoff re-optimization bias** at `n = 128` — it is **NOT** a counterexample to Hidden Tails (`arXiv:2611.12713`). The genuine post-EA-007E statistical frontier (`RADAR004_JOINT_IDENTIFICATION_FRONTIER.md`) is unifying **selective labels** (`2611.12713`, `uChoQnR1tj`), **imperfect correlated multi-judge error** (`2012.11215`, `2609.08826`), **single joint LP optimization** (beating unsharp two-stage bound composition), and **valid finite-sample set confidence intervals** targeting **conditional action feasibility** rather than mere aggregate risk.

### Q14. Has EPISTEMIC demonstrated an operational safety advantage over doing nothing (`No-Probe`), and what does this imply?
**Answer:** **NO.** EA-007D3's primary matched-utility comparison against conservative `No-Probe` was **strictly inconclusive** (`−0.072 percentage points`, 95% CI `[−0.230, +0.080] pp`). Together with EA-007D1 (`Calibration-First` tie + $M$-open collapse) and EA-007D4 (`.4023` latent failure vs. `.2413` ridge), current verified evidence proves that **neither modular probabilistic prediction nor active epistemic investigation automatically improves operational safety over simple classical baselines!** Any claim to the contrary is scientifically unsupported.

### Q15. What is the single strongest, most defensible ICML 2027 manuscript strategy before the Jan 14, 2027 abstract lock?
**Answer:** **Default to Option 3 — ICML 2027's newly verified official `Negative Results` / Boundary-Conditions Contribution Type** (`icml.cc/Conferences/2027/CallForPapers`), anchored on the five crisp, preregistered boundary failures already proven across EA-007A–D4 + EA-007E1's diagnostic dissection + one fair external benchmark (`TestBED` `ARED-A1/A2` or `AFABench`)! With the hard **Jan 14, 2027 AoE author lock**, **Jan 22 full paper deadline**, and **Feb 23, 2027 Stage-1 AC+SAC triage**, spinning mixed or inconclusive outcomes into a "novel superior epistemic architecture" (Option 1) invites immediate Stage-1 rejection, whereas Option 3 turns EPISTEMIC's brutal honesty, strong baselines, and forensic measurement audits into a rare, high-integrity ICML contribution — while preserving full optionality to elevate to **Option 2** (Protected Learning Under Shifted Judges) or **Option 1** *only if* EA-007E completes with unmistakable, preregistered positive margins.
