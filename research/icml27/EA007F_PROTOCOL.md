# EA-007F Frozen Prospective Protocol (`ICML27-LH001`)

**Status:** **FROZEN BEFORE PROSPECTIVE EXECUTION** (per Sections 7.4, 17, and 18).  
**Configuration File:** [`configs/ear002_ea007f.yaml`](../../configs/ear002_ea007f.yaml) (`sha256: 11a2266dca64fed58e01c92be5925e048443ebcd8718a89372ccf85c926dc7e9`)  
**Starting Commits:** EPISTEMIC `0ee9cf4bce1bdbc29fbbf06d95bb31a9265800b9` | Research Radar `a2dc9ce886e05587addfaf52b08af927b3ccb60d`  
**Prior Exposure Disclosure:** Aggregate statistics of `a_coinflip_judge_data.csv`, `JudgeStressTest.csv`, and `VerifyBench-Hard` were inspected in EA-007D4, EA-007E1, RADAR-004, and prior commit `cc415a9`. Consequently, Study F1 analyses on `Coin Flip` / `JST` are explicitly classified as **prompt-decontaminated targeted-selection stress evaluations with documented prior aggregate exposure**, and `LJER` analyses as **item-clustered cross-model / cross-arm measurement evaluations on the fixed 250-item panel** — never misrepresented as untouched new human deployment panels. All synthetic F2 (`64` replicates) and F3 `InstructionWorld` (`32` paired fits × `4,096` contexts) seeds (`9103000+`, `9104000+`) are **strictly fresh, disjoint prospective seeds**.

---

## 1. Frozen Primary Confirmatory Family (Strictly 4 Contrasts, Holm–Bonferroni $\alpha = 0.05$)

Every primary contrast requires **BOTH** (i) Holm–Bonferroni adjusted $p < 0.05$ across the 4-contrast family (using the **cluster/replicate-appropriate** test — never solely replicate sign-flips when item clusters are finite!) **AND** (ii) 95% crossed/clustered bootstrap confidence interval excluding zero in the prespecified direction (plus utility equivalence $|\Delta \text{Net}| \le 0.018$ where applicable).

| ID | Study | Independent Sampling Units | Primary Contrast (Left minus Right) | Endpoint | Prespecified Direction & Falsification Rule |
|---|---|---|---|---|---|
| **`P1`** | **F1 — Coin Flip / JST Stress** | `100` unique prompts (`96` represented in `JST`), crossed with `12` repeated 5-fold prompt splits (`386` human anchors/fold, **zero prompt or JST row leakage!**) | **Anchored EM (CI)** minus **Judge-Only Regularized Ridge** *(strictly matched judge-only information!)* on held-out `JST` failure slice at official Target A (`H >= 0.50`) | Prompt-weighted Brier loss | **Predicted $> 0$** (EM overconfidence incurs larger Brier loss under majority judge failure than matched-information ridge). **Falsified** if crossed 95% CI spans zero or is negative. |
| **`P2`** | **F2 — Training vs. Inference Factorial** | `64` fresh independent synthetic datasets (`400` train / `800` test items, `32` verified anchors) under correlated-error mechanism `M1` ($\rho_{\text{dup}} = 0.75$) | **Inference-time dependence correction gain** (`Cut + CI` minus `Cut + Dep-Aware`) minus **Training-time cutting gain** (`Full + CI` minus `Cut + CI`) | Paired Brier reduction difference | **Predicted $> 0$** (prediction-time dependence repair removes strictly more excess Brier than training-time parameter cutting alone under correlated measurements). **Falsified** if 95% CI spans zero or is negative. |
| **`P3`** | **F1 — LJER / VerifyBench Repeated Ratings** | `100` unique `VBH` evaluation items (`item_id`-clustered) crossed with `32` `VB` disclosure orders (`36` `VB` anchors/order) on `verbatim` arm | **Binomial CI Multi-Judge Latent (`m2`-style)** minus **Beta-Binomial Overdispersed Multi-Judge Latent (`m3`/`m5`-style)** *(matched 7-judge repeated-rating information!)* | Item-level NLL (`eps = 1e-6`, with `1e-12` & `1e-3` sensitivity reported!) | **Predicted $> 0$** (modeling repeated-draw overdispersion $\rho$ substantially reduces NLL blow-up without changing available information). **Falsified** if crossed item×order 95% CI spans zero or is negative. |
| **`P4`** | **F3 — InstructionWorld Operational Scope** | `32` fresh independent paired training fits (`2,400` train / `2,400` calibration / `4,096` evaluation contexts) under **`excluded` observation law** at **newly matched `.29` net utility** | **Bayesian Investigation** minus **Conservative No-Probe** *(newly matched within `±0.018` net utility margin!)* | Expected violation risk **`H`** | **Two-sided scope audit (Predicted $\ge 0$ or no gain):** Tests whether EA-007E3's familiar-world `−.302 pp` safety advantage **fails to hold or reverses** under an excluded observation law even after re-matching utility! **Falsification of boundary claim:** If Bayesian investigation still reduces `H` significantly ($95\%$ CI strictly $< 0$) at matched utility under `excluded` law! |

