# RADAR-004 — Theoretical Self-Correction, Withdrawal, and Conceptual Audit

**Campaign:** RADAR-004 (Sections 10.1–10.4 & Section 11)  
**Policy:** Historical RADAR-001, RADAR-002, and RADAR-003 artifacts are **preserved untouched**. Every overstatement, mathematical imprecision, empirical misreading, or bibliographic attribution error discovered during RADAR-004's adversarial review is documented explicitly below (and mirrored in `results/RADAR-004/theoretical_corrections.jsonl`) with its original claim, corrected interpretation, exact reason, and primary source.

---

## Summary Table of All 9 Formal Corrections & Refinements (`TC-001`–`TC-009`)

| Correction ID | Affected RADAR-003 Claim / Artifact | Action Taken | Severity | Verified Primary Proof / Source |
|---|---|---|---|---|
| **`TC-001`** | CE-1 (`RADAR003_THEORETICAL_AUDIT.md`): *"Non-rectangular ambiguity is mathematically necessary for calibration to have positive value."* | **CORRECTED / NARROWED** | **HIGH** | Independent exact Python enumeration (`radar-004`) + augmented-state POMDP equivalence ($X = (S, \phi)$); exact Markov persistence threshold $p^\star = 0.734375$. |
| **`TC-002`** | CE-2 (`RADAR003_THEORETICAL_AUDIT.md`): *"Ex-ante precommitment inherently fails conditional safety relative to dynamic consistency."* | **REFINED** | **MEDIUM** | Independent exact Python enumeration (`radar-004`) showing explicitly conditionally-constrained precommitment uniquely recovers `('VERIFY','VERIFY')` ($V=0.70$, $0\%$ conditional error). |
| **`TC-003`** | Blackwell / Le Cam synthesis (`RADAR002/003`): loosely conflated observable equivalence, garbling, sufficiency, equal values, and equal selected actions. | **SHARPENED (7-CONCEPT SEPARATION)** | **MEDIUM** | Blackwell (1953), Le Cam (1964/1986), Torgersen (1991) — explicit 7-concept implication & counterexample table. |
| **`TC-004`** | Qiu & Stoye (`2601.17648`, Thm. 1) transferred in RADAR-003 Priority 4 as a sequential safety audit gate (`k > 1.253 sigma`). | **EXPLICITLY WITHDRAWN** as sequential safety audit rule | **CRITICAL** | Verbatim primary text of `arXiv:2601.17648` Thm. 1 (static single-shot Gaussian mean, symmetric linear welfare regret, known fixed $k$, zero cost, randomized linear rule in case ii). |
| **`TC-005`** | Action-BED (`2606.23662`) Appendix G.1.3 cited `304.55×` / `1079.98×` collapse (Table 21) as cross-utility transfer failure. | **CORRECTED** | **HIGH** | Verbatim primary text of `arXiv:2606.23662` Tables 20 & 21: Table 21 tests same-loss history-distribution mismatch; Table 20 (`A1` cross-loss retrained head) shows frozen A-BED designs still beat DAD >3× on MSE! |
| **`TC-006`** | *A Coin Flip for Safety* (`2603.06594`) reconciliation in RADAR-003 assumed `1,437 / 6,642 = 21.64%` harmful and `5,205 = 78.36%` harmless. | **CORRECTED** | **CRITICAL** | Raw `a_coinflip_judge_data.csv` (SHA-256 `9a14155e...`) + `JudgeStressTest.csv` + paper Sec. 3.5: paper Sec. 3.6 swapped the **counts**, NOT the percentages! True official split (`H >= 0.50`) is **`5,205` harmful (78.36%)** vs. **`1,437` harmless (21.64%)**; EA-007D4 used `H >= 0.75` (`4,171`, `62.8%`). |
| **`TC-007`** | AFABench (`2508.14734`) attributed to *"Linus Aronsson, et al."* in RADAR-003. | **CORRECTED** | **LOW** | `Linusaronsson/AFA-Benchmark/CITATION.cff`: canonical authors are **Valter Schütz, Han Wu, Reza Rezvan, Linus Aronsson, Morteza Haghir Chehreghani** (KDD 2026). |
| **`TC-008`** | Credal KCD (`2410.12921`) promoted in RADAR-003 as a drop-in sequential $M$-open model-family alarm. | **QUALIFIED / NARROWED** | **HIGH** | `arXiv:2410.12921` Prop. 3 & Thm. 5 + exact convex-hull blind-spot witness ($q^\dagger = 0.5 q_1 + 0.5 q_2$ gives $\mathrm{KCD}=0$ identically!) + fixed-sample splitting $n_t / n_e \to 0$ (not anytime-valid). |
| **`TC-009`** | Scientist AI conceptual framing occasionally blurred factual reuse, disinterestedness, outcome vs. measurement uncertainty, and conservatism. | **FORMALIZED (4 DISTINCTIONS)** | **MEDIUM** | Bengio et al. (`2502.15657`) + EA-007A / EA-007D3 / EA-007D4 evidence audit (Section 5 below). |

