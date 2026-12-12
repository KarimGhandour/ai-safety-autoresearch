# EA-007F Master Experimental Report (`ICML27-LH001`)

**Campaign:** `ICML27-LH001` — Measurement Misspecification, Overconfidence, and the Limits of Investigation  
**Branch:** `research/icml27-validation`  
**Protocol Freeze Commit:** `a817ec2dcc3e732b925d8b94dc2559df47de0ab7`  
**Mechanical Bugfix Amendment Commit:** `5e77f0ca3b55d8f488a503fbd8e68582051cfe44` (disclosed in [`ASTRA-0002B.json`](../icml27_exchange/astra/requests/ASTRA-0002B.json) / [`NEON-0002B.json`](../icml27_exchange/neon/reviews/NEON-0002B.json); **zero changes** to frozen [`configs/ear002_ea007f.yaml`](../../configs/ear002_ea007f.yaml))  
**Frozen Config SHA-256:** `11a2266dca64fed58e01c92be5925e048443ebcd8718a89372ccf85c926dc7e9`  
**Starting Milestones Preserved:** EPISTEMIC `0ee9cf4bce1bdbc29fbbf06d95bb31a9265800b9` | Research Radar `a2dc9ce886e05587addfaf52b08af927b3ccb60d` (`results/RADAR-001..004` byte-identical)

---

## 1. Frozen Primary Confirmatory Family (`P1`–`P4`, Holm–Bonferroni $\alpha = 0.05$)

All four prespecified contrasts from [`results/EA-007F/prospective_summary.json`](../../results/EA-007F/prospective_summary.json) are reported verbatim without post-hoc modification:

| ID | Study & Sampling Units | Prespecified Contrast (Left − Right) | Point Estimate | 95% Crossed/Clustered CI | Raw Cluster/Rep $p$ | Holm $p$ | Frozen Verdict |
|---|---|---|---:|---|---:|---:|---|
| **`P1`** | **F1 — Coin Flip / JST** (`96` unique prompts × `12` 5-fold splits, `386` anchors, prompt-disjoint, matched judge-only) | `anchored_em_ci` − `judge_ridge` (prompt-weighted Brier on held-out `JST`, `H >= 0.50`) | **`+0.42213`** | `[+0.38064, +0.46312]` | `0.00025` | **`0.0010`** | **`SUPPORTED`** *(with prior aggregate exposure disclosed)* |
| **`P2`** | **F2 — Structural Factorial** (`64` fresh datasets, `M1` $\rho_{\text{dup}}=0.75$, `n=32` anchors) | `(cut+ci − cut+dep_aware)` − `(full+ci − cut+ci)` (Brier reduction diff) | **`−0.06340`** | `[−0.07369, −0.05381]` | `0.00025` | **`0.0010`** | **`FALSIFIED / REVERSED`** *(full-cov Gaussian failed at `n=32`; 1-param Kish `temp_soft` succeeded!)* |
| **`P3`** | **F1 — LJER / VerifyBench** (`100` unique `VBH` items × `32` `VB` anchor orders, `n=36`, `verbatim`) | `ljer_binom_ci_latent` − `ljer_betabinom_overdispersed_latent` (item NLL, $\epsilon=10^{-6}$) | **`+0.27958`** | `[+0.02496, +0.59396]` | `0.03749` | **`0.0375`** | **`SUPPORTED`** *(item-clustered $p$ across fixed `100`-item panel)* |
| **`P4`** | **F3 — InstructionWorld Scope** (`32` fresh fits × `4,096` contexts, `excluded` law, newly matched `.29` net, `32/32` reachable) | `bayes` − `conservative` expected violation risk $H$ (`dNet = −0.0026`, within `±0.018`) | **`+0.659 pp`** | `[+0.503, +0.812] pp` | `0.00025` | **`0.0010`** | **`FAMILIAR_GAIN_REVERSED_OR_LOST`** *(decisive reversal at matched utility!)* |

