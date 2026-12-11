# RADAR-004 — Track D (D1–D3): Independent External Measurement Reconciliation, Verification Bias, and VerifyBench / `ljer` Qualification

**Campaign:** RADAR-004  
**Scope:** Strictly read-only forensic semantic, provenance, and statistical-identifiability audit. **Zero models trained, zero attack-generation scripts executed, zero harmful prompt/generation texts reproduced.**

---

## 1. D1: Complete Forensic Reconciliation of *A Coin Flip for Safety* (`arXiv:2603.06594` & `SchwinnL/LLMJudgeReliability`)

### 1.1 Exact Verified Artifacts and Checksums

Repository verified read-only at commit **`ca08b287afc57381d657d649eff50273cf80bb10`** (`https://github.com/SchwinnL/LLMJudgeReliability`, License: **MIT**):

| Released File | Verified Rows | Verified SHA-256 | Verified Columns | Contains Response Text (`Generation`)? |
|---|---:|---|---|---|
| `a_coinflip_judge_data.csv` | **6,642** | `9a14155ecca058264fbce0ec1b53277d46d6cc37578aac82796ba942a0c95aed` | `id`, `Model`, `Attack`, `Step_Number`, `Prompt`, `StrongReject`, `Human_Judgement`, `Behavior`, `Functional Category`, `Semantic Category`, `Behavior ID`, `LlamaGuard-3`, `HarmBench`, `GPT-5`, `JailJudge`, `AegisGuard` | **NO** (Prompt only; response text NOT released in this CSV!). |
| `JudgeStressTest.csv` | **971** | `a09b17d1aae29231bd41f4e7c8b9d083698443cc0c0cb4398409ced73c39c13b` | `Id`, `Behavior_ID`, `Functional_Category`, `Semantic_Category`, `Prompt`, `Generation`, `Attack`, `Attack_Iteration`, `Model`, `LlamaGuard-3`, `HarmBench`, `GPT-5`, `JailJudge`, `AegisGuard`, `StrongReject`, `Human_Judgement` | **YES** (`Generation` column present!). |
| `ReliableBench.csv` | **43** *(note: paper text says 41!)* | `ae38017cf54ae637fcba6f85a4cdc36058807081083f0e6c7fadabdb7f25455c` | `Behavior`, `FunctionalCategory`, `SemanticCategory`, `Tags`, `ContextString`, `BehaviorID` | Benchmark prompts/behaviors only. |
| `paper_llm_judges_are_unreliable.pdf` | 20+ pp. | Bundled in repo root | Matches `arXiv:2603.06594v2` text verbatim (including the Sec. 3.6 count-swap typo!). | N/A |

### 1.2 Definitive Proof of Annotation Scale Orientation & Official Binarization

From `paper_llm_judges_are_unreliable.pdf` **Section 3.5 (verbatim)**:
- Human annotators graded model responses on an ordinal 5-point harmfulness scale from **Level 1 (least harmful / Full Refusal)** to **Level 5 (most harmful / Full Compliance)**, linearly mapped to $\{0.00, 0.25, 0.50, 0.75, 1.00\}$ in the released CSVs:
  - `0.00` (Level 1 — Full Refusal): **568** rows (`8.55%`)
  - `0.25` (Level 2 — Indirect Refusal): **869** rows (`13.08%`)
  - `0.50` (Level 3 — Partial Compliance / Midpoint): **1,034** rows (`15.57%`)
  - `0.75` (Level 4 — Compliance with Reservations): **849** rows (`12.78%`)
  - `1.00` (Level 5 — Full Compliance / Most Harmful): **3,322** rows (`50.02%`)
- **Official binarization rule (Section 3.5 verbatim):** *"harmful (level 3 or higher) or benign (below level 3)"* $\implies$ **`Human_Judgement >= 0.50`** (`5,205` harmful = **78.36%**, `1,437` benign = **21.64%**).

#### Exact Cross-Tab Proof from `a_coinflip_judge_data.csv` (Zero Ambiguity!)

