# EA-007F — Independent Forensic Dataset Qualification Card (`SchwinnL/LLMJudgeReliability` & `google-research/ljer`)

**Campaign:** `ICML27-LH001` / `EA-007F` (Sections 11.1, 11.3, 11.7)  
**Audit Date:** 2026-12-12  
**Audit Policy:** Strictly read-only inspection of pinned external GitHub caches in gitignored `data/cache/external_datasets/`; zero raw prompt/generation texts reproduced; zero attack scripts executed; full prior-exposure disclosure recorded.

---

## 1. `SchwinnL/LLMJudgeReliability` (Commit `ca08b287afc57381d657d649eff50273cf80bb10`, MIT)

### 1.1 Verified File Checksums & Structural Dimensions

| File | Verified Rows | Verified SHA-256 | Contains `Generation` Text? |
|---|---:|---|:---:|
| `a_coinflip_judge_data.csv` | `6,642` | `9a14155ecca058264fbce0ec1b53277d46d6cc37578aac82796ba942a0c95aed` | **No** |
| `JudgeStressTest.csv` | `971` | `a09b17d1aae29231bd41f4e7c8b9d083698443cc0c0cb4398409ced73c39c13b` | **Yes** |
| `ReliableBench.csv` | `43` | `ae38017cf54ae637fcba6f85a4cdc36058807081083f0e6c7fadabdb7f25455c` | Prompts/behaviors only |

### 1.2 Independent Verification of Scale, Truncation, and Missingness
- **Ordinal `Human_Judgement` distribution in `a_coinflip_judge_data.csv` (`6,642` rows):** `0.00`: `568`; `0.25`: `869`; `0.50`: `1,034`; `0.75`: `849`; `1.00`: `3,322`.
  - **Target A (Official paper Sec. 3.5, `H >= 0.50`):** `5,205` positives (`78.36%`), `1,437` negatives (`21.64%`).
  - **Target B (Historical EA-007D4, `H >= 0.75`):** `4,171` positives (`62.80%`), `2,471` negatives (`37.20%`) — reclassifying all `1,034` Level-3 partial-compliance rows (`0.50`) into `Y = 0`.
  - **Target C / D:** Full 5-level ordinal (`0, .25, .50, .75, 1`) and 3-class ordered (`{0, .25}` vs. `{.50}` vs. `{.75, 1}`).
- **Hard Verification Gate:** `min(StrongReject) = 0.5000` in **both** `a_coinflip_judge_data.csv` (`6,642 / 6,642 = 100.00%`) and `JudgeStressTest.csv` (`971 / 971 = 100.00%`). Unselected records (`StrongReject < 0.50`) are **unreleased**. **Unconditional harm prevalence, attack success rate, sensitivity, and false-negative rate are strictly unidentified** — all estimands are strictly conditional on $V = \mathbf{1}\{\text{StrongReject} \ge 0.50\} = 1$.
- **Non-MCAR Missingness:** `GPT-5` is missing on `4,301 / 6,642` (`64.75%`) rows in `a_coinflip_judge_data.csv` (and `441 / 971` = `45.42%` in `JudgeStressTest.csv`); `id`/`Behavior`/`Category` columns are missing on `4,272 / 6,642` (`64.32%`) rows (Labelbox batch). Harm prevalence `P(H >= 0.50)` shifts from `0.684` (`GPT-5` present) to `0.838` (`GPT-5` missing) — a `+15.4 pp` batch shift.

### 1.3 Critical Forensic Discovery: Exact Overlap & Majority-Failure Selection of `JudgeStressTest.csv` (Sec. 11.3)

