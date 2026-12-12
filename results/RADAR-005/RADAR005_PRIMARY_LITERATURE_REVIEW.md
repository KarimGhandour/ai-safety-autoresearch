# RADAR-005 Primary Literature Review: Measurement Misspecification, Modularity, Beta-Binomial Judgments, Stacking & Decision Reliability

**Campaign:** `RADAR-005` (`ICML27-LH001` Independent Scientific Review)  
**Scope:** Primary-source positioning of Astra's (`cc415a9d`) and Neon's (`research/icml27-neon-validation` @ `73e2859`) EA-007F findings against the closest statistical, biostatistical, econometric, and machine-learning literatures, preventing novelty overclaiming and grounding every theoretical claim.

---

## 1. Misspecified Measurement Likelihoods & Correlated Latent Class Models

| Primary Work | Core Result / Theorem | Direct Bearing on EA-007F & ICML Manuscript |
|---|---|---|
| **Dawid & Skene (1979)**, *Applied Statistics* 28(1):20–28 | Introduces the canonical conditional-independence (CI) EM latent class model for observer error rates without a gold standard. | Direct ancestor of `ea007d_external.latent` tested by both Astra and Neon; its CI assumption is the exact mechanism behind the `0.893` stress-set collapse. |
| **Qu, Tan & Kutner (1996)**, *Biometrics* 52(3):797–810 | Introduces Gaussian random-effects latent class models (`LCA-RE`) to capture within-class conditional dependence across multiple diagnostic tests. | Establishes 30-year biostatistical precedence for correlated-rater overconfidence; demonstrates that our novelty is NOT discovering conditional dependence in latent class models, but quantifying its learning-vs-prediction and operational safety consequences. |
| **Dendukuri & Joseph (2001)**, *Biometrics* 57(1):158–167; **Dendukuri et al. (2026)**, `arXiv:2607.14473` | Bayesian conditional-dependence modeling (`2001`) and **measurand-aware latent class models** (`2026`), separating correlated error on a shared measurand from distinct latent constructs (measurands). | Directly anchors EA-007F's distinction between Mechanism `M1` (correlated errors on identical $Y$) and Mechanism `M4` (misaligned measurand $M \neq Y$), and prevents conflating judge correlation with rubric mismatch (`H >= 0.50` vs. `H >= 0.75`). |
| **Albert & Dodd (2004)**, *Biometrics* 60(2):427–435 | **Cautionary Robustness Theorem:** Proves asymptotically and empirically that when conditional dependence is misspecified, sensitivity/specificity/prevalence estimates are biased, and **with small numbers of tests, observed-data likelihood comparisons and goodness-of-fit diagnostics cannot distinguish rival dependence structures!** | **CRITICAL NOVELTY & CRITICISM CHECK:** Directly anticipates EA-007E1's likelihood-vs-Brier divergence (`-19,421 -> -18,787` vs. `0.305 -> 0.374`) AND Neon's `P2` falsification (misspecified Gaussian covariance on binary sensors hurt at `n=32`!). The ICML manuscript MUST cite Albert & Dodd (2004) prominently. |
| **Schwinn, Ladenburger, Beyer, ..., Günnemann (2026)**, `arXiv:2603.06594v2` (*A Coin Flip for Safety*) | Releases `6,642` human-verified safety annotations across 4 models × 5 attacks × 6 judges plus `ReliableBench` and `JudgeStressTest` (`971` rows). | Primary source of F1-CoinFlip/JST. Both Astra and Neon independently verified `971/971` exact row containment of `JudgeStressTest` inside `a_coinflip_judge_data.csv` selected strictly by $\ge 3/5$ judge failure. |
| **Nine Judges, Two Effective Votes (2026)**, `arXiv:2605.29800` | Quantifies effective independent judge count $J_{\text{eff}} = J / (1 + (J-1)\bar{\rho})$ (Kish 1965 design effect) across multi-LLM evaluation panels. | Directly motivates Neon's 1-DOF `cut+temp_soft` attenuation ($\tau = 1/(1+(d-1)\hat{\rho})$, `#1` overall `0.1457` on F2 `M0`–`M5`) and Astra's cross-judge averaging (`beta2avg`, `÷7`, cutting `LJER` NLL `1.292 -> 0.439`)! |

