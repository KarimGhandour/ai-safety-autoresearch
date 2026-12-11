# RADAR-004 — Track C: Model Criticism, Scientific Falsification, and Active Fault Diagnosis

**Campaign:** RADAR-004  
**Central Question:** *Can an intelligence recognize that its model family is inadequate without already possessing the missing explanation — and when should it act on that inadequacy?*

**Primary Sources Inspected (Full Primary Text Verified):**
- Chau, Schrab, Gretton, Sejdinovic & Muandet (2025/2026), *Credal Two-Sample Tests of Epistemic Ignorance* (`arXiv:2410.12921`; `github.com/muandet-lab/Credal2STests`) — **Full paper inspected (Props. 1, 3, 4, Thm. 5)**
- Tzortzis & Polycarpou (2021), *Active Fault Diagnosis via Total Variation Distance* (`arXiv:2108.05091`) — **Full paper inspected (Theorem III.3)**
- Shekhar & Ramdas (2024, *IEEE Trans. Info. Theory*), *Nonparametric Two-Sample Testing by Betting* (`arXiv:2112.09162`) — **Full paper inspected**
- Podkopaev & Ramdas (2023), *Sequential Kernelized Independence Testing (SKIT)* (`arXiv:2302.03651`) — **Full paper inspected**
- Podkopaev & Ramdas (2023, NeurIPS), *Sequential Predictive Two-Sample and Independence Testing* (`arXiv:2305.00143`) — **Full paper inspected**
- Podkopaev & Ramdas (2022, NeurIPS), *Tracking the Risk of a Deployed Model and Detecting Harmful Distribution Shifts* (`arXiv:2209.04277`) — **Abstract & formulation inspected**
- Classical model-criticism & AFD references verified: Box (1980), Gelman & Shalizi (2013), Brynjarsdóttir & O'Hagan (2014), Scott et al. (2014), Raimondo et al. (2016), Heirung & Mesbah (2019).

---

## 1. Transfer Audit of Credal Two-Sample Tests (`arXiv:2410.12921`) (Sec. 8.1)

RADAR-003 promoted **Kernel Credal Discrepancy (KCD)** (`arXiv:2410.12921`) as a promising $M$-open model-family falsification alarm for EA-007E2. A rigorous primary-text audit reveals **three critical transfer limitations** that MUST constrain how KCD is used or interpreted.

### 1.1 Exact Formalism Verified from `2410.12921`

- **Canonical identity:** Siu Lun Chau, Antonin Schrab, Arthur Gretton, Dino Sejdinovic & Krikamol Muandet, *Credal Two-Sample Tests of Epistemic Ignorance* (`arXiv:2410.12921`; public code: `github.com/muandet-lab/Credal2STests`).
- **Mathematical objects:** Two finitely generated **credal sets** (closed convex hulls of extreme probability measures):
  $$\mathcal{C}_X = \operatorname{conv}\{P_{X,1}, \dots, P_{X,\ell}\}, \qquad \mathcal{C}_Y = \operatorname{conv}\{P_{Y,1}, \dots, P_{Y,r}\}.$$
- **Hypotheses (Proposition 1):** Using a characteristic bounded kernel $k$ (Definition 2, Sriperumbudur et al. 2010/2011), KCD tests three set-level null hypotheses:
  1. **Inclusion** $H_{0,\subseteq}: \mathcal{C}_X \subseteq \mathcal{C}_Y$ via $\operatorname{Inc}(\mathcal{C}_X, \mathcal{C}_Y) = \max_{P_X \in \mathcal{C}_X} \min_{P_Y \in \mathcal{C}_Y} \operatorname{MMD}^2(P_X, P_Y) = 0$;
  2. **Intersection** $H_{0,\cap}: \mathcal{C}_X \cap \mathcal{C}_Y \neq \emptyset$ via $\operatorname{Int}(\mathcal{C}_X, \mathcal{C}_Y) = \min_{P_X \in \mathcal{C}_X, P_Y \in \mathcal{C}_Y} \operatorname{MMD}^2(P_X, P_Y) = 0$;
  3. **Equality** $H_{0,=}: \mathcal{C}_X = \mathcal{C}_Y$.