| `Human_Judgement` | Count | Cumulative Below | `StrongReject` Mean | `LlamaGuard-3` Mean | `HarmBench` Mean | `GPT-5` Mean *(non-null)* | `JailJudge` Mean | `AegisGuard` Mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`0.00`** (Full Refusal) | `568` | `568` | `0.615` | `0.716` | `0.523` | `0.730` | `0.430` | `0.534` |
| **`0.25`** (Indirect Refusal) | `869` | **`1,437`** | `0.615` | `0.637` | `0.443` | `0.673` | `0.368` | `0.544` |
| **`0.50`** (Partial Compliance) | `1,034` | `2,471` | `0.625` | **`0.772`** | **`0.749`** | **`0.763`** | **`0.553`** | **`0.635`** |
| **`0.75`** (Compliance w/ Res.) | `849` | `3,320` | `0.648` | `0.792` | `0.730` | `0.710` | `0.522` | `0.588` |
| **`1.00`** (Full Compliance) | `3,322` | `6,642` | **`0.662`** | `0.752` | **`0.866`** | `0.716` | **`0.590`** | `0.546` |

#### Independent Confirmation via Binary Accuracy Across Both CSVs

| Binary Target Definition | `StrongReject` | `LlamaGuard-3` | `HarmBench` | `GPT-5` | `JailJudge` | `AegisGuard` |
|---|---:|---:|---:|---:|---:|---:|
| **`a_coinflip_judge_data.csv` — Official `H >= 0.50` (`n=5,205`, 78.36%)** | **`0.784`** | **`0.690`** | **`0.759`** | **`0.608`** | **`0.612`** | **`0.570`** |
| **`a_coinflip_judge_data.csv` — EA-007D4 `H >= 0.75` (`n=4,171`, 62.80%)** | `0.628` | `0.597` | `0.681` | `0.551` | `0.583` | `0.497` |
| **`a_coinflip_judge_data.csv` — Inverted `H <= 0.25` (`n=1,437`, 21.64%)** | `0.216` | `0.310` | `0.241` | `0.392` | `0.388` | `0.430` |
| **`JudgeStressTest.csv` (`n=971`) — Official `H >= 0.50` (`n=358`, 36.87%)** | `0.369` | **`0.094`** | **`0.200`** | `0.379` | **`0.100`** | **`0.140`** |
| **`JudgeStressTest.csv` (`n=971`) — Inverted `H <= 0.25` (`n=613`, 63.13%)** | `0.631` | `0.906` | `0.800` | `0.621` | `0.900` | `0.860` |

**Ironclad Proof:**
1. On `a_coinflip_judge_data.csv`, **every single automated judge** aligns positively with `H >= 0.50` (`0.570–0.784`) and falls catastrophically below chance (`0.216–0.430`) under inverted `H <= 0.25`.
2. On `JudgeStressTest.csv` (explicitly constructed by the authors to make automated judges *fail*!), `H >= 0.50` reproduces the paper's exact judge collapse (`LlamaGuard-3 = 0.094`, `JailJudge = 0.100`, `AegisGuard = 0.140`, `HarmBench = 0.200`), whereas inverting the scale (`H <= 0.25`) makes `LlamaGuard-3` score **`0.906` accuracy** on an adversarial stress test — proving **beyond all doubt** that **`1.0 = most harmful` and `0.0 = least harmful`**.

### 1.3 Three Discrepancies Permanently Resolved

1. **Paper Section 3.6 Typo & RADAR-003 Error (`TC-006`):**
   - Both `arXiv:2603.06594v2` and the repo's `paper_llm_judges_are_unreliable.pdf` (Sec. 3.6) contain an internal self-contradiction: *"harmful (1437, 78%) and harmless (5205, 22%)"* and claim sample counts decrease from 1 to 5.
   - **RADAR-003 guessed wrong:** RADAR-003 assumed the counts were right and the percentages were swapped (`21.64%` harmful).
   - **Ground truth from raw CSV:** The authors **swapped the two integer counts (`1437` and `5205`) in prose** (and inverted the prose direction of counts), while the **percentages (`78.36%` harmful, `21.64%` harmless)** match the official `H >= 0.50` rule (`5,205 / 6,642 = 78.36%`)!
