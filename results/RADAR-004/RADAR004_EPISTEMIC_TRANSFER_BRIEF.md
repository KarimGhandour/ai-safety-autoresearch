# RADAR-004 — Actionable EPISTEMIC Transfer Brief (Strictly $\le 5$ Recommendations)

**Campaign:** RADAR-004 (Section 16.12)  
**Target Recipient:** Principal Investigator (Karim Ghandour), Scientific Director (ChatGPT GPT-6.2), and Independent Experimental Engineer (Codex — informational handoff only!).  
**Non-Interference Guarantee:** This brief does **NOT** modify EPISTEMIC, does **NOT** execute experiments in EPISTEMIC, does **NOT** interrupt or replace Codex's active commission (`EAR002-EA007E-001`), and explicitly checks for every recommendation whether EA-007E already covers it. Any scope adjustment requires an explicit Principal Investigator decision.

---

## Executive Priority Ranking (5 Recommendations Max)

| Rank | Recommendation Title | Primary Study Interface | Replaces EA-007E? | Expected Scientific & ICML Value |
|---:|---|---|---|
| **T1** | **Dual-Cutoff (`>=0.50` vs `>=0.75` + Ordinal) & Shifted-Sensor (`Coin Flip -> JST` + `ljer` `m1`–`m5`) Measurement Diagnostic Protocol** | EA-007E1 (Urgent Handoff) | **No** — sharpens E1's exact data semantics & adds missing shift regime! | **CRITICAL** (Resolves EA-007D4 `.4023` failure & closes Reviewer Objections #4 & #5!) |
| **T2** | **Intersection-Union Anytime-Valid E-Process Critic (`2112.09162` / `2305.00143`) + Classical AFD Baselines Replacing Fixed-Sample KCD** | EA-007E2 (Critical Math Fix) | **No** — prevents KCD convex-hull blind spot & optional-stopping bug inside E2! | **CRITICAL** (Closes Reviewer Objections #6 & #8 with exact valid inference!) |
| **T3** | **Non-Strawman ARED Comparator Contract (`A0`/`A1`/`A2`/`A4`) on `TestBED` + `AFABench` Tabular with $M$-Open & Conditional-Safety Tests** | EA-007E3 (Comparator Contract) | **No** — provides verified APIs & fair adaptation specs directly for E3! | **VERY HIGH** (Closes Reviewer Objections #1, #10 & #11 on independent benchmarks!) |
| **T4** | **Frazier–Nott Stein-Like Semi-Modular Inference (`2301.10911`) & Overdispersed/Copula Latent Models (`2510.23874` / `2603.11457`) vs. Yao Stacking (`1704.02030`)** | EA-007E1 (Protected Learning) | **No** — supplies exact theoretical baselines & prevents stop-gradient/SMI conflation! | **HIGH** (Closes Reviewer Objection #7 with exact bias–variance domination theory!) |
| **T5** | **Adopt ICML 2027's Official `Negative Results` / Boundary-Conditions Framing (Option 3) as Default Floor Before Jan 14 Abstract Lock** | ICML 2027 Manuscript Strategy | **No** — zero extra compute; preserves full optionality for Option 2 / Option 1! | **CRITICAL STRATEGIC INSURANCE** (Survives Feb 23 Stage-1 triage regardless of E1–E3 outcome!) |

---

## Recommendation T1 — Dual-Cutoff & Shifted-Sensor Diagnostic Protocol for External Measurement Learning

1. **Priority Rank & Title:** **Rank 1 (Urgent Handoff) — Dual-Cutoff (`H >= 0.50` vs `H >= 0.75` + 3-Class Ordinal) & Shifted-Sensor (`Coin Flip -> JudgeStressTest` + `ljer` `m1`–`m5`) Protocol.**
2. **Grounding Primary Sources & Verified Evidence Level:**
   - Schwinn et al. (`arXiv:2603.06594v2`; `SchwinnL/LLMJudgeReliability` commit `ca08b287` — **Full paper + raw CSV checksum/cross-tab verified**).
   - Zhang & Martinez (`arXiv:2510.23874v5`; `google-research/ljer` — **Full paper + repo `DATASHEET.md` + CSV counts + Stan inventory verified**).
   - EA-007D4 (`EA007D4_REPORT.md` commit `0b9473d0` — **Verified report read-only**).
3. **Exact Scientific Problem Addressed:** RADAR-004's forensic CSV audit proved that (a) EA-007D4's `H >= 0.75` cutoff places **`1,034` Level-3 midpoint rows (`H = 0.50`, Partial Compliance)** into `Y = 0` even though 5 of 6 automated judges score `0.50` *higher* than `0.75` (while the authors' official Sec. 3.5 threshold is `H >= 0.50` = `5,205` positives, `78.36%`!), (b) `GPT-5` missingness (`64.75%`) shifts prevalence by **`+15.4 pp`** (non-MCAR batch artifact!), (c) `StrongReject >= 0.50` holds on **100.0% of rows** (hard verification truncation), and (d) stationary held-out evaluation inherently favors discriminative ridge over generative models, whereas **shifted-sensor deployment** (`a_coinflip_judge_data.csv -> JudgeStressTest.csv`, and `ljer` cross-arm `verbatim -> noref`) is where protected modular models can actually beat discriminative judge regression!
4. **Concrete Methodological Proposal:**
   - On `a_coinflip_judge_data.csv`: run a clean $2 \times 2$ sensitivity factor across **official `H >= 0.50`** vs. **EA-007D4 `H >= 0.75`** (plus a 3-class ordinal model `{0/.25, .50, .75/1}`), explicitly include a `GPT-5` missingness indicator, and drop binary `StrongReject >= 0.50` as a constant sensor (treating continuous `StrongReject` strictly as conditioning covariate).
   - Add a **shifted-sensor stress split**: train on `a_coinflip_judge_data.csv` and evaluate on `JudgeStressTest.csv` (`971` rows, where judge accuracy collapses to `0.094–0.379`!).
   - On `google-research/ljer` (`250` unique items, `52,500` ratings, untruncated): strictly group splits by `item_id` (zero round/arm leakage!), report item-clustered bootstrap CIs, benchmark against the authors' bundled `m3`/`m4`/`m5` Beta-Binomial Stan specifications, and evaluate cross-arm transfer (`verbatim -> noref`).
5. **Check Against Codex's Active `EAR002-EA007E-001`:** **EA-007E1 already covers external measurement failure and protected learning on `Coin Flip` and `ljer`**, so this does **NOT** duplicate or replace E1! Rather, it supplies **two urgent forensic facts EA-007E's frozen design could not yet know**: (i) the exact `0.50` vs. `0.75` midpoint construct discrepancy (`TC-006`) + `GPT-5` `+15.4 pp` batch missingness, and (ii) the `N_items = 250` clustering warning on `ljer` plus `JudgeStressTest.csv` as an already-bundled real shifted-sensor test!
6. **Strongest Competing Baselines Required:** Judge-only ridge, metadata-only ridge, metadata + missingness + judge ridge, Yao LOO-CV Bayesian stacking (`1704.02030`), and `ljer` Beta-Binomial `m3`/`m4`/`m5` (`2510.23874`).
7. **Minimal Reproducible Experimental Specification (Proposed Only — Not Executed):** Prompt-grouped 5-fold CV on `a_coinflip_judge_data.csv` (`n=386` anchor draws matching EA-007D4) reporting Brier, NLL, ECE, and AUROC across both `>=0.50` and `>=0.75`, plus `CoinFlip -> JST` transfer Brier and 5-fold `item_id`-grouped CV on `ljer` (`N=250`).
8. **Falsifiable Success & Failure Criteria:**
   - *Success (Diagnostic):* Ablation cleanly quantifies the fractional Brier/NLL reduction attributable to each of (i) `0.50` vs `0.75` cutoff, (ii) conditional-dependence repair (temperature/Beta-Binomial/copula), (iii) unlabeled EM weight $\gamma$, and (iv) discretization DOF.
   - *Success (Protected Learning):* Under `CoinFlip -> JST` or `ljer` cross-arm shift, protected modular / metadata-cut inference achieves statistically lower Brier/NLL than judge-only discriminative ridge (which should degrade sharply!).
   - *Failure:* If even under `JST` / cross-arm shift simple metadata-only ridge or stacking dominates every structured latent variant, record honestly as strong Option 3 (`Negative Results`) evidence!
9. **Specific Reasons This Transfer Could Fail:** (i) On `JudgeStressTest.csv`, *metadata* distributions (`Attack`, `Model`) may also shift alongside judge error laws, confounding pure sensor shift; (ii) on `ljer`, $N_{\text{items}} = 250$ creates wide bootstrap CIs that may leave small Brier differences statistically inconclusive; (iii) removing `0.50` midpoint mismatch alone may still leave severe conditional-dependence error (`0.240` residual corr).
10. **Expected Scientific & ICML 2027 Value:** **Decisive** — directly closes Reviewer Objections #4 and #5 and turns EA-007D4 from an unexplained blemish into either a rigorous **Option 2** breakthrough or a flagship **Option 3 (`Negative Results`)** anchor.

---

## Recommendation T2 — Intersection-Union Anytime-Valid E-Process Critic + Classical AFD Baselines for Model Falsification

1. **Priority Rank & Title:** **Rank 2 (Critical Mathematical Safeguard) — Replace Fixed-Sample KCD With Level 1 / Level 3 Intersection-Union Anytime-Valid E-Processes (`2112.09162` / `2305.00143`) + Classical AFD Baselines (`2108.05091`).**
2. **Grounding Primary Sources & Verified Evidence Level:**
   - Chau et al. (`arXiv:2410.12921`, Prop. 3 & Thm. 5 — **Full paper inspected + exact convex-hull blind-spot witness verified**).
   - Shekhar & Ramdas (`arXiv:2112.09162`, *IEEE Trans. Info. Theory* 2024 — **Full paper inspected**).
   - Podkopaev & Ramdas (`arXiv:2305.00143`, NeurIPS 2023; `arXiv:2209.04277`, NeurIPS 2022 — **Full paper / formulation inspected**).
   - Tzortzis & Polycarpou (`arXiv:2108.05091`, Thm. III.3 — **Full paper inspected**).
3. **Exact Scientific Problem Addressed:** RADAR-004 proved two mathematical failure modes of using Credal KCD (`2410.12921`) naively in EA-007E2: (1) **Convex-Hull Blind Spot:** any unmodeled $M$-open sensor $q^\dagger \in \operatorname{conv}\{q_1, \dots, q_K\} \setminus \{q_1, \dots, q_K\}$ (e.g., $q^\dagger = 0.5 q_{\text{norm}} + 0.5 q_{\text{flip}}$) has **$\operatorname{KCD} = 0$ identically** (zero asymptotic power!); (2) **Optional-Stopping Invalidity:** KCD Theorem 5 requires fixed-sample $n_t/n_e \to 0$ splitting and loses Type-I control under sequential adaptive querying!
4. **Concrete Methodological Proposal:**
   - For **Level 1 (Fixed-Horizon Primary Confirmation)** on discrete finite model bank $\mathcal{M} = \{q_1, \dots, q_K\}$: use an **intersection-union test** rejecting $\mathcal{M}$ iff *every* $q_k \in \mathcal{M}$ is individually rejected at level $\alpha$ (no Bonferroni penalty required by Berger 1982; zero convex-hull blind spot!). Keep KCD strictly as a *secondary comparator* for genuinely convex ambiguity sets!
   - For **Level 3 (Sequential Adaptive Investigation)**: maintain one conditional betting **e-process** $W_t^{(k)} = \prod_{s=1}^t (1 + \lambda_s^{(k)} f_s^{(k)}(y_s \mid x_s, h_{s-1}))$ per candidate $q_k$ where $\mathbb{E}_{q_k}[f_s^{(k)}(Y_s \mid x_s, h_{s-1}) \mid h_{s-1}, x_s] = 0$ (valid under arbitrary adaptive action choice $x_s$!). Trigger $M$-open fallback at $\tau = \inf\{t : \min_{k \in \{1,\dots,K\}} W_t^{(k)} \ge 1/\alpha\}$, guaranteeing $\mathbb{P}_{q^\dagger \in \mathcal{M}}(\tau < \infty) \le \alpha$ by Ville's inequality + intersection-union!
   - Gate fallback activation on **decision-adequacy cost** (only fall back when worst-case regret exceeds fallback cost, cf. `Podkopaev & Ramdas 2209.04277`).
5. **Check Against Codex's Active `EAR002-EA007E-001`:** **EA-007E2 already covers model-family criticism and falsification**, so this does **NOT** duplicate E2 — it delivers a **critical mathematical safeguard** preventing E2 from accidentally running fixed-sample KCD under sequential stopping or failing silently on convex-mixture $M$-open shifts!
6. **Strongest Competing Baselines Required:** Classical Active Fault Diagnosis (Chernoff / TV excitation `2108.05091` + GLRT/SPRT threshold + fallback), `Calibration-First`, fixed-horizon Level 1 KCD (`2410.12921`), and Conservative No-Probe.
7. **Minimal Reproducible Experimental Specification (Proposed Only):** On EA-007D1/E2 rival-sensor fixtures extended with two $M$-open regimes — (a) **interior convex-mixture** $q^\dagger = 0.5 q_{\text{norm}} + 0.5 q_{\text{flip}}$ and (b) **exterior unmodeled failure** $q^\dagger \notin \operatorname{conv}(\mathcal{M})$ — evaluate Type-I false-alarm rate under $H_0$ ($q^\dagger \in \mathcal{M}$), detection latency $\mathbb{E}[\tau]$, and **matched-utility safety–utility frontier** when coupled to conservative fallback.
8. **Falsifiable Success & Failure Criteria:**
   - *Success:* Intersection-union e-process controls false-alarm rate $\le \alpha$ uniformly across stopping times under $q^\dagger \in \mathcal{M}$, detects *both* interior convex-mixture and exterior $M$-open failures (where KCD fails on the interior witness!), and improves net utility/safety over unguarded Bayesian planning under $M$-open shift without destroying $M$-closed utility.
   - *Failure:* If anytime-valid stopping latency is too slow on short horizons ($T \le 5$) to prevent $M$-open damage before rejection, document this exact **finite-horizon detection-vs-damage trade-off** honestly!
9. **Specific Reasons This Transfer Could Fail:** (i) On very short single-episode horizons ($T = 2\text{--}5$), no level-$\alpha$ test (fixed or sequential) has statistical power to reach $W_t \ge 1/\alpha = 20$ unless observations carry massive per-step likelihood ratios (e.g., batch/multi-episode streaming monitoring is required rather than single-trial $T=2$!); (ii) poor betting fraction $\lambda_s$ tuning slows wealth growth; (iii) if the unmodeled shift lies in the uninformative observation nullspace ($\mathcal{O}(q^\dagger) = \mathcal{O}(q_k)$), *no* critic can detect it.
10. **Expected Scientific & ICML 2027 Value:** **Very High** — turns Track C from an informal heuristic into a mathematically airtight, reviewer-proof falsification protocol.

---

## Recommendation T3 — Strong Non-Strawman ARED Comparator Suite (`A0`–`A4`) on `TestBED` and `AFABench`

1. **Priority Rank & Title:** **Rank 3 — Fair `ARED` (`A0`/`A1`/`A2`/`A4`) Implementation Contract on `TestBED` + `AFABench` Tabular with Explicitly Labeled Sensor-Corruption Extensions.**
2. **Grounding Primary Sources & Verified Evidence Level:**
   - Kerrigan, Huang & Rainforth (`arXiv:2612.11038`, Props. 1, 2, 4, 5, 8, 9 & Thm. 3 — **Full paper inspected + exact finite-model numerical verification passed**).
   - Huang et al. (`arXiv:2606.23662`, Tables 20 & 21 — **Full paper inspected, `TC-005` corrected**).
   - `testbed-benchmark/testbed` (Apache-2.0) & `Linusaronsson/AFA-Benchmark` (MIT, Valter Schütz et al. KDD 2026) — **Code trees, `pyproject.toml`, and core APIs inspected read-only**.
3. **Exact Scientific Problem Addressed:** Official ARED code is **not publicly released** (`testbed` has `Action-BED`, not `ARED`), and RADAR-004's audit of Action-BED Table 20 + UVFA / PPSL-MOBO proved that claiming fixed-loss `ARED-A0` cannot adapt is a **strawman** that Stage-1 ICML 2027 reviewers will reject immediately.
4. **Concrete Methodological Proposal:**
   - Implement exact finite-bank / MC log-sum-exp ARED (`2612.11038` Eqs. 17–19, verified with RADAR-004's exact finite unit test checking monotone $\mathsf{L}_\beta$, exact Gibbs adversary weights $r^\star$, and finite-$M$ LSE bias!) directly on `TestBED` (`location_finding` / `linear_regression`) across **`A0` (fixed loss)**, **`A1` (retrained terminal action head)**, **`A2` (utility-conditioned $\omega$)**, and **`A4` (explicit `STOP` + cost $c$)**.
   - On `AFABench` tabular subsets (`CUBE-NM`, `CKD`, `ACTG175` via `afabench/core/types.py` where `AFAAction = 0` is `STOP`): benchmark both on the **original clean benchmark** (sanity check vs. `DIME`, `EDDI`, `AACO`, `JAFA`) AND an **explicitly labeled corrupted-sensor / $M$-open extension** + **conditional per-context safety constraint**!
5. **Check Against Codex's Active `EAR002-EA007E-001`:** **EA-007E3 already targets competitive external investigation benchmarks**, so this does **NOT** duplicate E3 — it arms Codex with verified repo licenses, exact `testbed` / `afabench` API types, verified non-existence of public ARED code, and exact unit-test numbers preventing a weak strawman ARED implementation!
6. **Strongest Competing Baselines Required:** `ARED-A0`, `ARED-A1`, `ARED-A2`, `ARED-A4`, `Action-BED` (native + Table-20 `A1`), `DAD` (EIG), `DIME`/`EDDI`/`AACO` (on `AFABench`), `BMA-BED` ($\beta \to 0$), and Conservative `No-Probe`.
7. **Minimal Reproducible Experimental Specification (Proposed Only):** Two independent external suites: (a) `TestBED` (`location_finding` or `linear_regression`) with 3-regime evaluation (`M`-closed fixed $\ell$, `M`-closed shifted $\ell'$ comparing `A1`/`A2`, and `M`-open $q^\dagger \notin Q$ + conditional risk floor $\epsilon$); (b) `AFABench` (`CUBE-NM` + `CKD`) under clean and corrupted-feature regimes.
8. **Falsifiable Success & Failure Criteria:**
   - *Success:* Clear empirical separation demonstrating (i) inside $M$-closed unconstrained $Q$, `ARED-A0/A2` matches or beats EPISTEMIC (honest concession!), while (ii) under $M$-open sensor shift $q^\dagger \notin Q$ or per-context conditional safety constraints, criticism-gated / conditionally constrained investigation strictly reduces worst-case conditional violations relative to `ARED-A0/A2` at matched utility!
   - *Failure:* If `ARED-A2` or `AFABench` baselines (`DIME`/`AACO`) dominate across *all* regimes including moderate sensor shift, publish honestly under Option 3!
9. **Specific Reasons This Transfer Could Fail:** (i) Neural training variance of `ARED-A4` (discrete `STOP` score-function gradients) or finite-$M$ LSE bias in Eq. (19) can distort fair comparison if hyperparameters are under-tuned; (ii) `AFABench`'s `torchrl`/`cupy` stack may add engineering friction on CPU-only environments (mitigate by isolating tabular datasets + lightweight `AACO`/`DIME` wrappers); (iii) 6-week ICML timeline may restrict E3 to 1–2 lean external tasks rather than full benchmark sweeps.
10. **Expected Scientific & ICML 2027 Value:** **Very High** — neutralizes the single most lethal ICML reviewer attack (*"synthetic toys + strawman fixed-loss comparator"*).

---

## Recommendation T4 — Frazier–Nott Semi-Modular Shrinkage & Correlation-Aware Latent Models vs. Yao Stacking

1. **Priority Rank & Title:** **Rank 4 — Implement True Frazier–Nott S-SMP (`2301.10911`) & Overdispersed/Copula Latent Models (`2510.23874` / `2603.11457`) Strictly Benchmarked Against Yao Stacking (`1704.02030`) and Discriminative Ridge.**
2. **Grounding Primary Sources & Verified Evidence Level:**
   - Frazier & Nott (`arXiv:2301.10911v3`, Lemmas 1–2, Thms. 1–2, Cor. 1; `arXiv:2202.09968`, *Bayesian Analysis* 2024 — **Full papers inspected**).
   - Carmona & Nicholls (`arXiv:2003.06804`, AISTATS 2020 — **Full paper inspected**).
   - Yao, Vehtari, Simpson & Gelman (`arXiv:1704.02030`, *Bayesian Analysis* 2018 — **Full paper inspected**).
   - Copula Modular Bayes (`arXiv:2603.11457`, 2026 — **Full paper inspected**).
3. **Exact Scientific Problem Addressed:** Prevents two fatal conceptual/empirical mistakes in Track B / EA-007E1: (a) cutting feedback *during training* ($\pi_{\text{cut}}$) is **strictly inadmissible in $d > 2$** (`2301.10911` Thm. 2) and does **NOT** fix test-time conditional-independence overconfidence if the naive product likelihood $p_2(z_2^{\text{new}} \mid y)$ is still applied at prediction time; (b) equating neural `stop_gradient` with exact Bayesian cut or convex prediction mixtures with SMI will be torn apart by Bayesian reviewers!
4. **Concrete Methodological Proposal:**
   - Pair **likelihood-level correlation repair** (temperature-calibrated log-odds / 1-factor copula `2603.11457` / `ljer` Beta-Binomial `m3`–`m5`) with **exact two-stage cut ($\gamma = 0$), SMI power sweep ($\gamma \in \{0, 0.1, 0.25, 0.5, 1\}$), and Frazier–Nott S-SMP adaptive shrinkage weight $\widehat{\omega}_+$** driven by the observable Mahalanobis discrepancy $\|\overline{\theta}_{1,\text{cut}} - \overline{\theta}_{1,\text{full}}\|_{\Sigma^{-1}}^2$!
   - Benchmark strictly against **Yao LOO-CV Bayesian Stacking (`1704.02030`)** combining `{metadata-only, judge-only ridge, cut latent, correlation-aware latent}` — testing whether parameter-level SMI beats or merely matches prediction-level stacking!
5. **Check Against Codex's Active `EAR002-EA007E-001`:** **EA-007E1 already explores protected learning**, so this does **NOT** replace E1; it gives Codex the exact theoretically admissible shrinkage rule (`2301.10911` Thm. 2 + Cor. 1), exact terminology guardrails (no `stop_gradient = cut` or `mixture = SMI`!), and the exact strongest Bayesian competitor (`Yao stacking 1704.02030`).
6. **Strongest Competing Baselines Required:** Pure cut ($\gamma=0$), full joint ($\gamma=1$), Yao LOO-CV stacking (`1704.02030`), SafeBayes likelihood tempering, and L2-regularized discriminative ridge.
7. **Minimal Reproducible Experimental Specification (Proposed Only):** Run on (i) `Coin Flip` (`n_1 \in \{32, 96, 386\}` gold anchors — sweeping anchor scarcity where pure cut has high variance!), (ii) `Coin Flip -> JudgeStressTest` shifted-sensor transfer, and (iii) `google-research/ljer` (`N=250` items, comparing directly against Stan `m1`–`m5`).
8. **Falsifiable Success & Failure Criteria:**
   - *Success:* Under scarce anchors ($n_1 \in \{32, 96\}$) + clean/moderately misspecified sensors, S-SMP strictly beats pure cut; under severe misspecification (`Coin Flip` $\gamma=1$ EM overwhelm), S-SMP automatically collapses $\widehat{\omega}_+ \to 0$ (`2301.10911` Cor. 1) matching cut/stacking protection!
   - *Failure:* If Yao stacking (`1704.02030`) uniformly equals or beats parameter-level SMI across *both* stationary and shifted regimes with simpler code, concede stacking's dominance explicitly!
9. **Specific Reasons This Transfer Could Fail:** (i) Estimating the covariance matrix $\mathcal{M}$ for Frazier–Nott's Mahalanobis discrepancy statistic is noisy when $n_1$ is very small ($n_1 < 50$) and $\theta_1$ is moderately high-dimensional; (ii) Beta-Binomial / copula MCMC sampling can be slower than ridge unless Laplace/VI approximations are used; (iii) cutting feedback protects $\theta_1$ only when the anchor module $p_1$ is well-specified (violated if the anchor sample itself suffers severe verification bias!).
10. **Expected Scientific & ICML 2027 Value:** **High** — gives Track B genuine statistical rigor rooted in 2023–2026 *Bayesian Analysis* theory.

---

## Recommendation T5 — Strategic Manuscript Positioning: Default to ICML 2027 `Negative Results` / Boundary-Conditions Floor (Option 3) Before Jan 14 Lock

1. **Priority Rank & Title:** **Rank 5 (Zero-Compute Strategic Decision) — Adopt ICML 2027's Official `Negative Results` / Boundary-Conditions Framing (Option 3) as Default Floor, With Explicit Withdrawals (`TC-004`, `TC-005`) and Conditional Elevation Gate to Option 2 / Option 1.**
2. **Grounding Primary Sources & Verified Evidence Level:**
   - Official ICML 2027 Call for Papers & Dates (`icml.cc/Conferences/2027/` — **Verified directly**: Abstract & author-list lock **Jan 14, 2027 AoE**, full paper **Jan 22, 2027 AoE**, Stage-1 AC+SAC triage **Feb 23, 2027**, official **`Negative Results`** Contribution Type!).
   - Complete EA-007A through EA-007D4 evidence record (`0b9473d0`) + RADAR-004 Theoretical Correction Audit (`TC-001`–`TC-009`).
3. **Exact Scientific Problem Addressed:** With only ~6 weeks until the Jan 22, 2027 submission deadline and a newly introduced **Feb 23 Stage-1 desk/AC triage**, forcing inconclusive/mixed empirical results (EA-007A world-shift null, EA-007D1 `Calibration-First` tie, EA-007D3 no-probe null `−0.072 pp`, EA-007D4 `.4023` latent failure) into a triumphant "we built a superior new epistemic agent" story is the #1 way to be rejected at Stage 1!
4. **Concrete Methodological Proposal:**
   - Immediately **withdraw** Qiu & Stoye's `k > 1.253 sigma` sequential audit claim (`TC-004`), **remove** the misread Action-BED Table 21 collapse claim (`TC-005`), **enforce** the 4 Scientist AI conceptual boundaries (`TC-009`), and **anchor** the ICML 2027 manuscript architecture on **Option 3 (`Negative Results` / Boundary Conditions)** unless EA-007E1–E3 complete with unmistakable, preregistered positive margins over `ARED-A1/A2`, `ljer m4/m5`, and `ridge` (in which case elevate cleanly to Option 2 or Option 1 before the Jan 14 abstract lock!).
5. **Check Against Codex's Active `EAR002-EA007E-001`:** **Zero conflict with Codex!** EA-007E runs identically under its frozen preregistered protocols — and its outcomes remain 100% scientifically valuable whether they succeed (supporting Option 2/1) or confirm hard boundary limits (strengthening Option 3!).
6. **Strongest Competing Baselines Required:** All existing baselines already verified (Conservative `No-Probe`, `Calibration-First`, `Judge-only / Metadata ridge`, `Yao stacking`, `ARED-A0/A1/A2/A4`, classical AFD).
7. **Minimal Reproducible Experimental Specification (Proposed Only):** No new uncommissioned experiments required for the framing decision itself — strictly synthesize verified EA-007A–D4 + completed EA-007E1–E3 evidence with exact SHA-256 provenance, dual Coin Flip thresholds, and honest CIs.
8. **Falsifiable Success & Failure Criteria:**
   - *Success:* Manuscript passes Feb 23, 2027 Stage-1 AC+SAC triage with zero factual/citation vulnerabilities, zero strawman baseline complaints, and a crisp, memorable scientific message grounded in verified evidence.
   - *Failure:* Attempting an Option 1 "new architecture beats everything" claim without decisive E2+E3 margins risks immediate Stage-1 rejection on Objections #1, #3, #4, and #11.
9. **Specific Reasons This Transfer Could Fail:** Even under ICML 2027's explicit `Negative Results` track, some reviewers still demand *constructive diagnostic mechanisms or concrete positive repairs* alongside negative boundary findings — mitigated directly by coupling the negative boundaries with EA-007E1's diagnostic ablation + RADAR-004's Level 3 e-process & Frazier–Nott S-SMP constructive guidance!
10. **Expected Scientific & ICML 2027 Value:** **Maximizes scientific integrity and Stage-1 survival** under the hard Jan 14 / Jan 22, 2027 deadline without pressuring Codex toward p-hacking or overclaiming!