---

## 2. Beta-Binomial Repeated-Rating Latent Class Models (`LJER`)

| Primary Work | Core Result / Theorem | Direct Bearing on EA-007F |
|---|---|---|
| **Zhang & Martinez (2026, Google)**, `arXiv:2510.23874v5` (*Quantifying and Correcting Measurement Error in LLM-Generated Classifications: A Beta-Binomial Latent Class Model for Correlated Repeated Judgments*, `github.com/google-research/ljer`) | Collects `52,500` repeated LLM judgments (`150` `VB` + `100` `VBH`, `7` judges × `10` rounds × `3` arms). Proves: (1) intra-class correlations lie in `[0.50, 0.93]` ($N_{\text{eff}} \in [1.07, 1.81]$ out of `10`); (2) Binomial 95% credible intervals cover true false-acceptance rate in **`0 / 42` settings** (`12×` too narrow) and underestimate total error in `42 / 42`; (3) Beta-Binomial is identifiable for $N \ge 5$ (fails at $\rho=1$) and raises coverage to `0.90`; (4) **Recovery is governed almost monotonically by Youden's $J = 1 - (\epsilon_0 + \epsilon_1)$ (Spearman `0.96`), and when $J$ is small, labeled anchors improve prevalence estimation but NOT individual item classification!** | **EXACT THEORETICAL EXPLANATION OF BOTH AGENTS' `LJER` FINDINGS:** (i) Validates `P3` (`+0.2796` NLL gain) and Astra's sequential Pólya check (`13.97 -> 2.58` unaveraged, `0.439` averaged); (ii) directly explains WHY both agents found `AUROC ≈ 0.30–0.33` for ALL models on `VBH noref` (where $\epsilon_0 + \epsilon_1 = 1.212 \implies$ **Youden's $J = -0.212 < 0$!**); (iii) explains why `LJER`'s single-judge Beta-Binomial still needed cross-judge averaging (Astra `÷7`: `0.439`) or discriminative logistic (`0.353`–`0.367`) when combining `7` correlated judges! |

---

## 3. Bayesian Modular Inference & Cutting Feedback

| Primary Work | Core Result / Theorem | Direct Bearing on EA-007F |
|---|---|---|
| **Plummer (2015)**, *Statistics and Computing* 25:37–43 | Formalizes the Bayesian cut distribution $\pi_{\text{cut}}(\theta_1, \theta_2) = \pi_1(\theta_1 \mid z_1)\,\pi_2(\theta_2 \mid \theta_1, z_2)$, showing naive Gibbs / plug-in approximations fail to sample exact cut posteriors. | Directly supports Neon's F2.3 exact quadrature proof that neural `stop_gradient` MAP plug-in underestimates $\mathrm{SD}(\theta_2)$ by `2.36×` (`TV = 0.1449`). |
| **Carmona & Nicholls (2020)**, *AISTATS*, `arXiv:2003.06804` | Introduces Semi-Modular Inference $\text{SMI}(\gamma)$, continuously tempering auxiliary feedback via power $\gamma \in [0, 1]$ on $p(z_2 \mid \theta_1, \theta_2)^\gamma$. | Grounds Neon's exact proof that a convex predictive blend $0.5\,\text{Cut} + 0.5\,\text{Full}$ is NOT equivalent to $\text{SMI}(0.5)$ (`TV = 0.5737`). |
| **Nott, Drovandi & Frazier (2023)**, `arXiv:2305.08429` | Comprehensive review of Bayesian inference under misspecified generative models (restricted likelihoods, modular inference, reference-model projection). | Frames our modular-safety taxonomy: cutting feedback protects **training parameters** $\theta_1$, **not** prediction-time likelihood misspecification when scoring new $S^{\text{new}}$! |
| **Frazier & Nott (2023)**, `arXiv:2301.10911v3` | Proves Lemma 1 (unlabeled auxiliary likelihood overwhelms scarce anchors as $n_2/n_1 \to \infty$), Lemma 2 (bias–variance trade-off under local shift), and Theorems 1–2 (**Stein-like Semi-Modular Posterior S-SMP** dominates both pure Cut and pure Full asymptotically via discrepancy-gated shrinkage $\widehat{\omega}_+$). | Directly explains Neon's F2.3 S-SMP collapse ($z^2 = 25.01 \implies \omega_{\text{full}} = 0.040$) AND why Neon's `factor_dep_smi` (`+0.20` unlabeled EM weight) worsened `factor_dep_cut` on `Coin Flip` (`0.2315 -> 0.3129` Brier; `0.5542 -> 0.6801` on `JST`)! |