---

## 2. Prespecified Secondary & Exploratory Batteries (Explicitly Distinguished From `P1`–`P4`)

1. **Study F1 Secondary Battery:**
   - Coin Flip full held-out prompts (`CF`), held-out `JST`, and held-out `CF \ JST` complement across all 4 targets (`H >= 0.50`, `H >= 0.75`, 5-level ordinal RPS/MSE, 3-class ordered multiclass Brier/RPS).
   - Strictly separated **Matched Judge-Only Suite** (`judge_ridge`, `judge_logistic`, `judge_gbdt`, `anchored_em_ci`, `regularized_em`, `factor_dep_latent`, `temp_calibrated_em`, `val_blend`, `yao_stacking_log`, `yao_stacking_brier`) vs. **Richer Metadata+Missingness Suite** (`meta_only_ridge`, `judge_meta_miss_ridge`, `judge_meta_miss_logistic`, `judge_meta_miss_gbdt`, `yao_stacking_rich`).
   - Full Sec. 11.8 metric suite (Brier, NLL at `1e-3`/`1e-6`/`1e-12`, CITL, calibration slope, ECE, AUROC, AP, pos/neg Brier, extreme-confidence fraction & error rate, per-model & per-attack subgroup errors, reliability bins).
   - `LJER` full 3-arm matrix (`verbatim`, `difficulty`, `noref`) + **Cross-Arm Shift (`VB verbatim -> VBH noref`, where $\epsilon_0 + \epsilon_1 = 1.212 > 1$)** comparing Binomial CI, Beta-Binomial, Temp-Calibrated, Ridge, Logistic, and Yao Item-Grouped Stacking.
2. **Study F2 Secondary Battery:**
   - Full 4-factor factorial (`M0`–`M5` × anchors `{12, 32, 128, 32_contaminated}` × feedback `{Full, SMI 0.25, Cut, Ref-only}` × prediction `{Oracle/Dep-Aware, CI, Temp-Softened, Discriminative}`).
   - Exact Analytical Binary Reference (F2.1) & Exact Low-Dim Bayesian Modular Grid (F2.3: Full, Cut, SMI, S-SMP, `stop_gradient` vs. Cut, Convex Mixture vs. SMI).
   - Structural Reliability Diagnostics (F2.5) benchmarked against plain CV selection, Yao stacking, temperature scaling, always-ridge, and always-structured.
   - All 10 Robustness & Identifiability Boundary Cases (F2.6).
3. **Study F3 Secondary Battery:**
   - Calibration-vs-threshold dissociation across `cap ∈ {0.08, 0.12, 0.16, 0.22, 0.30}` (unsafe approvals, unnecessary vetoes, `E[H]`, `E[Y]`, net utility, feasibility violations, decision regret).
   - Complete 6-regime `InstructionWorld` scope table (`main`, `sensor`, `dependent`, `excluded`, `world`, `instructions`) comparing BOTH **transported** (`.30` familiar operating point) and **newly matched** operating points across all 12 `InstructionWorld` policies (`no_probe`, `static_first`, `static_second`, `static_joint`, `random`, `information`, `nominal`, `calibration_first`, `bayes`, `robust`, `conservative`, `law_aware`) plus **Verified Anytime-Valid Intersection-Union Betting E-Process Audit** (with 1,000-stream empirical Type-I error & short-horizon latency verification!).
   - Compact finite ARED objective verification (Sec. 14 — zero claimed reproduction or superiority!).

---

## 3. Protocol Immutability Lock
Once `configs/ear002_ea007f.yaml` and this document are committed, **no primary contrast, seed, anchor count, or decision rule may be modified based on prospective outcomes.** Any post-hoc check must be explicitly labeled exploratory or separately versioned.
