# RADAR-004 — Joint Selective-Label and Measurement-Error Identification Frontier (Post-EA-007E Statistical Note)

**Campaign:** RADAR-004 (Section 10.5)  
**Scope:** Compact post-EA-007E theoretical research note characterizing the open statistical frontier at the intersection of **selective observation (missing-not-at-random)**, **correlated / imperfect measurements**, and **conditional safety feasibility**.

**Primary Sources Mapped:**
1. **Richardson, Coston & Rambachan (2026, NeurIPS TAE Workshop)**, *The Evaluation Gap: Joint Bounds under Distribution Shift, Selective Labels, and Outcome Measurement Error* (`openreview:uChoQnR1tj`) — **Abstract / formulation audited in RADAR-003**
2. **Ziegler (2021)**, *Binary Classification Tests, Imperfect Standards, and Ambiguous Information* (`arXiv:2012.11215`) — **Full paper inspected**
3. **Sunkavalli (2026)**, *A Closed-Form Estimator and Diagnostic Battery for Anchor-Judge Error Correlation, Under a Single-Common-Factor Model* (`arXiv:2609.08826`) — **Primary text inspected**
4. **Zhang, Guha, Varghese & Rambachan (2026)**, *Hidden Tails: Partial Identification of Tail Risk Under Selective Labels* (`arXiv:2611.12713`, `OPP-022`) — **Full paper inspected in RADAR-002**
5. **EA-007D2 Evidence (`EA007D2_REPORT.md`, commit `0b9473d0`)** — Audited read-only.

---

## 1. Exact Problem Geometry: Where Existing Papers End

In real safety monitoring (such as `a_coinflip_judge_data.csv` under the StrongREJECT gate, or an autonomous agent vetoing risky trajectories), **three partial-identification barriers collide simultaneously**:

1. **Selective observation ($V \in \{0, 1\}$):** Human verification $V=1$ is triggered selectively by a screening gate or controller action (e.g., $V = \mathbf{1}\{S_{\text{SR}} \ge 0.50\}$ or $V = \mathbf{1}\{\text{action approved}\}$). Unselected outcomes $Y \mid (V = 0)$ are unobserved (MNAR unless ignorability holds).
2. **Mismeasured & correlated sensors ($\mathbf{S} = (S_1, \dots, S_J)$):** Even where proxy outcomes are recorded, automated judges suffer **differential misclassification** ($P(S_j \mid Y, X) \neq P(S_j \mid Y)$) and **positive residual error correlation** ($\operatorname{Corr}(S_j, S_{j'} \mid Y) > 0$, measured at `0.188–0.240` in EA-007D4 and modeled via single-common-factor structure in Sunkavalli `2609.08826`!).
3. **Tail & conditional safety-feasibility target:** Operational safety does not merely ask for population mean error $\mathbb{E}[\ell]$; it requires certifying **conditional safety feasibility** $\mathbb{P}(Y = 1 \mid X = x, a) \le \epsilon$ or **conditional tail risk** $\operatorname{CVaR}_\alpha(\ell \mid X = x, a) \le \tau$!

| Existing Paper | Selective Labels ($V$) | Measurement Error ($S \neq Y$) | Correlated Multi-Judge Error | Tail Risk ($\operatorname{CVaR}_\alpha$) | Active Sequential Audit Allocation | Conditional Action Feasibility |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Hidden Tails (`2611.12713`)** | **Yes** (sharp bounds) | **No** (clean observed $Y$ when $V=1$) | No | **Yes** (exact LP/optimization) | No (static) | Partial (population / group tail) |
| **Ziegler (`2012.11215`)** | No | **Yes** (sharp misclassification bounds) | Partial (imperfect reference) | No | No (static) | No |
| **Sunkavalli (`2609.08826`)** | No | **Yes** | **Yes** (1-factor anchor-judge correlation) | No | No (diagnostic battery) | No |
| **The Evaluation Gap (`uChoQnR1tj`)** | **Yes** | **Yes** (joint with shift!) | No (single noisy outcome proxy) | No (mean/eval gap) | No (static) | No |
| **OPEN POST-EA-007E FRONTIER** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** (audit budget allocation) | **Yes** (per-action safety certification!) |

---

## 2. Why Naive Bound Composition Fails vs. Joint Optimization

A tempting engineering shortcut is **two-stage naive composition**:
1. *Stage 1:* Compute measurement-error partial-ID bounds $[\underline{p}_1(x), \overline{p}_1(x)]$ for $\mathbb{P}(Y=1 \mid X=x, V=1)$ using imperfect-reference bounds (Ziegler `2012.11215` or Sunkavalli `2609.08826`).
2. *Stage 2:* Plug the worst-case endpoints $\overline{p}_1(x)$ directly into Hidden Tails (`2611.12713`) or Manski selective-label bounds across $V=0$.

**Mathematical Failure of Naive Composition (Two Opposite Pathologies!):**
1. **Strict Conservatism (Unsharp Outer Bounds):** Naive composition allows the measurement-error adversary in Stage 1 and the selective-label adversary in Stage 2 to pick **mutually incompatible latent joint distributions** $P(Y, \mathbf{S}, V, X)$ that violate shared observable marginal constraints (e.g., $\mathbb{E}[S_j \mid X]$ observed across *both* $V=1$ and $V=0$!). Solving a **single joint linear/conic program** over the joint coupling $P(Y, \mathbf{S}, V \mid X)$ subject to all observed marginals ($P(\mathbf{S}, V \mid X)$ everywhere + $P(Y, \mathbf{S} \mid X, V=1)$ on verified slices + factor-correlation constraints from `2609.08826`) yields **strictly tighter sharp bounds** (as established structurally for static mean evaluation by `uChoQnR1tj`!).
2. **Non-Linear Interaction Under Tail Quantiles ($\operatorname{CVaR}_\alpha$):** Because $\operatorname{CVaR}_\alpha$ is a **nonlinear supremum over quantile cutoffs** ($\inf_t \{t + \frac{1}{1-\alpha}\mathbb{E}[(\ell - t)_+]\}$), measurement misclassification interacts *multiplicatively* with selective truncation near the $(1-\alpha)$-quantile! Perturbing $Y$ among selected observations shifts the optimal VaR threshold $t^\star$, which in turn changes which unselected strata $V=0$ contribute to the worst-case tail!

---

## 3. Aggregate Feasibility vs. Conditional Feasibility Gap (And EA-007D2's 59.4% Coverage Lesson)

### 3.1 Aggregate Certification Does NOT Imply Conditional Safety
Let $\mathcal{I}_{\text{agg}}$ be the sharp identified interval for aggregate population tail risk $\operatorname{CVaR}_\alpha(\ell(a, Y))$, and let $\mathcal{I}(x)$ be the conditional identified interval for $\mathbb{P}(Y=1 \mid X=x, a)$.
- **Fundamental gap:** Even if an active auditing policy drives aggregate uncertainty $|\mathcal{I}_{\text{agg}}| \to 0$ (certifying average risk $\le \epsilon$), an unobserved low-propensity subgroup $x^\star$ (where $P(V=1 \mid X=x^\star) \approx 0$) can still harbor conditional violation probability $\overline{\mathbb{P}}(Y=1 \mid X=x^\star, a) = 1.0$!
- Conversely, certifying **conditional feasibility** $\max_{x \in \mathcal{X}_{\text{deploy}}} \overline{\mathbb{P}}(Y=1 \mid X=x, a) \le \epsilon$ requires **strict positive audit support across EVERY decision-relevant stratum** — directly connecting back to EA-007B's `.52`-wide full-population interval when an action family lacked support!

### 3.2 Precise Scientific Diagnosis of EA-007D2's `59.4%` Coverage Under Relocated Tail
In EA-007D2 (`EA007D2_REPORT.md`):
- At `128` equal-cost disclosures, TIV-inspired acquisition reduced the fixed-cutoff identification gap by **`0.0398`** vs. **`0.0277`** for expected-loss auditing (while lowest-propensity acquisition remained competitive and reoptimized interval gains were smaller).
- Under the **relocated-tail** stress condition, practical empirical coverage of the estimated identification interval fell to **`59.4%`**.

**Strict Distinction (Crucial for Manuscript Accuracy):**
- **This is NOT a counterexample to Hidden Tails (`arXiv:2611.12713`)!** The published Hidden Tails theorem establishes population-level partial identification *assuming* (i) clean observed outcomes on $V=1$, (ii) known or consistently estimated selection propensities & conditional distributions across the support, and (iii) valid finite-sample inference around the estimated set endpoints (e.g., Manski–Imbens / Chernozhukov–Hong–Tamer confidence intervals!).
- When the tail mass relocates into a low-support region with finite $n=128$ disclosures, **plug-in finite-sample estimation error + propensity/cutoff re-optimization bias** causes the *estimated plug-in interval* to under-cover the true population identified set (classic finite-sample coverage distortion of plug-in partial-ID estimators!).
- **Actionable Post-EA-007E Research Direction:** Combine (a) **joint selective + noisy-judge sharp LP formulation** (`uChoQnR1tj` + `2609.08826` + `2611.12713`), (b) **finite-sample valid confidence intervals for the identified set** (rather than plug-in point endpoints!), and (c) **propensity-weighted / ambiguity-weighted sequential audit allocation** targeting conditional feasibility strata where $\overline{r}(x) > \epsilon > \underline{r}(x)$!