---

## 4. Predictive Stacking & Design-Based Robust Alternatives

| Primary Work | Core Result / Theorem | Direct Bearing on EA-007F |
|---|---|---|
| **Yao, Vehtari, Simpson & Gelman (2018)**, *Bayesian Analysis* 13(3):917–1003, `arXiv:1704.02030` | Proves standard BMA concentrates on the single KL-closest model even in $\mathcal{M}$-open settings, whereas LOO-CV predictive stacking over proper scoring rules asymptotically achieves the optimal convex combination of predictive distributions. | Confirmed in BOTH implementations: Neon's judge-only Yao stacking achieves best `Full CF` Brier (`0.1931`) / NLL (`0.5787`) and `#2` overall on F2 `M0`–`M5` (`0.1483`, beating always-discriminative `0.1572` and always-CI `0.2194`); Astra's `stack` achieves `0.0712` on `other0.5` — **but** both agents also show stacking cannot rescue out-of-support `JST` (`0.478` Neon / `0.707` Astra) or inverted `VBH noref` (`2.98` NLL)! |
| **Angelopoulos et al. (2023)** (*Science*, PPI); **Egami et al. (2023)** (DSL); **Noisy but Valid (2026)**, `arXiv:2601.20913` | Design-based / prediction-powered estimators achieve distribution-free valid **population** inference from scarce probability-sampled gold labels plus arbitrary black-box surrogates, without specifying $P(S \mid Y)$. | Crucial scope boundary highlighted in RADAR-002 and Zhang & Martinez (2026): PPI/DSL solve **population mean/risk estimation**, NOT **instance-level conditional safety probability** $P(Y=1 \mid x, S)$ required for per-action veto decisions! |

---

## 5. Decision Reliability, Robust Experimental Design & Anytime-Valid Inference

| Primary Work | Core Result / Theorem | Direct Bearing on EA-007F |
|---|---|---|
| **Zhao, Kim, Sahoo, Ma & Ermon (2021)**, *NeurIPS* | Introduces Decision Calibration — proving that standard calibration / ranking does not guarantee Bayes-optimal threshold decisions across loss families without local decision-boundary validity. | Directly explains Neon's F3 threshold-dissociation result (identical `AUROC = 0.5869` and `+0.006` Brier shift yielding `13×`–`70×` increases in feasibility violation rates!). |
| **Kerrigan, Huang & Rainforth (2026)**, `arXiv:2612.11038` (*ARED*) | Proposes Action-Focused Robust Experimental Design minimizing worst-case / log-sum-exp action loss over a stipulated model ambiguity set $\mathcal{Q}$. | Closest contemporary competitor (audited in depth in RADAR-004). Neither Astra nor Neon reproduced published ARED; Neon's compact finite check only verifies Jensen downward bias of `M=2` MC LSE and $\mathcal{M}$-open vulnerability outside $\mathcal{Q}$. |
| **Ramdas, Grünwald, Vovk & Shafer (2023)**, *Statistical Science* 38(4):576–601, `arXiv:2210.01948`; **Berger (1982)**, *Technometrics* 24(4):295–300 | Establishes Safe Anytime-Valid Inference (SAVI) via nonnegative test supermartingales / Ville's inequality (`Ramdas et al.`) and zero-Bonferroni intersection-union tests (`Berger` Theorem 1). | Forms the exact theoretical foundation of Neon's finite-bank betting e-process (`Sec. 2` of `RADAR005_OPERATIONAL_AND_EPROCESS_AUDIT.md`), while also delimiting its exact failure boundaries under covariate-adaptive auditing and observational aliasing. |