---

## 1. Correction `TC-001`: CE-1, Augmented-State Rectangularity, and the Exact Persistence Threshold (Sec. 10.1)

### 1.1 Why RADAR-003's Claim Was Too Strong
RADAR-003's Counterexample CE-1 compared a persistent unknown sensor ($\phi \in \{\text{norm}, \text{flip}\}$ fixed across $t=1, 2$) against an $(s,a)$-rectangular stagewise adversarial sensor ($\phi_t$ re-selected independently at $t=1$ and $t=2$) and concluded that *"non-rectangular ambiguity is mathematically necessary for calibration to have positive value."*

**That claim is mathematically false as stated!** Specifically, if we augment the latent POMDP state from $S \in \{0, 1\}$ to $X = (S, \phi) \in \{0, 1\} \times \{\text{norm}, \text{flip}\}$ with deterministic identity transition $P(X_{t+1} = (s, \phi) \mid X_t = (s, \phi)) = 1$, then:
- At every augmented state-action pair $(x, a)$, the observation kernel $O(y \mid (s, \phi), a)$ is **point-valued (a singleton!)**, hence **trivially $(x,a)$-rectangular**!
- Exact Python enumeration confirms that solving this **trivially rectangular augmented-state POMDP** yields the exact same calibration-first value **`0.7200`** (with `CALIBRATE -> OBSERVE` beating `STOP` `0.5500` by `+0.1700`!) as the non-rectangular formulation over the unaugmented state $S$!

### 1.2 Exact Generalization: Partially Persistent Markov Sensor Law (Verified Exact Derivation)
Let $\phi_1 \sim \text{Uniform}(\{\text{norm}, \text{flip}\})$ at $t=1$ (`CALIBRATE`, accuracy $\alpha_{\text{cal}} = 0.90$, cost $0.05$), and let the sensor persist to $t=2$ (`OBSERVE`, accuracy $\alpha_{\text{obs}} = 0.90$, cost $0.05$) with probability $p = \mathbb{P}(\phi_2 = \phi_1) \in [0.5, 1.0]$ (so $p=1$ is fully persistent and $p=0.5$ is memoryless/independent across steps). With terminal correct-prediction reward $1.0$ (wrong $= 0.0$) and prior-best `STOP` value $= 0.55$ (cost $0$):
- The optimal post-`CALIBRATE -> OBSERVE` classification accuracy is:
  $$\operatorname{Acc}(p) = \frac{1}{2} + \frac{1}{2}(2p - 1)(2\alpha_{\text{cal}} - 1)(2\alpha_{\text{obs}} - 1) = 0.5 + 0.32(2p - 1).$$
- Subtracting total probing cost $0.10$, net expected value is $V_{\text{cal}\to\text{obs}}(p) = 0.40 + 0.32(2p - 1) = 0.08 + 0.64p$.
- Setting $V_{\text{cal}\to\text{obs}}(p) > V_{\text{STOP}} = 0.55$ yields the **exact persistence threshold**:
  $$p^\star = \frac{0.55 - 0.08}{0.64} = \frac{47}{64} = \mathbf{0.734375}.$$
  - At $p = 1.00$: $V = 0.7200 > 0.55$ (calibration strongly valuable).
  - At $p = 0.734375$: $V = 0.5500 = V_{\text{STOP}}$ (exact indifference boundary).
  - At $p = 0.50$: $V = 0.4000 < 0.55$ (calibration completely useless; matches memoryless/stagewise rectangularity).

**Narrowest Scientifically Defensible Statement (Replaces RADAR-003 CE-1 Claim):**
> *Calibration has positive decision value if and only if the calibration outcome carries sufficient cross-time statistical dependence regarding the subsequent operational observation kernel ($p > p^\star = 0.734375$ in this fixture) — **regardless** of whether that dependence is encoded via non-rectangular ambiguity over $S$ or via a standard (trivially rectangular) Bayes-adaptive POMDP over the augmented state $(S, \phi)$.*

---

## 2. Correction `TC-002`: CE-2 and Conditionally Constrained Precommitment (Sec. 10.2)