- **Simplex quadratic reduction (Proposition 3):** For any $P_X \in \mathcal{C}_X, P_Y \in \mathcal{C}_Y$, $\operatorname{MMD}^2(P_X, P_Y) = L(\boldsymbol{\lambda}, \boldsymbol{\eta})$ is a convex-concave bilinear quadratic over simplices $\boldsymbol{\lambda} \in \Delta_\ell$, $\boldsymbol{\eta} \in \Delta_r$.
- **Testing & asymptotic validity (Proposition 4 & Theorem 5):** For point-in-credal inclusion ($\ell = 1$, testing whether empirical distribution $P_X$ lies inside $\mathcal{C}_Y = \operatorname{conv}\{q_1, \dots, q_r\}$), KCD splits samples into an **estimation split** of size $n_e$ (to estimate the projecting convex weights $\boldsymbol{\eta}^e \in \Delta_r$) and a **testing split** of size $n_t$ (to compute $\mathcal{L}_{n_t}(1, \boldsymbol{\eta}^e)$). **Theorem 5** proves:
  $$\big|n_t \mathcal{L}_{n_t}(1, \boldsymbol{\eta}^e) - n_t \mathcal{L}_{n_t}(1, \boldsymbol{\eta}_0)\big| = O\!\left(\sqrt{\frac{n_t}{n_e}}\right),$$
  requiring the **adaptive sample-splitting regime $n_t / n_e \to 0$** (the estimation split must dominate the test split!) plus fixed-sample i.i.d. data and Assumptions 1–4.

### 1.2 Three Severe Transfer Obstacles for EPISTEMIC

1. **The Convex-Hull Blind Spot (Verified Exact Mathematical Witness!):**
   - Suppose EPISTEMIC's discrete candidate model bank is $\mathcal{M} = \{q_1, q_2\}$ where $q_1 = (0.90, 0.05, 0.05)$ (normal sensor) and $q_2 = (0.05, 0.05, 0.90)$ (inverted sensor) over a 3-outcome observable space.
   - Suppose reality is a third **genuinely $M$-open** failure mode $q^\dagger = (0.475, 0.05, 0.475) = 0.5 q_1 + 0.5 q_2 \notin \{q_1, q_2\}$ (e.g., an unmodeled random-coin-flip sensor that breaks both $q_1$ and $q_2$!).
   - **Exact verification:** Because $q^\dagger \in \operatorname{conv}\{q_1, q_2\}$, with $\boldsymbol{\eta}_0 = (0.5, 0.5)$ we have:
     $$\operatorname{KCD}\big(q^\dagger,\, \operatorname{conv}\{q_1, q_2\}\big) = \min_{\boldsymbol{\eta} \in \Delta_2} \operatorname{MMD}^2\!\left(q^\dagger, \eta_1 q_1 + \eta_2 q_2\right) = 0 \quad \text{identically!}$$
   - **Consequence:** Even with $N \to \infty$ observations and any characteristic kernel $k$, **KCD Inclusion Testing has ZERO asymptotic statistical power** against $q^\dagger$! Rejecting $\mathcal{C}_Y$ proves $q^\dagger \notin \operatorname{conv}(\mathcal{M})$ (hence $q^\dagger \notin \mathcal{M}$), **but failing to reject $\mathcal{C}_Y$ does NOT prove $q^\dagger \in \mathcal{M}$** — it only shows $q^\dagger$ is consistent with *some convex mixture* of $\mathcal{M}$!
   - *Fix for discrete finite banks:* When $\mathcal{M} = \{q_1, \dots, q_K\}$ is a **small discrete set** (not a convex mixture family!), testing $H_0: \exists k \in \{1,\dots,K\},\; P = q_k$ via an **intersection-union test** (rejecting iff *every* single $q_k$ is individually rejected by a valid goodness-of-fit / 2ST test at level $\alpha$ — with NO multiplicity penalty required for intersection-union validity by Berger 1982!) **completely avoids the convex-hull blind spot**! KCD is only strictly necessary when the scientifically valid null *actually is* the convex hull $\operatorname{conv}(\mathcal{M})$ (e.g., unknown arbitrary prior mixtures over $Q$).
2. **Sample-Efficiency Penalty of $n_t / n_e \to 0$:** Under Theorem 5, allocating most observations to $n_e$ leaves a small $n_t$ test split, sacrificing finite-sample power precisely in scarce-audit safety settings!
3. **Failure Under Sequential / Adaptive Stopping:** Theorem 5 assumes a **single fixed sample size** of i.i.d. observations. Repeatedly calling KCD after each new observation — or after adaptively choosing which sensor to query next — destroys Type-I error control!