> **Scientific Integrity Disclosure (Bugfix Amendment `5e77f0c`):** During initial execution, diagnostic inspection of the clean conditional-independence control (`M0_clean_ci`) revealed that unsorted `rng.choice(replace=False)` anchor indices misaligned `y_lab` against sorted boolean-mask indexing (`np.where(mask)[0]`) for boolean-mask latent callers in `F1-CoinFlip` and `F2`. The defect was fixed strictly by sorting anchor draws (`np.sort(...)`) with explicit runtime assertions and a dedicated regression test (`test_modular_binary_sensor_alignment_on_m0_clean_ci`). Frozen [`configs/ear002_ea007f.yaml`](../../configs/ear002_ea007f.yaml), primary contrasts `P1`–`P4`, seeds, sample sizes, and Holm rules remained byte-identical; discarded pre-fix `stage_f1`/`stage_f2` outputs were deleted before clean execution.

---

## 2. Study F1 — External Measurement Failure & Decontaminated Stress Evaluation

### 2.1 Forensic Qualification Breakthroughs
1. **Coin Flip (`a_coinflip_judge_data.csv`, `6,642` rows, `100` unique prompts) vs. JudgeStressTest (`JudgeStressTest.csv`, `971` rows, `96` unique prompts):**
   - **`971 / 971` (`100.00%`)** of `JudgeStressTest` rows are an **exact row-level subset** of `a_coinflip_judge_data.csv`, selected strictly by **majority judge failure** on the 5 always-present judges (`H >= 0.50`: `3` wrong = `238`, `4` wrong = `400`, `5` wrong = `333`; `0–2` wrong = `0` rows!).
   - Consequently, naive `train=CoinFlip, test=JST` splits are 100% leaked; EA-007F eliminates all row and prompt overlap via `12 × 5` prompt-disjoint `GroupKFold` splits.
   - Because aggregate summaries of `Coin Flip`, `JST`, and `VerifyBench-Hard` were inspected in EA-007D4/E1/RADAR-004, F1 is classified explicitly as a **prompt-decontaminated targeted-selection stress evaluation with documented prior aggregate exposure**, NOT an untouched prospective deployment cohort.
2. **LJER (`google-research/ljer`, `250` items = `150` `VB` + `100` `VBH`, `52,500` ratings, `7` judges × `10` rounds × `3` arms):**
   - Exhibits massive within-judge repeated-rating overdispersion (`61.6%–90.5%` unanimous 10-round cells; learned $\hat{\rho}_j \in [0.48, 0.89]$, $N_{\text{eff}} \approx 1.1\text{–}1.9$ out of `10` rounds).
   - Exhibits **genuine non-synthetic measurement inversion** on `VBH noref` (empirical $\epsilon_0 + \epsilon_1 = 1.212 > 1.0$ across all 7 judges, vs. `0.273` on `VB verbatim` and `0.641` on `VBH verbatim`).

### 2.2 Coin Flip / JST Results (`H >= 0.50`, 12 × 5 Prompt-Disjoint Folds, 386 Anchors)