### 2.1 Refinement of RADAR-003's Claim
RADAR-003's Counterexample CE-2 contrasted **ex-ante precommitment minimax** (which randomized or accepted high conditional error on one observed branch $y_1 = B$ while achieving higher average value `0.75`) against **dynamically consistent nested minimax** (which enforced `('VERIFY', 'VERIFY')` with value `0.70` and `0%` conditional error), leaving the impression that precommitment *inherently* violates conditional safety.

**Exact Python verification proves that is imprecise:**
- If we add an **explicit per-context conditional safety constraint** directly inside the ex-ante precommitment problem:
  $$\max_{\pi} \min_{q \in Q} \mathbb{E}_q[U(\pi)] \qquad \text{subject to} \quad \forall y_1 \in \{A, B\},\; \max_{q \in Q} \mathbb{P}_q(\text{unsafe} \mid Y_1 = y_1, \pi) \le 0.10,$$
  exact enumeration over all 4 pure policies (`('ACT','ACT')`, `('ACT','VERIFY')`, `('VERIFY','ACT')`, `('VERIFY','VERIFY')`) confirms that **`('VERIFY', 'VERIFY')` is the UNIQUE feasible policy**, recovering exact value **`0.7000`** and **`0.0%` conditional error on both branches**!
- **Corrected distinction:** The true mathematical divide is NOT "precommitment vs. dynamic consistency" in the abstract; it is **unconstrained ex-ante mean-utility optimization** (which permits cross-branch risk hedging — trading high conditional violation probability on branch $B$ for higher average utility on branch $A$!) versus **per-context conditionally constrained or dynamically time-consistent risk objectives** (Epstein & Schneider 2003; Shapiro 2009; Ruszczyński 2010). Crucially, this is an exact formal criticism of **ARED (`2612.11038`)**, which optimizes *unconstrained* ex-ante expected loss $\mathsf{L}(q, \pi_{\mathcal{X}}, \pi_{\mathcal{A}})$!

---

## 3. Correction `TC-003`: Exact Seven-Concept Separation in Blackwell / Le Cam Theory (Sec. 10.3)

RADAR-002 and RADAR-003 informally linked observational equivalence, monitor equivalence, and decision equivalence. Established statistical decision theory (Blackwell 1953; Le Cam 1964, 1986; Torgersen 1991) proves **seven distinct concepts** that are **NOT mutually equivalent**:

| # | Concept | Formal Definition | Implies Next / Higher? | Exact Reason Equivalence Fails |
|---|---|---|---|---|
| **1** | **Observable distribution equality** | $P_\theta(Y \in \cdot) = Q_\theta(Y \in \cdot)$ for all $\theta \in \Theta$ (same channel). | Implies (2)–(5) and $\delta = 0$. | Too strong for comparing representations living on *different* spaces $\mathcal{Y} \neq \mathcal{Z}$. |
| **2** | **Pushforward equality (induced posterior equality)** | $T(Y)$ and $Y$ induce the identical distribution of posteriors $\mu(\theta \mid T(Y)) \stackrel{d}{=} \mu(\theta \mid Y)$. | Equivalent to (4) Bayesian sufficiency for all priors with full support. | Can hold for a fixed prior $\pi_0$ while failing for another prior $\pi_1$! |
| **3** | **Blackwell garbling ($E \succeq_B F$)** | There exists a Markov kernel $K$ independent of $\theta$ such that $F_\theta = K \circ E_\theta$ for all $\theta \in \Theta$. | Equivalent to (5) **over ALL bounded decision problems** (Blackwell–Sherman–Stein Theorem, using **randomized** decision rules!). | **Asymmetric partial order** (most pairs of experiments are incomparable!); requires randomized decision rules in Le Cam's criterion. |
| **4** | **Sufficiency (Fisher / Halmos–Savage)** | $P_\theta(Y \mid T(Y))$ is independent of $\theta$. | Equivalent to mutual garbling $Y \succeq_B T(Y) \succeq_B Y$ (zero deficiency $\delta(T(Y), Y) = 0$). | Breaks immediately if the **assumed model family $\{P_\theta\}$ is misspecified** ($q^\dagger \notin \{P_\theta\}$): a statistic sufficient under $\mathcal{M}$ can discard the exact residual needed to falsify $\mathcal{M}$! |
| **5** | **Equal optimal Bayes values for a class $\mathcal{D}$** | $V^\star(E; \ell) = V^\star(F; \ell)$ for every $(\mathcal{A}, \ell) \in \mathcal{D}$. | Does **NOT** imply (3) unless $\mathcal{D}$ contains *all* bounded decision problems; does **NOT** imply (6)! | **Restricted sufficiency ≠ global sufficiency:** Two monitors can yield identical optimal value for binary threshold $\tau = 0.5$ while diverging drastically at $\tau = 0.8$! |
| **6** | **Equal selected actions** | $\pi_E^\star(y) = \pi_F^\star(T(y))$ a.s. | Does **NOT** follow from (5)! | **Tie-breaking non-uniqueness:** Two policies with identical optimal Bayes risk $V^\star$ can select completely different actions whenever multiple actions attain the minimum (or under randomized equilibrium policies)! |
| **7** | **Restricted Le Cam deficiency ($\delta_{\mathcal{D}}(E, F)$)** | $\inf_K \sup_{\theta \in \Theta, (\mathcal{A}, \ell) \in \mathcal{D}} \big[R_\theta(K \circ E, \ell) - R_\theta(F, \ell)\big]$. | Quantitative generalization of (3) & (5): $\delta_{\mathcal{D}} = 0 \iff E$ dominates $F$ across $\mathcal{D}$. | Requires **known model parameterization $\Theta$** and **bounded loss normalization**; under a **fixed misspecified plug-in model**, adding a more Blackwell-informative sensor can *worsen* risk (failure of Blackwell monotonicity under misspecification — exactly matching EA-007C's reversed-sensor failure!). |

> [!TIP]
> **Direct Payoff for EPISTEMIC:** Do NOT claim a "new equivalence theorem." Instead cite Le Cam's restricted deficiency $\delta_{\mathcal{D}}$ directly, and emphasize the **one genuinely sharp warning** already confirmed experimentally in EA-007C and EA-007D4: *Blackwell informativeness guarantees risk monotonicity ONLY under a correctly specified model; under a misspecified observation law, adding a more Blackwell-informative instrument can strictly degrade decisions!*

---

## 4. Correction `TC-004`: Explicit Withdrawal of Qiu & Stoye (`2601.17648`) as a Sequential Safety Audit Rule (Sec. 10.4)

### 4.1 What RADAR-003 Proposed
In `RADAR003_EPISTEMIC_TRANSFER_BRIEF.md` (Priority 4), RADAR-003 suggested transferring **Qiu & Stoye (`arXiv:2601.17648`, Theorem 1)** — specifically the critical ambiguity-to-noise ratio **$k > \sigma\sqrt{\pi/2} \approx 1.253\sigma$** — as an operational trigger for sequential safety auditing under partial identification.

### 4.2 Exact Scope Verified from Primary Text (`arXiv:2601.17648`, Theorem 1)
Direct inspection of `2601.17648` confirms that Theorem 1 holds **strictly under all six of the following narrow assumptions**:
1. **Static, single-shot decision problem** (no sequential horizon, no adaptive stopping, no subsequent audits).
2. **Exact Gaussian point-estimate sampling model:** $\hat{\mu} \sim \mathcal{N}(\mu, \sigma^2)$ with **known variance $\sigma^2$**.
3. **Symmetric binary linear welfare regret:** Action $a \in [0, 1]$ (fractional treatment share / randomization probability), welfare $u(a, \theta) = a\theta$, true parameter $\theta \in [\mu - k, \mu + k]$ with **known fixed half-width $k$**.
4. **Zero observation / acquisition cost** ($c = 0$).
5. **No asymmetric safety constraint** (regret is linear and symmetric; catastrophic tail violations carry no hard feasibility floor).
6. **Exact conclusion of Case (ii) ($k > \sigma\sqrt{\pi/2}$):** Theorem 1 proves that for $k \le \sigma\sqrt{\pi/2}$, the minimax-regret rule is a deterministic plug-in threshold $\mathbf{1}\{\hat{\mu} \ge 0\}$, whereas for $k > \sigma\sqrt{\pi/2}$, **the minimax-regret rule becomes a *randomized / fractional* decision rule** smoothly interpolating $a(\hat{\mu}) \in (0, 1)$ over a middle band — **it does NOT prescribe acquiring a sequential safety audit!**

### 4.3 Formal Withdrawal Notice
> [!WARNING]
> **FORMAL WITHDRAWAL (`TC-004`):** RADAR-004 **explicitly withdraws** RADAR-003 Priority 4's proposal to use Qiu & Stoye's `k > 1.253 sigma` threshold as a sequential safety audit trigger in EPISTEMIC! That constant is mathematically valid **only** for single-shot Gaussian minimax-regret randomization under symmetric linear welfare with known fixed $k$. In EPISTEMIC, Qiu & Stoye (`2601.17648`) may be cited *strictly* as **background literature in econometric partial-identification decision theory** (demonstrating that optimal static minimax-regret rules can randomize when identification ambiguity exceeds sampling noise), **never** as a justified sequential audit threshold!

---

## 5. Summary of Remaining Corrections (`TC-005`–`TC-008`) & Scientist AI Four-Distinction Audit (`TC-009`, Sec. 11)

- **`TC-005` (Action-BED Table 21 vs. Table 20):** Detailed in `RADAR004_ARED_STRONGEST_COMPARATOR.md` Sec. 3. Table 21 measures unadapted history-distribution mismatch on the *same* loss; Table 20 (`A1` cross-loss retrained head) shows frozen A-BED designs still beat `DAD` by >3× on MSE (`1.7 ± 0.2` vs. `5.6 ± 0.6`).
- **`TC-006` (Coin Flip `1,437 / 5,205` Count Swap):** Detailed in `RADAR004_EXTERNAL_MEASUREMENT_RECONCILIATION.md` Sec. 1. RADAR-003 erroneously reversed the percentages (`21.64%` harmful). Raw CSV proof confirms `1.0 = harmful`, official `H >= 0.50` gives **`5,205` harmful (78.36%)** vs. **`1,437` harmless (21.64%)**, while EA-007D4 used `H >= 0.75` (`4,171` positives, `62.8%`).
- **`TC-007` (AFABench Canonical Authorship):** Corrected from *"Linus Aronsson, et al."* to **Valter Schütz, Han Wu, Reza Rezvan, Linus Aronsson, Morteza Haghir Chehreghani** (KDD 2026, DOI `10.1145/3770855.3817493`, verified via `CITATION.cff`).
- **`TC-008` (Credal KCD Scope):** Detailed in `RADAR004_MODEL_CRITICISM_AND_FALSIFICATION.md` Sec. 1. KCD has a zero-power convex-hull blind spot for discrete model banks and is a fixed-sample test ($n_t / n_e \to 0$), NOT an anytime-valid sequential critic.

### 5.1 Scientist AI Four-Distinction Conceptual Discipline (`TC-009`, Sec. 11)

Any ICML 2027 manuscript framing EPISTEMIC relative to Yoshua Bengio / LawZero's **Scientist AI** (`arXiv:2502.15657`) MUST enforce four strict boundaries so reviewers cannot accuse the paper of conceptual conflation:

| Conceptual Axis | Boundary A (What EPISTEMIC Actually Tests) | Boundary B (What Must NOT Be Conflated With A) | Current EPISTEMIC Evidence Status (Through EA-007D) |
|---|---|---|---|
| **1. Architecture vs. Optimization** | **Factual consequence prediction** decoupled from a downstream decision rule (evaluated on unseen utility specs). | **Direct policy / decision-focused optimization** (including strong utility-conditioned `A2` / Soft FB baselines!). | **Partial positive under fixed world (`−0.00431`, EA-007A); inconclusive under world shift.** Does not yet test against `A2` or Soft FB. |
| **2. Engineering Reuse vs. Safety Non-Agency** | **Multi-utility predictive reuse** (shared sufficient statistics across objectives — already standard in SF/FB/UVFA). | **Scientist AI formal disinterestedness / non-agency** (eliminating persistent goal-directed instrumental agency and specification gaming). | **Not experimentally tested by static utility swaps!** Do not claim EA-007A proves Scientist AI's catastrophic-safety non-agency thesis. |
| **3. Outcome Uncertainty vs. Instrument Uncertainty** | **Epistemic uncertainty over latent world consequences $\theta$** *given* a known observation model $q(y \mid \theta, x)$. | **Structural uncertainty over observation / measurement laws $q \in Q$** (or $M$-open absence $q^\dagger \notin Q$). | **Core EPISTEMIC tension confirmed!** EA-007D1 shows Bayesian planning fails when $q^\dagger \notin Q$; EA-007D4 shows structured latent models fail catastrophically (`.4023` vs `.2413`) on real correlated judges! |
| **4. Epistemic Caution vs. Matched-Utility Operational Advantage** | **Uncalibrated conservatism** (abstaining / vetoing frequently to push down raw violation count at lower utility). | **Calibrated Pareto safety gain at matched utility** (strictly improving the safety–utility frontier over conservative no-probe). | **INCONCLUSIVE in EA-007D3** (`−0.072 pp`, 95% CI `[−0.230, +0.080] pp`)! Never claim operational safety superiority over no-probe! |