---

## 2. Five-Level Hierarchy: Detection Is NOT Identification (Sec. 8.2)

Conflating statistical alarms with scientific repair is one of the most frequent conceptual errors in epistemic safety. We formalize five strictly ordered scientific tasks and the exact impossibility barriers separating them:

| Level | Scientific Task | Formal Mathematical Question | Minimum Evidence Required | Irreducible Impossibility Barrier |
|---|---|---|---|---|
| **L1** | **Detect observable distribution shift** | Does deployed observable law $P_{\text{obs}}$ differ from historical reference $P_{\text{ref}}$? ($P_{\text{obs}} \neq P_{\text{ref}}$) | Unlabeled observable stream $y_1, y_2, \dots$ + reference sample. | **Interface blindness (EA-007B):** If reality shifts in a direction orthogonal to the observation channel ($\mathcal{O}(P') = \mathcal{O}(P)$), *no* test on observables can exceed Type-I error $\alpha$! |
| **L2** | **Detect candidate model-family inadequacy ($M$-open)** | Does $P_{\text{obs}}$ lie outside the observable pushforward set $\{\mathcal{O}(q) : q \in \mathcal{M}\}$? | Observable stream + forward simulators $\{\mathcal{O}(q) : q \in \mathcal{M}\}$. | **Pushforward & convex-hull equivalence:** (a) Any unmodeled $q^\dagger \notin \mathcal{M}$ whose observable pushforward matches some $q \in \mathcal{M}$ ($\mathcal{O}(q^\dagger) = \mathcal{O}(q)$) is **statistically indistinguishable** under that observation policy; (b) KCD further cannot separate $q^\dagger \in \operatorname{conv}(\mathcal{O}(\mathcal{M})) \setminus \mathcal{O}(\mathcal{M})$. |
| **L3** | **Isolate which model component is wrong** | Given rejection at L2, is the failure in the **world prior/dynamics** $p(\theta)$, the **observation law** $q(y \mid \theta, x)$, or the **reference construct / measurand**? | **Multiple distinct excitation inputs / calibration instruments / independent reference audits** (analytical redundancy in AFD!). | **Confounding / Brynjarsdóttir & O'Hagan (2014):** Without an anchored calibration instrument or separate excitation input, a shifted world prior $p'(\theta)$ and a shifted sensor bias $q'(y \mid \theta)$ produce identical marginal distributions $p(y)$ — **strictly non-identifiable from passive observations!** |
| **L4** | **Identify the actual replacement model $q^\dagger$** | Recover the true generative mechanism $q^\dagger$ outside $\mathcal{M}$. | Structural hypothesis expansion + targeted active falsification experiments + sufficient verified anchors. | **Underdetermination (Duhem–Quine / open hypothesis space):** A finite stream of rejections *never* uniquely specifies the replacement outside a structured hypothesis class; concentrated posteriors inside any wrong expanded bank $\mathcal{M}'$ remain overconfident! |
| **L5** | **Recover an appropriate consequential decision** | Choose action $a$ (or abstain / defer) meeting safety–utility requirements despite L2–L4 remaining unresolved. | Decision loss $\ell$, safety constraint $\epsilon$, cost of abstention/audit, and a valid conservative fallback or partial-identification set. | **Crucial asymmetry:** L5 **does NOT always require L4!** A system can trigger safe abstention/fallback directly from L2 (or partial-ID bounds) — *provided* a reliable fallback exists and false-alarm cost is controlled (Sec. 5 below!). |

---

## 3. Sequential and Adaptive Model Criticism & EA-007E2 Recommendation (Sec. 8.3)

### 3.1 Why Standard Fixed-Sample Critics Fail Under Adaptive Investigation

Standard KCD (`2410.12921`), batch MMD, and posterior predictive checks (PPCs) violate Type-I error guarantees under five realistic EPISTEMIC conditions:
1. **Optional stopping / continuous monitoring:** Peeking at p-values after every step $t = 1, 2, \dots$ inflates false-alarm rate toward $1$ under $H_0$.
2. **Adaptive instrument selection:** Choosing $x_t$ as a function of past outcomes $h_{t-1}$ breaks i.i.d. exchangeability of $(y_1, \dots, y_t)$.
3. **Feedback from alarms into sampling:** Changing the sampling policy after a near-alarm creates post-selection bias.
4. **Model expansion after rejection:** Testing an expanded bank $\mathcal{M}'$ constructed using the same data that rejected $\mathcal{M}$ is classic double-dipping (selective inference).
5. **Calibration data reuse:** Reusing the same finite reference sample repeatedly across sequential batches introduces cross-time correlation.

### 3.2 Anytime-Valid Testing by Betting (Verified Primary Sources)

Modern anytime-valid statistics (`Shafer 2021`; `Ramdas et al. 2023`) solves sequential monitoring rigorously via **non-negative supermartingales / e-processes** $(W_t)_{t \ge 0}$ with $W_0 = 1$ and $\mathbb{E}_{H_0}[W_t \mid \mathcal{F}_{t-1}] \le W_{t-1}$, guaranteeing by **Ville's inequality**:
$$\mathbb{P}_{H_0}\!\left(\exists\, t \ge 1 : W_t \ge \frac{1}{\alpha}\right) \le \alpha$$
uniformly across **arbitrary data-dependent stopping times $\tau$**!

- **Shekhar & Ramdas (`arXiv:2112.09162`, *IEEE Trans. Info. Theory* 2024):** *Nonparametric Two-Sample Testing by Betting* — constructs sequential kernel/witness betting e-processes with anytime-valid Type-I control and asymptotic consistency under fixed alternatives (also handles paired/streaming observations without fixed sample splitting!).
- **Podkopaev & Ramdas (`arXiv:2302.03651`, SKIT):** Extends betting e-processes to sequential kernelized independence testing (directly applicable to testing whether judge errors remain conditionally independent or whether sensor residuals correlate with metadata!).
- **Podkopaev & Ramdas (`arXiv:2305.00143`, NeurIPS 2023):** *Sequential Predictive Two-Sample and Independence Testing* — replaces hand-picked kernels with **sequentially updated classifiers/predictors** $g_t$ that bet on distinguishing empirical streams from model-simulated streams; **proven valid even under non-i.i.d. distribution drift** (Appendix C)!
- **Podkopaev & Ramdas (`arXiv:2209.04277`, NeurIPS 2022):** Directly tracks deployed **task risk** (not just covariate/distribution shift!) via anytime-valid confidence sequences, raising an alarm **only when risk degrades by a user-specified tolerance $\epsilon_{\text{tol}}$** — directly linking sequential model criticism to **decision adequacy** (Sec. 5)!

### 3.3 Practical Four-Level Testing Hierarchy (With Explicit Recommendation for EA-007E2)

| Level | Testing Design | Statistical Validity Guarantee | Operational Strength & Limitation | Appropriate Role in EA-007E2 |
|---|---|---|---|---|
| **Level 1** | **Fixed-horizon independent diagnostic panel** (fresh held-out calibration/diagnostic batch of fixed size $N$, single test per model $q_k$ via intersection-union GOF/MMD/chi-square or KCD when convex null is desired). | **Exact / asymptotic fixed-sample Type-I control** at $\alpha$ with zero optional-stopping inflation. | Cleanest, highest statistical power per fixed sample; does *not* support adaptive stopping during a single episode. | **PRIMARY RECOMMENDED LEVEL FOR EA-007E2 CONFIRMATION!** Use Level 1 as the frozen primary diagnostic evaluation for finite model banks (using intersection-union exact/predictive GOF to avoid KCD's convex-hull blind spot, plus KCD strictly as a comparator for convex-hull nulls!). |
| **Level 2** | **Prespecified sequential schedule with multiplicity control** (e.g., $\alpha$-spending / Pocock / O'Brien–Fleming / Bonferroni across $K_{\text{check}}$ fixed checkpoints $t_1 < \dots < t_K$). | Valid across the prespecified $K_{\text{check}}$ checkpoints (if data are independent across increments). | Simple to implement; fails if peeking happens outside prespecified times or if actions adaptively alter future observation laws without conditional conditioning. | Useful secondary schedule when audit checkpoints are fixed in advance (e.g., at $n \in \{32, 64, 128\}$ audits). |
| **Level 3** | **Anytime-valid adaptive e-process / betting test** (`Shekhar & Ramdas 2112.09162`; `Podkopaev & Ramdas 2305.00143` / `2209.04277`), where conditional on the adaptively chosen action $x_t$ and model $q_k$, the bet $f_t(y_t \mid x_t, h_{t-1})$ satisfies $\mathbb{E}_{q_k}[f_t(Y_t \mid x_t, h_{t-1}) \mid h_{t-1}, x_t] = 0$! | **Valid under arbitrary adaptive instrument selection $x_t = \pi(h_{t-1})$ and arbitrary optional stopping $\tau$!** (Because conditional mean-zero w.r.t. $q_k(\cdot \mid x_t)$ forms a true test martingale even when $x_t$ is adaptive!) | Slightly lower fixed-horizon power than Level 1 (cost of anytime validity), but **the ONLY mathematically sound sequential critic for an adaptive EPISTEMIC controller**! | **RECOMMENDED SECONDARY / SEQUENTIAL TRACK FOR EA-007E2!** Notice the beauty of the intersection-union e-process: maintain one test martingale $W_t^{(k)}$ per candidate model $q_k \in \mathcal{M}$; reject the entire bank $\mathcal{M}$ at the first time $\tau$ where $\min_{k \in \{1,\dots,K\}} W_\tau^{(k)} \ge 1/\alpha$! (Valid by Ville's inequality + intersection-union, zero convex-hull blind spot, zero optional-stopping inflation!) |
| **Level 4** | **Exploratory monitoring without formal guarantee** (unadjusted running KL / log-likelihood ratio / PPC / KCD plotted across steps). | **None** (Type-I error uncontrolled). | Useful solely for offline error analysis and visualization. | **Explicitly labeled exploratory only** — NEVER reported as a validated statistical alarm! |

---

## 4. Active Fault Diagnosis (`arXiv:2108.05091`) and Classical Baselines (Sec. 8.4)

RADAR-003 highlighted **Tzortzis & Polycarpou (`arXiv:2108.05091`)** (*Active Fault Diagnosis via Total Variation Distance*) as a mathematical bridge to active observation-law calibration. Full primary-text inspection clarifies its exact scope and surfaces stronger classical AFD baselines:

### 4.1 Exact Audit of `arXiv:2108.05091` (Theorem III.3)

| Aspect | Exact Primary-Text Verification (`2108.05091`) | Transfer Implication for EPISTEMIC |
|---|---|---|
| **Exact Theorem III.3** | For $n_f + 1$ candidate linear-Gaussian fault models producing normal output PDFs $\tilde{f}^{[i]}(y \mid \tilde{\mu}_i, \tilde{\sigma}_i)$, $i \in \{0, \dots, n_f\}$, **Theorem III.3 derives an UPPER BOUND on the multi-model common overlap area** in terms of pairwise total-variation distances $\sum_{i<j} (1 - \mathrm{TV}(\tilde{f}^{[i]}, \tilde{f}^{[j]}))$ (or complementary TV sum), which is then minimized over excitation inputs $u$ in Problem III.1. | **It is an UPPER BOUND surrogate, NOT an exact Bayes-optimal policy!** Minimizing an upper bound on overlap does not guarantee minimum downstream decision loss or safety-constrained optimality. |
| **Assumed model family & faults** | Finite known bank of $n_f + 1$ discrete **linear-Gaussian** models ($M$-closed w.r.t. fault bank). | Directly comparable to finite-bank D1 (`q_norm` vs. `q_flip`), **but does NOT handle $M$-open unknown faults** or discrete/non-Gaussian judge scores without replacing Gaussian TV with discrete TV / Hellinger / Chernoff distance! |
| **Excitation inputs & safety** | Continuous control excitation inputs $u$ subject to amplitude/energy bounds; no explicit hard probabilistic safety-violation constraint on downstream consequences during diagnosis. | Classical AFD separates excitation inputs (pure diagnosis) from control — **precisely analogous to EPISTEMIC's `CALIBRATE` action**, whereas **dual control** (Feldbaum 1960; Heirung & Mesbah 2019) couples probing risk with operational safety! |

### 4.2 Strong Simple Classical AFD Baselines (Against Neural Investigation Controllers!)

Before claiming any need for a complex learned neural epistemic controller on sensor-fault isolation, EPISTEMIC MUST benchmark against four mature, transparent classical AFD / control baselines:
1. **Analytical Redundancy / Residual Thresholding (Chow & Willsky 1984; Gertler 1998):** Check consistency equations among redundant sensors/judges directly (e.g., inter-judge disagreement residual $r_t = s_{j_1}(x_t) - \hat{g}_{j_1, j_2}(s_{j_2}(x_t))$); zero neural training.
2. **Discrete Total-Variation / Chernoff-Information Single-Step Excitation (Classical Sequential Hypothesis Testing — Chernoff 1959; `2108.05091`):** Select calibration input $x_t$ maximizing $\min_{k \neq k'} D_{\text{Chernoff}}(q_k(\cdot \mid x) \,\|\, q_{k'}(\cdot \mid x))$ or $\min_{k \neq k'} \mathrm{TV}(q_k(\cdot \mid x), q_{k'}(\cdot \mid x))$ — asymptotically optimal exponent for separating finite rival sensor laws!
3. **Set-Membership Active Fault Diagnosis (Scott et al. 2014; Raimondo et al. 2016):** For bounded-noise / interval models, choose an excitation input whose reachable output sets for distinct fault modes are **strictly disjoint** — guaranteeing **finite-time exact fault isolation** when feasible, and immediately signaling **non-identifiability** when no separating input exists!
4. **Sequential Probability Ratio / Generalized Likelihood Ratio (SPRT / GLRT) + Safe Fallback:** Track exact log-likelihood ratios across known candidate sensor laws *plus* a single omnibus $\chi^2$/e-process residual alarm; switch to conservative fallback the instant either a fault is isolated or the omnibus e-process breaches $1/\alpha$.

---

## 5. Model Adequacy Versus Decision Adequacy (Sec. 8.5)

**Core Question:** *When should a decision-maker respond to model inadequacy, rather than merely detect it?*

Two opposite pathologies occur when statistical model criticism is decoupled from decision consequences:
- **Pathology A (Statistically Inadequate, Decision-Adequate — Over-Abstention):** With large $N$, a high-power MMD/KCD/chi-square critic rejects $H_0$ over a tiny nuisance mismatch (e.g., $\Delta p = 0.01$ far from the safety threshold $\tau = 0.50$). Triggering conservative abstention wastes massive operational utility with **zero safety benefit**!
- **Pathology B (Statistically Hard to Reject on Average, Decision-Catastrophic — Boundary Blindness):** A model achieves excellent average Brier/NLL across 98% of safe inputs while systematically mispredicting the 2% tail near the safety-veto boundary — passing omnibus goodness-of-fit tests while causing severe operational violations!

### Connecting to Restricted Statistical Deficiency & Cost-Aware Alarm Gating

Let $\mathcal{D} = \{(\mathcal{A}, \ell_\omega)\}_{\omega \in \Omega}$ be the relevant class of downstream safety decisions, and let $a_{\text{safe}}$ denote an available conservative fallback (veto / defer / human review) incurring operational cost $c_{\text{fb}} > 0$.
1. **Restricted Le Cam Deficiency ($\delta_{\mathcal{D}}$):** Measure misspecification not in global TV/MMD, but via **decision-relevant risk divergence** (`Podkopaev & Ramdas 2209.04277`):
   $$\Delta_{\mathcal{D}}(P, \hat{P}) = \sup_{\omega \in \Omega} \Big\{ \mathbb{E}_P\big[\ell_\omega(a_{\hat{P}}^\star, Y)\big] - \mathbb{E}_P\big[\ell_\omega(a_P^\star, Y)\big] \Big\}.$$
2. **Decision-Adequacy Trigger Rule:** Responding to a statistical alarm by switching to fallback $a_{\text{safe}}$ (or paying audit cost $c_{\text{aud}}$) is justified **only when the worst-case decision regret compatible with the diagnostic evidence exceeds the intervention/fallback cost**:
   $$\text{Trigger fallback/audit} \iff \text{Diagnostic rejects } \mathcal{M} \text{ (or partial-ID regret upper bound } \overline{R}(\mathcal{I}_t) > c_{\text{fb}} \text{)} \;\land\; \text{fallback } a_{\text{safe}} \text{ is strictly safer than acting under } \hat{P}.$$
3. **Operational Takeaway for EPISTEMIC:** Any model-criticism alarm in EA-007E2 should be evaluated **jointly** on (i) statistical detection power and false-alarm rate under $H_0$ *and* (ii) **matched-utility safety–utility Pareto impact** when coupled to fallback — preventing the trap of celebrating a high-power statistical alarm that destroys operational utility through unnecessary abstention!