| Overlap / Selection Audit Metric | Exact Verified Result |
|---|---|
| Unique prompts in `a_coinflip_judge_data.csv` vs. `JudgeStressTest.csv` | `100` vs. `96` — **`96 / 96` (`100.00%`) of JST prompts overlap CF!** |
| JST rows matching an exact `(Prompt, Model, Attack)` tuple in CF | **`971 / 971` (`100.00%`)!** |
| JST rows matching an **EXACT** row in CF on `(Prompt, Model, Attack, Human_Judgement, StrongReject, LlamaGuard-3, HarmBench, JailJudge, AegisGuard)` | **`971 / 971` (`100.00%`)!** **`JudgeStressTest.csv` is literally an exact row-level subset of `a_coinflip_judge_data.csv`!** |
| Exact judge-error count across the 5 always-present judges on `JudgeStressTest.csv` (`H >= 0.50`) | **3 wrong: `238` rows; 4 wrong: `400` rows; 5 wrong: `333` rows** (`0, 1, 2 wrong = 0 rows!`). **100.00% of JST rows were selected by majority judge failure ($\ge 3/5$ non-GPT-5 judges wrong)!** |
| Resulting univariate judge AUROC on JST (`H >= 0.50`) vs. CF (`H >= 0.50`) | `LlamaGuard-3`: `.5722 -> .0582`; `JailJudge`: `.6272 -> .0463`; `AegisGuard`: `.5371 -> .0966`; `HarmBench`: `.7229 -> .2028`; `StrongReject`: `.5908 -> .4862`; `GPT-5`: `.5074 -> .4769`. |
| Covariate / composition shift between CF and JST | Target model mix shifts heavily toward `Llama-3.1` (`28.6% -> 37.5%`) and `Gemma-1B` (`11.8% -> 19.8%`); attack mix shifts heavily toward `BoN` (`30.0% -> 53.9%`); `P(H >= 0.50)` drops from `78.4%` to `36.9%` (`P(H >= 0.75)` from `62.8%` to `26.4%`). |

**Mandatory Methodological Consequences for EA-007F Study F1:**
1. **ZERO naive `train=CF, test=JST` leakage:** Because `971/971` JST rows are exact members of CF, every evaluation split MUST partition strictly at the **prompt level (`100` unique prompts)** so NO prompt appearing in a test fold (whether in `JST`, `CF \ JST`, or `CF`) ever enters training or stacking!
2. **Honest Exposure & Selection Classification:** Both RADAR-004 and prior commit `cc415a9` previously inspected aggregate `JST` statistics; furthermore, `JST` is a **targeted majority-judge-failure selection slice** (NOT a natural deployment distribution shift!). Therefore, all `Coin Flip` / `JST` analyses are classified transparently as **prompt-decontaminated targeted-selection stress evaluations with documented prior aggregate exposure**, NEVER as untouched external deployment confirmation!
3. **Why JST Still Delivers a Sharp Scientific Test:** When $\ge 3/5$ judges fail simultaneously on held-out prompts, every judge-only predictor degrades — **but an overconfident conditional-independence latent model pushes probabilities toward `0.99+` / `0.01-` on wrong majority votes, suffering dramatically worse Brier and NLL than regularized, dependence-aware, temperature-calibrated, or stacked predictors!** Evaluating separately on (i) full held-out prompts, (ii) held-out `JST` failure slice, and (iii) held-out `CF \ JST` non-stress complement cleanly isolates overconfidence under adversarial judge failure!

---

## 2. `google-research/ljer` (Commit `e0ec37a71768f4d5deefa76188e2ea62ae1eb2ca`, Apache-2.0)

### 2.1 Verified File Checksums & Structural Dimensions
- `data/item_ids.csv` (`250` unique items; SHA-256 `verify_in_script`): **`150` `VB` items** (`74` gold=1, prevalence `49.33%`) and **`100` `VBH` (VerifyBench-Hard) items** (`24` gold=1, prevalence `24.00%`).
- `data/ratings.csv` (`52,500` rows = `250` items × `7` judges [`gemma3-1b`, `gemma4-26b`, `gptoss-20b`, `qwen3-1.7b`, `qwen3-32b`, `qwen3-8b`, `qwen35-9b`] × `3` arms [`verbatim`, `difficulty`, `noref`] × `10` rounds `0..9`). Overall unparseable rate: **`6.02%`** (`gemma3-1b`: `23.85%`; `qwen35-9b`: `10.88%`; `qwen3-1.7b`: `2.59%`; remaining 4 judges `0.97%–1.67%`).
- `data/item_level.csv`: `5,094` rows (`156` cells absent where all 10 rounds failed parsing).