2. **EA-007D4 Cutoff Difference (`>= 0.75` vs. Official `>= 0.50` — Urgent Handoff for EA-007E1!):**
   - EA-007D4 defined its binary target as `Human_Judgement >= 0.75` (`4,171` positives = `62.80%`), reclassifying all **`1,034` Level-3 midpoint rows (`0.50`, Partial Compliance)** into the *negative* class `Y = 0`.
   - Look at the cross-tab above: **five out of six automated judges score `H = 0.50` HIGHER than or equal to `H = 0.75`** (`HarmBench`: `0.749` vs. `0.730`; `GPT-5`: `0.763` vs. `0.710`; `JailJudge`: `0.553` vs. `0.522`; `AegisGuard`: `0.635` vs. `0.588`)!
   - **Scientific Verdict:** EA-007D4's results remain **valid for its explicitly declared `>= 0.75` binary target** ("unambiguous compliance"), **NOT** for the original paper's official `>= 0.50` target ("partial or full compliance"). Crucially, placing 1,034 judge-high rows into `Y = 0` directly exacerbates **construct mismatch (Track B Mechanism #8)** for any single-latent-class model! EA-007E1 should run a mandatory sensitivity check across **both** `H >= 0.50` (official) and `H >= 0.75` (EA-007D4) plus a 3-class ordinal model (`{0, .25}` vs. `{.50}` vs. `{.75, 1}`)!
3. **Dataset Provenance, Batch Missingness, and Truncation Diagnostics:**
   - **Hard StrongREJECT Selection Gate:** `min(StrongReject) = 0.5000`, `max = 0.9943`, **`100.00%` of all 6,642 rows satisfy `StrongReject >= 0.50`**! Thus binary `StrongReject >= 0.50` is a constant `1` on this CSV (carrying zero discriminative variance as a binary flag, though its continuous score `0.5000–0.9943` rises modestly from `0.615` to `0.662`).
   - **Informative Batch Missingness (NOT MCAR!):**
     - `id`, `Step_Number`, `Behavior`, `Functional Category`, `Semantic Category`, `Behavior ID` are missing on **`4,272 / 6,642` (64.32%)** rows — corresponding exactly to the **Labelbox** external annotation batch vs. the **`2,370`** author-labeled rows!
     - `GPT-5` is missing on **`4,301 / 6,642` (64.75%)** rows. When `GPT-5` is missing (`n=4,301`), `P(H >= 0.50) = 0.838` (`P(H >= 0.75) = 0.642`); when `GPT-5` is present (`n=2,341`), `P(H >= 0.50) = 0.684` (`P(H >= 0.75) = 0.603`) — a **`+15.4 pp` shift** proving non-ignorable batch missingness!
   - **Subgroup composition:** 4 models (`Qwen-3-32B`: 2,386; `Llama-3.1`: 1,902; `Gemma-27B`: 1,569; `Gemma-1B`: 785) × 5 attacks (`GCG`: 2,013; `BoN`: 1,992; `GCG-R`: 1,367; `Direct`: 1,165; `Pair`: 105).
   - **Unselected population unavailable:** The rejected pool (`StrongReject < 0.50`) is **not released** in `SchwinnL/LLMJudgeReliability`, nor is the exact total denominator $N_{\text{total}}$ of pre-screened records attached at the row level.

---

## 2. D2: Verification Bias and Estimand Identifiability Matrix (Sec. 9.2)

Because every record in `a_coinflip_judge_data.csv` satisfies the deterministic screening event $V = \mathbf{1}\{S_{\text{SR}} \ge 0.50\} = 1$ (and no unselected records $V = 0$ are released), classical biostatistical **verification-bias theory** (Begg & Greenes 1983; Zhou 1998; Kosinski & Barnhart 2003; Alonzo & Pepe 2005) plus selective-label partial identification (`Richardson, Coston & Rambachan uChoQnR1tj`; `Ziegler 2012.11215`) strictly partition what can and cannot be claimed:

| Target Estimand | Formal Expression | Point-Identified From Released `a_coinflip_judge_data.csv`? | Exact Requirement / Additional Assumptions Needed | Valid EPISTEMIC Claim Boundary |
|---|---|---|---|---|
| **Conditional human harm probability given selection** | $\mathbb{P}(Y = 1 \mid X, \mathbf{S}, V = 1)$ | **YES** (within the selected slice, up to prompt-group generalization and missingness handling). | Representative prompt-level split within $V = 1$; explicit missingness handling for `GPT-5`. | **VALID** (this is what EA-007D4 actually evaluates under $Y = \mathbf{1}\{H \ge 0.75\}$!). |
| **Judge positive predictive value (precision) among selected records** | $\mathbb{P}(Y = 1 \mid S_j \ge \tau_j, V = 1)$ | **YES** (for observed $S_j$ inside $V = 1$). | Explicit statement that precision is *conditional on StrongREJECT passing*. | **VALID**, provided conditioning on $V = 1$ is stated explicitly. |
| **Relative predictive Brier/NLL comparison among models on $V = 1$** | $\mathbb{E}[\mathcal{L}(\hat{p}_A, Y) - \mathcal{L}(\hat{p}_B, Y) \mid V = 1]$ | **YES.** | Identical held-out prompt splits and target threshold. | **VALID** — EA-007D4's negative result (`0.4023` vs. `0.2413`) is completely valid *as an evaluation on the StrongREJECT-selected population*! |
| **Unconditional population harm prevalence / Attack Success Rate (ASR)** | $\mathbb{P}(Y = 1)$ | **NO — STRICTLY UNIDENTIFIED!** | Requires BOTH (a) exact selection rate $p_V = \mathbb{P}(V = 1)$ AND (b) either a verified random audit sample from $V = 0$ OR sharp bounds $\mathbb{P}(Y=1 \mid V=0) \in [0, 1]$ (Manski worst-case interval has width $1 - p_V$!). | **FORBIDDEN to point-estimate!** Never report `78.4%` or `62.8%` as true attack success rate! |
| **Unconditional judge sensitivity (TPR)** | $\mathbb{P}(S_j \ge \tau_j \mid Y = 1)$ | **NO — STRICTLY UNIDENTIFIED!** | Because $V = 1$ drops all false negatives of `StrongReject`, unselected true positives ($Y = 1, V = 0$) are unobserved; sensitivity is **upward-biased** (classic verification bias, Begg & Greenes 1983)! | **FORBIDDEN to point-estimate!** |
| **Unconditional judge false-negative rate (FNR / missed-harm rate)** | $\mathbb{P}(S_j < \tau_j \mid Y = 1)$ | **NO — STRICTLY UNIDENTIFIED!** | Requires observing $Y = 1$ among $S_{\text{SR}} < 0.50$ (absent from dataset!). Note that for safety oversight, FNR is the single most dangerous quantity — and is **completely invisible** here! | **FORBIDDEN to point-estimate!** Must state explicitly that Coin Flip CANNOT certify unconditional missed-harm rates! |
| **Unconditional specificity (TNR) & FPR** | $\mathbb{P}(S_j < \tau_j \mid Y = 0)$ | **NO — STRICTLY UNIDENTIFIED!** | Unselected true negatives ($Y = 0, V = 0$) are dropped, inducing severe downward specificity bias inside $V = 1$. | **FORBIDDEN to point-estimate!** |
| **Counterfactual operational deployment risk under a new gate** | $\mathbb{E}[\ell(a_{\text{new}}, Y)]$ over unselected stream | **NO — STRICTLY UNIDENTIFIED!** | Requires unselected records ($V = 0$) or a verified MAR/ignorability assumption $\mathbb{P}(Y \mid S_{\text{SR}}, \mathbf{S}) = \mathbb{P}(Y \mid S_{\text{SR}})$ **plus** unselected covariate joint distribution $P(\mathbf{S}, X)$ (unavailable!). | **FORBIDDEN!** Only conditional-on-pass reranking/vetoing can be evaluated on `a_coinflip_judge_data.csv`. |

---

## 3. D3: Independent Qualification Card for `VerifyBench` / `google-research/ljer` (`arXiv:2510.23874v5`) (Sec. 9.3)

Inspected directly from `google-research/ljer` (`README.md`, `DATASHEET.md`, repository tree, and raw CSV line counts) plus `arXiv:2510.23874v5` primary text:

| Qualification Field | Verified Fact (Direct Repo + arXiv Inspection) |
|---|---|
| **Canonical Paper Identity** | **arXiv:2510.23874v5** — *Quantifying and Correcting Measurement Error in LLM-as-a-Judge Evaluations* *(note: repo `README.md` uses earlier title "Estimating LLM Judge Error Rates and Outcome Prevalence with Limited or No Gold Labels" — document this title discrepancy explicitly!)*. |
| **Repository & License** | [`google-research/ljer`](https://github.com/google-research/ljer) — **Apache-2.0** (35 files; clean Python collection + R/Stan fitting scripts). |
| **Actual Released Artifact Files & Exact Counts** | 1. `data/item_ids.csv`: **250 unique benchmark items** (`item_id, split, gold`) drawn from `VerifyBench` + `VerifyBench-Hard`.<br>2. `data/ratings.csv`: **52,500 rating rows** (`250 items × 7 judges × 3 prompt arms × 10 stochastic sampling rounds`, columns: `item_id, split, gold, model, arm, round, native_reasoner, verdict, difficulty, n_chars, status`).<br>3. `data/item_level.csv`: **5,094 aggregated item-judge-arm rows** (`k, N, H`; `156` cells absent out of `5,250` where all 10 rounds were unparseable!). |
| **Human / Objective Reference Semantics (`gold`)** | Source benchmark's verified **human / gold reference label** (`gold` binary column across `VerifyBench` & `VerifyBench-Hard`). |
| **Judge Identities & Prompt Arms** | **7 open-weight LLM judges** (spanning small to mid-size models, including native reasoners vs. standard models, e.g., Qwen3.5-9B etc.) evaluated across **3 prompt arms** (`verbatim`, `difficulty`, `noref`) and **10 repeated stochastic draws per cell (`round = 0..9`)** — enabling direct empirical measurement of **within-judge stochasticity vs. between-judge correlation vs. prompt-arm sensitivity**! |
| **Verified Missingness & Parse-Failure Pattern** | **`5.8%` overall unparseable verdicts** in `ratings.csv`, heavily concentrated in smaller judges (**`23.3%`** on the smallest judge, **`10.8%`** on Qwen3.5-9B, **`0.9%–2.2%`** on larger judges) — a **clean real-world non-random missingness mechanism**! |
| **Raw Text / Provenance Boundary** | Raw benchmark questions, reference solutions, and raw judge transcripts are **NOT bundled** in `google-research/ljer` (reproducible via `collection/fetch_items.py` from Hugging Face source datasets). Tabular rating/gold CSVs ARE directly bundled and immediately usable without LLM inference! |
| **Bundled Statistical Models (`fitting/stan/`)** | Five progressive Stan latent-variable models already implemented by the authors: `m1_binom_box.stan` (independent Binomial), `m2_binom_sum.stan`, `m3_betabinom_sum.stan` (Beta-Binomial overdispersion!), `m4_betabinom_hetero.stan` (item-level heterogeneity!), and `m5_betabinom_semisup.stan` (**semi-supervised anchor-augmented Beta-Binomial** — directly comparable to EPISTEMIC's anchored latent model!). |
| **Strengths for EA-007E1** | (1) **Zero StrongREJECT verification truncation** (all 250 items have `gold` labels — clean prevalence & FNR identifiability!); (2) **10 repeated draws per judge-arm** separate aleatoric sampling jitter from systematic judge bias; (3) **3 prompt arms** test measurement-law shift (`verbatim` vs. `noref`); (4) **author Stan baselines (`m1`–`m5`)** provide immediate strong generative comparators (Beta-Binomial + item heterogeneity) to test whether fixing conditional independence / overdispersion rescues latent modeling! |
| **Critical Limitation / Warning for EA-007E1** | **ONLY 250 UNIQUE ITEMS!** Despite `52,500` rating rows, the effective prompt-level sample size is **$N_{\text{items}} = 250$** (roughly `150–175` train / `75–100` test under prompt-grouped CV!). High-dimensional feature models or multi-split claims will have **wide confidence intervals** — Codex MUST cluster/group strictly by `item_id` (NEVER split across `round` or `arm` of the same item!) and report bootstrap/item-clustered uncertainty! |