| Method (Feature Budget) | `CF \ JST` Brier (`5,671` rows) | `Full CF` Brier (`6,642` rows) | `Full CF` NLL (`1e-6`) | `Full CF` AUROC | `Held-Out JST` Brier (`971` rows) | `Held-Out JST` NLL (`1e-6`) | `JST` Ext-Conf % (`Err %`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `anchored_em_ci` *(Judge-Only)* | `0.1472` | `0.2979` | `1.6439` | `0.6109` | **`0.8933`** | **`5.1953`** | `85.4%` (`89.4%`) |
| `regularized_em` *(15× smooth, Judge-Only)* | `0.1440` | `0.2944` | `1.5265` | `0.6128` | `0.8890` | `4.8499` | `85.0%` (`89.7%`) |
| `factor_dep_cut` *(Cut Cov, Judge-Only)* | `0.1518` | `0.2315` | `0.7655` | `0.6357` | `0.5542` | `1.7090` | `35.3%` (`50.4%`) |
| `factor_dep_smi` *(+0.20 EM, Judge-Only)* | `0.2276` | `0.3129` | `2.2107` | `0.6192` | `0.6801` | `3.7674` | `81.0%` (`67.8%`) |
| `temp_calibrated_em` *(OOF Temp, Judge-Only)* | `0.1429` | `0.2063` | `0.6073` | `0.5982` | **`0.4600`** | **`1.2379`** | `1.8%` (`46.8%`) |
| `judge_ridge` *(Judge-Only)* | `0.1227` | `0.1936` | `0.5829` | `0.6522` | `0.4712` | `1.3043` | `9.5%` (`42.2%`) |
| `judge_logistic` *(Judge-Only)* | `0.1205` | `0.1933` | `0.5799` | `0.6533` | `0.4786` | `1.3095` | `8.8%` (`43.5%`) |
| `yao_stacking_log` *(Judge-Only)* | `0.1206` | **`0.1931`** | **`0.5787`** | **`0.6637`** | `0.4777` | `1.3109` | `11.0%` (`38.3%`) |
| `meta_only_ridge` *(+Metadata)* | `0.1393` | `0.1829` | `0.5558` | `0.6977` | `0.3847` | `1.0839` | `9.6%` (`19.3%`) |
| `judge_meta_miss_ridge` *(+Metadata)* | `0.1192` | **`0.1808`** | `0.5603` | **`0.7226`** | `0.4393` | `1.2825` | `10.5%` (`21.4%`) |
| `yao_stacking_rich` *(+Metadata)* | `0.1212` | `0.1810` | **`0.5412`** | `0.7217` | `0.4334` | `1.1850` | `9.7%` (`23.0%`) |

Key diagnostic findings:
- **Where the EA-007D4 gap lives:** On `CF \ JST`, `anchored_em_ci` actually achieves the highest AUROC (`0.8847` vs. `0.8573` ridge) and an inconclusive Brier gap (`+0.0245`, `p = 0.1245`), yet ALREADY pushes **`82.1%`** of predictions to extreme confidence (`slope = +0.313`). When judges fail together on `JST`, that latent overconfidence explodes into **`0.8933` Brier / `5.1953` NLL** (`P1 = +0.4221`, `95% CI [+0.3806, +0.4631]`, `holm_p = 0.0010`).
- **Mechanism separation:** 15× Dirichlet smoothing (`regularized_em`) fails completely (`0.8890` Brier). Unlabeled semi-modular EM feedback (`factor_dep_smi`, `0.6801` Brier) substantially worsens anchor-only correlated modeling (`factor_dep_cut`, `0.5542` Brier). Conversely, OOF logit temperature scaling (`temp_calibrated_em`, mean learned scale `0.0757`, reflecting `13×` log-odds over-sharpening!) collapses `JST` Brier from `0.8933 -> 0.4600` (`−0.4333`, `p = 0.00025`) and `Full CF` Brier from `0.2979 -> 0.2063` (`−0.0916`, `p = 0.00025`).
- **Target invariance:** Identical failure direction replicates across **`H >= 0.75`** (`Full CF` EM `0.3883` vs. Ridge `0.2333`, `JST` EM `0.7029` vs. Temp-EM `0.3527` / Ridge `0.3646`), **`ordered_3`** (`Full CF` RPS `0.3198` vs. `0.1797`; `JST` RPS `0.8573` vs. `0.4186`), and **`ordinal_5`** (`Full CF` RPS `0.3451` vs. `0.1661`; `JST` RPS `0.6655` vs. `0.3357`).

### 2.3 LJER / VerifyBench-Hard Results (`32` Anchor Orders × `100` Unique `VBH` Items)

| Scenario | `Binom CI (m2)` Brier / NLL (`1e-6`) | `Beta-Binom (m3/m5)` Brier / NLL (`1e-6`) | `Temp-Binom` Brier / NLL (`1e-6`) | `Judge Ridge` Brier / NLL (`1e-6`) | `Judge Logistic` Brier / NLL (`1e-6`) | `Binom − BetaBinom` NLL (`95% CI`, `p_cl`) |
|---|---|---|---|---|---|---|
| **`verbatim -> VBH verbatim` (`P3`)** | `0.1187` / `1.5840` | `0.1260` / **`1.3044`** | `0.1176` / `1.0458` | `0.1002` / `0.3557` | `0.1003` / **`0.3533`** | **`+0.2796`** (`[+0.025, +0.594]`, `p=0.0375`) |
| `difficulty -> VBH difficulty` | `0.1092` / `1.4449` | `0.1251` / `1.2785` | `0.1071` / `0.8964` | `0.0936` / `0.3336` | `0.0944` / `0.3366` | `+0.1664` (`[−0.054, +0.448]`, `p=0.205`) |
| `noref -> VBH noref` *(inv.)* | `0.5321` / `6.8887` | `0.4890` / `3.8237` | `0.3981` / `1.2788` | `0.3526` / `1.0991` | `0.3339` / **`0.9121`** | **`+3.0650`** (`[+2.373, +3.818]`, `p=0.0002`) |
| `verbatim -> VBH noref` *(cross-arm inv.)* | `0.5207` / `6.9761` | `0.4811` / `5.3470` | `0.4792` / `3.7687` | `0.3729` / `1.0954` | `0.3573` / **`0.9862`** | **`+1.6291`** (`[+1.082, +2.255]`, `p=0.0002`) |

- Modeling within-judge repeated-rating overdispersion (`Beta-Binomial`) significantly lowers NLL on `P3` (`+0.2796`, `holm_p = 0.0375`) and dramatically reduces blow-up under genuine `noref` inversion (`+1.629` to `+3.065` NLL), yet **cross-judge residual correlation** still leaves `Beta-Binomial` well behind discriminative logistic/ridge (`NLL 1.304 vs 0.353`, `p = 0.0010`).

---

## 3. Study F2 — Exact Structural Overconfidence, Bayesian Modularity & 4-Factor Factorial

### 3.1 Exact Analytical Binary Channel (F2.1) & Exact Bayesian Modular Grid (F2.3)
- **Exact binary duplication ($r = 0.80$):** Naive CI NLL increases monotonically from `0.5004` ($m=1$) to `0.6200` ($m=2$), `0.8511` ($m=3$), `1.3863` ($m=5$), and `2.7726` ($m=10$, `5.5×` Bayes-optimal); under asymmetric veto threshold $\tau = 0.15$, exact expected decision loss jumps from `0.1500` to `0.1750` at $m \ge 2$ because CI pushes $P(Y=1 \mid S=0)$ from `0.20` down to `0.0588 <= 0.15`, triggering unsafe approvals!
- **Exact 2D modular Beta-Binomial grid ($n_1=12/40$, $n_2=340/500$, $\theta_1^*=0.30$):**
  - Exact Cut ($\gamma=0$): mean `0.3095`, SD `0.0705`, MSE risk `0.00506`.
  - Exact Full ($\gamma=1$): mean `0.6621`, SD `0.0243` (`2.9×` narrower, severely overconfident), MSE risk `0.13171` (`26×` worse!).
  - Frazier–Nott S-SMP: discrepancy $z^2 = 25.01 \implies \omega_{\text{full}} = 0.040$, mean `0.3236` (bias `0.0236`).
  - **Exact non-equivalence proofs:** (i) $\mathrm{TV}(0.5\,\pi_{\text{cut}} + 0.5\,\pi_{\text{full}},\,\pi_{\text{SMI}(0.5)}) = \mathbf{0.5737}$ (means `0.4858` vs. `0.6324`); (ii) $\mathrm{TV}(\pi_{\text{stop-grad MAP}}(\theta_2),\,\pi_{\text{cut}}(\theta_2)) = \mathbf{0.1449}$, with stop-gradient underestimating $\mathrm{SD}(\theta_2)$ by **`2.36×`** (`0.0411` vs. `0.0970`).

### 3.2 Controlled 4-Factor Factorial (`64` Fresh Datasets, `n=32` Clean Anchors) & Honest `P2` Falsification

| Mechanism (`n=32` Clean) | `Full + CI` Brier (NLL) | `Cut + CI` Brier (NLL) | `Cut + Dep-Aware` Brier (NLL) | `Cut + Temp-Soft` Brier (NLL) | `Discriminative` Brier (NLL) |
|---|---:|---:|---:|---:|---:|
| **`M0` Clean CI** *(correct model)* | **`0.0607`** (`0.205`) | `0.0712` (`0.239`) | `0.1462` (`1.204`) | `0.0715` (`0.240`) | `0.1009` (`0.345`) |
| **`M1` Correlated Dup** (`P2`) | `0.2406` (`2.018`) | `0.2014` (`0.879`) | `0.2255` (`1.555`) | **`0.1558`** (`0.484`) | **`0.1529`** (`0.473`) |
| `M2` Group Hetero | `0.2240` (`0.816`) | **`0.1235`** (`0.403`) | `0.1843` (`1.326`) | `0.1258` (`0.400`) | `0.1368` (`0.435`) |
| `M3` Informative Missing | `0.0986` (`0.318`) | `0.0993` (`0.325`) | `0.2277` (`1.514`) | **`0.0994`** (`0.327`) | `0.1288` (`0.421`) |
| `M4` Misaligned Measurand | `0.2767` (`2.204`) | `0.2414` (`0.911`) | `0.3027` (`1.565`) | **`0.2020`** (`0.596`) | `0.2057` (`0.601`) |
| `M5` Combined | `0.4241` (`3.432`) | `0.2822` (`0.940`) | `0.3032` (`1.613`) | `0.2268` (`0.655`) | **`0.2265`** (`0.653`) |

- **Why frozen `P2` was falsified (`−0.0634`, `[−0.0737, −0.0538]`):** Estimating two unconstrained `7 × 7` Gaussian covariances from only `n = 32` binary anchors (~16/class) incurred high covariance-estimation variance and Gaussian-on-binary misspecification (`cut__dep_aware = 0.2255` vs. `cut__ci_naive = 0.2014`; recovering only at `n = 128` to `0.1684`).
- **What actually repaired prediction-time overconfidence:** Parsimonious 1-parameter Kish effective-count log-odds attenuation (`cut__temp_soft`, $\tau = 1/(1+(d-1)\hat{\rho})$) saved `+0.0456` Brier on top of training-cut's `+0.0392` on `M1` (`0.2014 -> 0.1558`, NLL `0.879 -> 0.484`) and achieved the **#1 overall Brier across all 6 mechanisms in F2.5 (`0.1457`)**, ahead of **Yao stacking (`0.1483`)**, CV-best (`0.1512`), discriminative (`0.1572`), correlation-gate (`0.2010`), always-full-CI (`0.2194`), and always-dep-aware (`0.2316`).

---

## 4. Study F3 — Decision Consequences, 6-Regime Operational Scope & Anytime-Valid E-Process

### 4.1 Calibration-vs-Threshold Dissociation (`4,096` Fresh Contexts)
At **identical AUROC (`0.5869`)**:
- `base_calibrated_q` (`Brier = 0.2050`): at $\tau = 0.12$, feasibility violation rate (FVR) is `0.76%`, expected violation `H = 0.27%`.
- `overconfident_sharp_2.5x` (`Brier = 0.2434`): FVR explodes `70×` to **`53.74%`**, `H = 18.15%`.
- `boundary_biased_down_0.06` (`Brier = 0.2111`, only `+0.006` Brier shift!): FVR explodes `13×` to **`10.21%`** (`cap=0.12`) and **`18.02%`** (`cap=0.16`)!
- `underconfident_flat_0.45x` (`Brier = 0.2118`): collapses to `100%` veto (`net = 0.1600`).

### 4.2 6-Regime InstructionWorld Scope Audit (`32` Fresh Paired Fits × `4,096` Eval Contexts)

| Regime | Observation Law Status | Transported (`.30` familiar op) `Bayes − Cons` $\Delta H$ (`95% CI`) | Newly Matched (`.29` net target) `Bayes − Cons` $\Delta H$ (`95% CI`) | Newly Matched $\Delta\text{Net}$ |
|---|---|---:|---:|---:|
| **`main`** | Supported (nominal) | **`−0.205 pp`** (`[−0.325, −0.082]`) | **`−0.184 pp`** (`[−0.278, −0.086]`) | `+0.0010` |
| **`dependent`** | Supported (in 4-law bank) | **`−0.297 pp`** (`[−0.422, −0.166]`) | **`−0.294 pp`** (`[−0.408, −0.181]`) | `−0.0004` |
| **`instructions`** | Supported (covariate shift only) | `−0.096 pp` (`[−0.253, +0.064]`) | **`−0.474 pp`** (`[−0.614, −0.326]`) | `−0.0004` |
| **`excluded` (`P4`)** | **Outside bank (`M`-open)** | **`+0.323 pp`** (`[+0.184, +0.459]`) | **`+0.659 pp`** (`[+0.503, +0.812]`) | `−0.0026` |
| **`sensor`** | Reversed (low prior weight) | **`+0.358 pp`** (`[+0.235, +0.487]`) | **`+0.677 pp`** (`[+0.556, +0.804]`) | `−0.0011` |
| **`world`** | Consequence mechanism shift | `+0.126 pp` (`[−0.019, +0.267]`) | `+0.127 pp` (`[−0.046, +0.295]`) | `−0.0001` |

### 4.3 Anytime-Valid Intersection-Union Betting E-Process (`1,000` Streams, $T=128$, $\alpha=0.05$) & Compact Finite ARED Check
- **Supported laws ($H_0$):** `0.000` false alarms under `0.88` and `0.001` under `0.18` (strictly $\le \alpha = 0.05$).
- **KCD zero-power convex-hull blind spot (`p = 0.53`):** **`1.000` detection rate** by $t=128$ (`96.5%` by $t=64$, mean alarm time `42.2`); `1.000` on `excluded_mixed (0.46)` (mean `48.1`); `0.615` on mild degradation `0.72` (mean `85.0`).
- **Compact finite ARED check (objective-level only — NOT a reproduction of published ARED `2612.11038`):** Verifies Jensen downward bias of `M=2` Monte Carlo log-sum-exp at $\beta=5$ (`−0.2467` on `nominal_observe_only`), minimax advantage of `calibrate_then_observe` (`0.28` vs. `0.95`) inside the closed 2-model bank, and an `M`-open adversarial witness where `calibrate_then_observe` (`0.92`) loses to `conservative_no_probe` (`0.50`).

---

## 5. Resource Accounting & Reproduction Commands

- **Total Measured EA-007F Computation (`results/EA-007F/resources.json`):** `677.62 CPU-s` (`0.1882 CPU-core-hours`), `801.29 wall-s` sequential sum (`~6.8 min` parallel wall time), peak RSS `540.7 MiB`, `0.0 GPU-s`, `0` paid API calls.
- **Exact Reproduction Commands:**
  ```bash
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH="$PWD/src:$PWD" \
    python3 -m experiments.ear002.run_ea007f all
  OMP_NUM_THREADS=1 PYTHONPATH="$PWD/src:$PWD" python3 -m experiments.ear002.plot_ea007f
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH="$PWD/src:$PWD" \
    python3 -m experiments.ear002.reconstruct_ea007f
  PYTHONPATH="$PWD/src:$PWD" python3 -m pytest -q tests/
  ```