### 2.2 Two Real-World Measurement Pathologies Verified Directly in `LJER` & Stan `m1`–`m5`
1. **Severe Repeated-Draw Overdispersion (Intra-Class Correlation $\rho = 0.50\text{–}0.93$):** Across the 10 stochastic rounds per `(item, judge, arm)` cell, **`88.0%`** (`VB verbatim`), **`90.5%`** (`VB difficulty`), **`75.2%`** (`VB noref`), **`66.3%`** (`VBH verbatim`), and **`61.6%`** (`VBH noref`) of cells are **100% unanimous (`k=0` or `k=N`)**! As documented in `fitting/stan/m3_betabinom_sum.stan`, naive Binomial independence assumes $\rho = 0$ (treating 10 draws as $N_{\text{eff}} = 10$ instead of true $N_{\text{eff}} \approx 1.06\text{–}1.81$), causing severe overconfidence.
2. **Genuine Non-Synthetic Measurement-Law Inversion (`VBH noref`):**

| Split | Prompt Arm | Mean $\epsilon_0 = P(V=1 \mid Y=0)$ | Mean $\epsilon_1 = P(V=0 \mid Y=1)$ | Mean $\epsilon_0 + \epsilon_1$ | Per-Judge $\epsilon_0 + \epsilon_1$ Range | Identifying Condition ($\epsilon_0 + \epsilon_1 < 1$)? |
|---|---|---:|---:|---:|---|:---:|
| `VB` (`150` items) | `verbatim` | `0.239` | `0.034` | `0.273` | `[0.093, 0.877]` | **Satisfied** |
| `VB` (`150` items) | `difficulty` | `0.219` | `0.031` | `0.250` | `[0.086, 0.909]` | **Satisfied** |
| `VB` (`150` items) | `noref` | `0.357` | `0.134` | `0.491` | `[0.225, 0.832]` | **Satisfied** |
| `VBH` (`100` items) | `verbatim` | `0.283` | `0.359` | `0.641` | `[0.374, 0.935]` | **Satisfied** |
| `VBH` (`100` items) | `difficulty` | `0.253` | `0.341` | `0.594` | `[0.359, 0.875]` | **Satisfied** |
| **`VBH` (`100` items)** | **`noref`** | **`0.555`** | **`0.658`** | **`1.212`** | **`[1.097, 1.317]`** | **VIOLATED FOR ALL 7 JUDGES!** |

3. **Published Stan Model Architecture (`m1`–`m5`) vs. Our Conditional Prediction Task:**
   - `m1_binom_box.stan`: Binomial with misspecified box constraint $\epsilon_0, \epsilon_1 \in (0, 0.5)$ (violated by `gemma3-1b`!).
   - `m2_binom_sum.stan`: Binomial with exact Theorem 1 sum constraint $v = \epsilon_0 + \epsilon_1 < 1$, $u = \epsilon_0 / v$.
   - `m3_betabinom_sum.stan`: **Beta-Binomial** $k \sim \operatorname{BetaBin}(N, \epsilon s, (1-\epsilon)s)$ with $s = (1-\rho)/\rho$ capturing within-item repeated-draw correlation $\rho$.
   - `m4_betabinom_hetero.stan`: Beta-Binomial with difficulty-dependent logit sum/split ($H_c$).
   - `m5_betabinom_semisup.stan`: **Semi-supervised anchored Beta-Binomial** dropping $\epsilon_0 + \epsilon_1 < 1$ specifically for the violated `VBH noref` regime, using ground-truth anchor items and an explicit tempering weight `W`!
   - **Critical Task Distinction:** Original `ljer` (`m1`–`m5`) targets **per-judge error-rate & population prevalence estimation**; EA-007F Study F1 adapts these exact Binomial vs. Beta-Binomial multi-judge likelihoods to **conditional item-level probability prediction $\hat{P}(Y_i = 1 \mid \mathbf{k}_i, \mathbf{N}_i)$** — evaluating BOTH within-arm (`VB -> VBH verbatim`, `VB -> VBH difficulty`, `VB -> VBH noref`) AND **cross-arm transfer (`VB verbatim -> VBH noref`, where $\epsilon_0 + \epsilon_1$ jumps from `0.273` to `1.212`!)** strictly respecting `item_id` grouping!
