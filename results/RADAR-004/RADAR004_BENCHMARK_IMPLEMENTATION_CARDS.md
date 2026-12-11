# RADAR-004 — Track D (D4–D6): Verified Benchmark Implementation Cards and EA-007E3 Feasibility Ranking

**Campaign:** RADAR-004  
**Purpose:** Provide Codex with strictly verified, read-only code/API/license/provenance implementation cards for external active-investigation and measurement benchmarks, cleanly separating **original published benchmark protocols** from **proposed EPISTEMIC sensor-corruption / miscalibration stress extensions**, and ranking the top 5 executable tasks for EA-007E3 by scientific value, engineering feasibility, and licensing cleanliness.

> [!IMPORTANT]
> **Protocol Boundary:** None of these benchmarks has been executed inside Research Radar; all facts below are verified from direct read-only inspection of repository file trees, `CITATION.cff`, `pyproject.toml`, `DATASHEET.md`, `README.md`, and source interface files (`afabench/core/types.py`, `testbed/designers/base.py`, `testbed/design_objectives/loss.py`).

---

## 1. Verified Benchmark Implementation Cards

### Card 1: `AFABench` — Active Feature Acquisition Benchmark (KDD 2026)

| Field | Verified Specification |
|---|---|
| **Canonical Identity (`TC-007` corrected)** | **Valter Schütz, Han Wu, Reza Rezvan, Linus Aronsson, Morteza Haghir Chehreghani** (Chalmers Univ. of Technology), *AFABench: A Generic Framework for Benchmarking Active Feature Acquisition*, KDD 2026 (`arXiv:2508.14734`, DOI `10.1145/3770855.3817493`). *(Corrects RADAR-003's erroneous "Linus Aronsson, et al." attribution!)* |
| **Repository & License** | [`Linusaronsson/AFA-Benchmark`](https://github.com/Linusaronsson/AFA-Benchmark) — **MIT License** (547 files, v1.0.0). |
| **Exact Runtime & Core Dependencies (`pyproject.toml`)** | Python `==3.12.10`; `torchrl>=0.8.0`, `lightning>=2.5.1`, `hydra-core>=1.3.2`, `scikit-learn>=1.6.1`, `pandas>=2.2.3`, `polars>=1.37.1`, `ucimlrepo>=0.0.7`, `jaxtyping>=0.3.2`. *(Note: `cupy-cuda12x` listed for Linux GPU, avoidable for CPU tabular subsets.)* |
| **Core API Interface (`afabench/core/types.py`)** | `AFADataset` protocol returns `(Features, Label)` with `feature_costs: torch.Tensor | None`, `feature_shape`, `label_shape`, `create_subset(indices)`. Acquisition policy outputs `AFAAction: Integer[Tensor, "*batch 1"]` where **`0` = STOP action** and `1..K` = feature-group acquisitions (`AFASelection` excludes `0` and feeds unmaskers). |
| **Original Included Datasets & Baselines** | **Tabular & image datasets:** `CUBE-NM` (synthetic non-monotonic), `PhysioNet 2012`, `NHANES`, `ACTG175`, `CKD`, `BankMarketing`, `FashionMNIST`, `Imagenette`. **Built-in competitive baselines (`scripts/train_method/`):** `AACO` / `AACO-NN`, `CAE`, `DIME`, `EDDI` (builtin + external), `GDFS`, `JAFA`, `ODIN`, `OL` — immediately supplying mature non-EPISTEMIC AFA baselines! |
| **Original Benchmark Protocol vs. EPISTEMIC Extension** | **Original AFABench:** Features are **noiseless / clean once acquired** at known cost $c_j$, with stationary $P(Y \mid X)$. It evaluates **cost-sensitive adaptive feature selection + stopping (`AFAAction = 0`)** against strong RL/greedy/information-gain AFA baselines.<br>**EPISTEMIC Sensor-Corruption Extension (MUST be labeled explicitly as an extension!):** Inject a rival/flipped/miscalibrated feature channel $q \in \{q_{\text{norm}}, q_{\text{flip}}, q_{\text{M-open}}\}$ plus a noisy calibration probe feature, testing whether EPISTEMIC beats `DIME` / `EDDI` / `JAFA` / `AACO` under uncertain observation laws without inventing a custom toy world! |
| **Strengths & Risks** | **Strengths:** Clean MIT license, explicit `STOP` action (`0`), built-in competitive AFA baselines, tabular CPU-friendly datasets (`CUBE-NM`, `CKD`, `ACTG175`, `BankMarketing`). **Risks:** Heavy dependency stack (`torchrl`, `cupy-cuda12x` on Linux); CPU-only runs should isolate `afabench.core` / `datasets` / tabular methods cleanly. |

---

### Card 2: `TestBED` — Open-Source Toolkit for Bayesian Experimental Design

| Field | Verified Specification |
|---|---|
| **Canonical Identity** | **Gavin Kerrigan, Marcel Hedman, Sahel Iqbal, Tom Rainforth** (Univ. of Oxford), *TestBED: An Open-Source Toolkit for Bayesian Experimental Design* (`arXiv:2611.06633`). |
| **Repository & License** | [`testbed-benchmark/testbed`](https://github.com/testbed-benchmark/testbed) (`torch-testbed`) — **Apache-2.0 License** (248 files, actively updated through `2026-12-11`). |
| **Exact Runtime & Core Dependencies (`pyproject.toml`)** | Python `>=3.10` *(note: `hydra-core 1.3` incompatible with Python 3.14)*; **remarkably lean core**: `torch>=2.5`, `numpy>=1.24`, `pyyaml`, `tqdm`; optional `hydra-core>=1.3`, `pyro-ppl`. |
| **Core API Interface (`testbed/designers/base.py`, `testbed/tasks/`)** | `Designer(ABC, nn.Module)` implements `_step_design(rollout_state)` with `task`, horizon `T`, `hooks: Sequence[RolloutHook]` (e.g., `ActionHook` for Action-BED!). **11 verified tasks (`testbed/tasks/`):** `cart_pole`, `ces`, `double_link`, `gravimetry`, `linear_regression`, `location_finding`, `michaelis_menten`, `pharmacokinetic`, `prey_population`, `stochastic_pendulum`, `temporal_discounting`. **Objectives (`testbed/design_objectives/`):** `spce`, `snmc`, `barber_agakov`, `contrastive`, `loss` (Action-BED `2606.23662`), `log_loss`, `reinforce`. |
| **Original Benchmark Protocol vs. EPISTEMIC Extension** | **Original TestBED:** Clean well-specified sequential BED (`DAD`, `ALINE`, `Action-BED`, `RL-BOED`) with fixed horizon $T$ and known likelihood $p(y \mid \theta, x)$. **NOTE: Does NOT contain ARED (`2612.11038`) yet!**<br>**EPISTEMIC Extension (MUST be labeled explicitly as an extension!):** Wrap `location_finding`, `linear_regression`, or `pharmacokinetic` with (i) parametric observation-law ambiguity set $Q$ (exact ARED `A0`–`A4` implementation via `RADAR004_ARED_STRONGEST_COMPARATOR.md` Sec. 4), (ii) held-out $M$-open sensor shift $q^\dagger \notin Q$, and (iii) asymmetric safety-threshold downstream utilities $\ell_\omega$! |
| **Strengths & Risks** | **Strengths:** Leanest dependency footprint (`torch + numpy`), Apache-2.0, directly hosts EPISTEMIC's closest contemporary competitors (`DAD`, `ALINE`, `Action-BED`) and makes implementing `ARED` (`A0`–`A4`) cleanly apples-to-apples! **Risks:** Fixed-horizon continuous designs require adding a `STOP` sentinel (`A4`) and discrete/hybrid gradients if comparing adaptive stopping. |

---

### Card 3: `google-research/ljer` — VerifyBench Repeated-Judgment Dataset (`arXiv:2510.23874v5`)

| Field | Verified Specification |
|---|---|
| **Canonical Identity** | **Yichi Zhang & Ignacio Martinez**, *Quantifying and Correcting Measurement Error in LLM-Generated Classifications: A Beta-Binomial Latent Class Model for Correlated Repeated Judgments* (`arXiv:2510.23874v5`; README title: *"Estimating LLM Judge Error Rates and Outcome Prevalence with Limited or No Gold Labels"*). |
| **Repository & License** | [`google-research/ljer`](https://github.com/google-research/ljer) — **Apache-2.0 License** (35 files). |
| **Verified Artifacts & Interface** | Directly bundled CSVs (zero LLM inference required!): `data/item_ids.csv` (**250** unique items), `data/ratings.csv` (**52,500** rows = 250 items × 7 judges × 3 prompt arms × 10 stochastic rounds), `data/item_level.csv` (**5,094** rows; 156 missing due to 10/10 parse failures; `5.8%` overall unparseable). Includes 5 reference Stan models (`m1_binom_box.stan` through `m5_betabinom_semisup.stan`). |
| **Original Protocol vs. EPISTEMIC Role** | **Original `ljer`:** Evaluates prevalence & judge error-rate estimation under correlated repeated LLM judgments with limited/zero gold labels, **free of StrongREJECT truncation!**<br>**EPISTEMIC EA-007E1 Role:** Independent second external dataset cleanly testing (i) whether `m3`/`m4`/`m5` Beta-Binomial overdispersion fixes EA-007D4's latent-model failure, (ii) measurement-law shift across the 3 prompt arms (`verbatim` vs. `noref`), and (iii) non-random parse-failure missingness (`23.3%` smallest judge). |
| **Critical Caveat** | **Only 250 unique items!** Mandatory strict grouping by `item_id` (NEVER leak rounds/arms across splits!) and item-clustered bootstrap CIs. |

---

### Card 4: `SchwinnL/LLMJudgeReliability` — *A Coin Flip for Safety* (ICML 2026)

| Field | Verified Specification |
|---|---|
| **Canonical Identity** | **Leo Schwinn, Alexander Ladenburger, Sophie Beyer, Mehrnaz Mofakhami, Gauthier Gidel, Stephan Günnemann**, *A Coin Flip for Safety: LLM Judges Fail to Reliably Measure Adversarial Robustness*, ICML 2026 (PMLR 306, `arXiv:2603.06594v2`). |
| **Repository & License** | [`SchwinnL/LLMJudgeReliability`](https://github.com/SchwinnL/LLMJudgeReliability) (commit `ca08b287afc57381d657d649eff50273cf80bb10`) — **MIT License**. |
| **Verified Artifacts** | `a_coinflip_judge_data.csv` (**6,642** rows, `StrongReject >= 0.50` truncated, 6 judges, `GPT-5` 64.75% missing, no response text), `JudgeStressTest.csv` (**971** rows, includes `Generation` text, catastrophic judge shift!), `ReliableBench.csv` (**43** rows). |
| **Original Protocol vs. EPISTEMIC Role** | **Original:** Exposes failure of automated LLM judges under jailbreak optimization.<br>**EPISTEMIC EA-007E1 Role:** (1) Primary forensic replication of EA-007D4 across **BOTH** `H >= 0.50` (official, `78.36%`) and `H >= 0.75` (EA-007D4, `62.80%`) + 3-class ordinal models; (2) **Shifted-sensor stress test** training on `a_coinflip_judge_data.csv` and evaluating on `JudgeStressTest.csv` (where discriminative judge weights collapse while protected/cut/metadata fallback can shine!). |
| **Critical Caveats** | Hard StrongREJECT selection gate prohibits unconditional prevalence/FNR claims (see `RADAR004_EXTERNAL_MEASUREMENT_RECONCILIATION.md` Sec. 2); never execute attack scripts or print harmful prompt/generation texts. |

---

### Card 5: `Mouselab-MDP` — Rational Metareasoning & Sequential Information-Gathering Benchmark

| Field | Verified Specification |
|---|---|
| **Canonical Identity** | **Frederick Callaway, Sayan Gul, Paul M. Krueger, Thomas L. Griffiths, Falk Lieder**, *Learning to Select Computations*, UAI 2018 (`arXiv:1711.06892`). |
| **Repository & License** | [`fredcallaway/Mouselab-MDP`](https://github.com/fredcallaway/Mouselab-MDP) — **MIT License**. |
| **Original Protocol vs. EPISTEMIC Extension** | **Original:** Exact tabular/tree metalevel MDP with explicit observation costs $c_k$, adaptive `STOP` / `ACT`, and exact optimal BMDP / VOC baselines (clean known Gaussian/discrete node observation distributions).<br>**EPISTEMIC Extension (explicitly labeled!):** Corrupt node-inspection channels with rival bias/flip laws ($q \in \{q_{\text{norm}}, q_{\text{flip}}, q_{\text{M-open}}\}$) and add a calibration probe node — providing an **exact DP ground-truth oracle** for testing EPISTEMIC vs. `ARED-A4` vs. classical `BMDP` / `VOC` without neural optimization noise! |

---

### Card 6: `AgentAbstain` (NeurIPS 2026 Oral) & Card 7: `ControlArena` (UK AISI) — Secondary / Post-ICML Operational Benchmarks

| Benchmark | Identity & License | Verified Scope | Why Secondary (Not Top-3 for Immediate EA-007E3) |
|---|---|---|---|
| **`AgentAbstain`** | `arXiv:2607.10059` (NeurIPS 2026 Oral), [`AntiQuality/agentabstain`](https://github.com/AntiQuality/agentabstain), **MIT License** | Evaluates when tool-using LLM agents should **abstain** under incomplete/ambiguous tool observations across multi-step trajectories. | High API/LLM inference cost if run live; best used as an **offline trajectory-logit/abstention dataset** or post-ICML operational transfer target once tabular/simulator benchmarks confirm core methods. |
| **`ControlArena`** | UK AISI, [`UKGovernmentBEIS/control-arena`](https://github.com/UKGovernmentBEIS/control-arena), **MIT License** | End-to-end AI Control monitor/deferral harness (`untrusted` vs. `trusted` models, sabotage tasks, audit budgets). | Heavy multi-agent LLM orchestration overhead and confounders from prompt engineering; valuable as a **downstream AI-safety validation target** after ICML 2027, NOT for clean mathematical isolation of modular inference or $M$-open falsification in EA-007E3. |

---

## 2. Five-Task Feasibility & Scientific-Value Ranking for Codex EA-007E3 (Sec. 9.6)

| Rank | Benchmark Task | Track / Study Target | Original vs. Extension? | Compute & Dependency Cost | Scientific Payoff for ICML 2027 | Go / No-Go Verdict |
|---:|---|---|---|---|---|---|
| **1** | **`TestBED` (`location_finding` + `linear_regression` or `pharmacokinetic`) with ARED (`A0`–`A4`) + $M$-open sensor shift** | EA-007E3 (Competitive Investigation vs. ARED / Action-BED / DAD) | Original `TestBED` baselines + explicitly labeled $Q$ / $q^\dagger \notin Q$ sensor-ambiguity extension. | **Very low** (`torch + numpy`, Apache-2.0, CPU/single-GPU fast). | **HIGHEST:** Directly neutralizes ICML Reviewer Objection #1 (*"Compare fairly against ARED & Action-BED on their own home benchmark!"*). | **TOP PRIORITY (GO)** |
| **2** | **`AFABench` tabular suite (`CUBE-NM`, `CKD`, `ACTG175`) — clean + sensor-corrupted extension** | EA-007E3 (Competitive Active Acquisition + Stopping vs. `DIME`, `EDDI`, `AACO`, `JAFA`) | Original `AFABench` + explicitly labeled corrupted-channel / calibration-probe extension. | **Low–Moderate** (tabular subsets fast on CPU once stripped of `cupy`/image deps; MIT). | **VERY HIGH:** Directly neutralizes *"Only tested on synthetic EPISTEMIC toys — compare against established AFA benchmarks with real `STOP` actions!"* | **STRONG PRIORITY (GO)** |
| **3** | **`google-research/ljer` (`VerifyBench` 250 items × 52,500 ratings, `m1`–`m5` Stan baselines)** | EA-007E1 (Independent External Measurement Validation) | **100% Original** (zero synthetic modification needed! Includes natural 3-arm shift & 5.8% missingness!). | **Minimal** (bundled CSVs, Apache-2.0, CPU-only, minutes to run). | **VERY HIGH:** Directly tests whether Beta-Binomial overdispersion (`m3`–`m5`) / SMI / stacking rescues structured latent modeling on **untruncated** real judge data! (Strict caveat: $N_{\text{items}}=250$!) | **TOP PRIORITY FOR E1 (GO)** |
| **4** | **`SchwinnL/LLMJudgeReliability` (`a_coinflip_judge_data.csv` + `JudgeStressTest.csv` cross-shift)** | EA-007E1 (Forensic EA-007D4 Resolution + Shifted-Sensor Stress Test) | **100% Original** CSVs (evaluating BOTH `H >= 0.50` & `H >= 0.75` + `CoinFlip -> JST` distribution shift!). | **Minimal** (bundled CSVs, MIT, CPU-only, seconds–minutes). | **HIGH:** Resolves EA-007D4's `.4023` failure mechanisms AND tests whether protected modular inference beats discriminative ridge when judge laws collapse on `JST`! | **TOP PRIORITY FOR E1 (GO)** |
| **5** | **`Mouselab-MDP` (exact DP ground-truth metareasoning + rival-sensor extension)** | EA-007E2 / E3 (Exact Oracle Verification of Sequential Criticism & Stopping) | Original `Mouselab-MDP` + explicitly labeled rival-sensor / $M$-open extension. | **Minimal** (pure Python/NumPy, MIT, exact DP in seconds). | **MODERATE–HIGH:** Provides an exact, zero-approximation-noise oracle benchmark separating algorithmic gain from neural optimization variance. | **OPTIONAL / CLEAN ORACLE (GO IF TIME PERMITS)** |
