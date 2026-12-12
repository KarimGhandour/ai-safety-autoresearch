# RADAR-005 Adversarial Audit of Operational Claim `P4` and the Sequential Betting E-Process

**Audit Target:** Neon's Study F3 (`results/EA-007F/f3_operational_results.json`, `f3_p4_matrix.npz`, `src/epistemic/ear002/ea007f.py`, `experiments/ear002/run_ea007f.py`, and inherited `experiments/ear002/run_ea007d3.py`)  
**Verdict Summary:**
- **`P4` (`+0.659 pp` expected violation risk increase under `excluded` law at newly matched `.29` net utility): MATHEMATICALLY AND COMPUTATIONALLY VALIDATED** — in fact *conservative* relative to exact eval-panel utility matching (`+0.862 pp`, positive in `32/32` fits!) — **WITH ONE ESSENTIAL MECHANISTIC DISCLOSURE** (the `excluded` regime leaves the calibration bit `standard = 0.88` unshifted, aliasing the nominal calibration signal while corrupting the probe sensors).
- **Sequential Intersection-Union Betting E-Process: SUPERMARTINGALE PROOF VALID UNDER ITS STATED FINITE POINT-NULL FAMILY, WITH STRICT BOUNDARY CAVEATS** (finite simulated false-alarm rates `0.000`/`0.001` are NOT universal guarantees outside the stipulated discrete Bernoulli filtration, and monitoring ONLY `standard` cannot detect `InstructionWorld`'s `excluded` regime!).

---

## 1. Adversarial Audit of Primary Operational Claim `P4` (`+0.659 pp`)

### 1.1 Verification of Experimental Contract, Seed Isolation & Operating Points
We independently inspected every line of `run_study_f3`, re-executed the `excluded` regime across all `32` fits, and verified all saved arrays in `f3_p4_matrix.npz`:

| Audit Criterion | Verified Measurement | Adversarial Verdict |
|---|---|---|
| **Seed & panel independence** | `98 / 98` distinct RNG seeds across `cal_panel` (`2,400` contexts), `ev_panel` (`4,096` contexts), `32` train panels (`2,400` contexts each), `32` calibration measurement draws, and `32` eval measurement draws (`0` collisions). | **PASS** — Training, calibration, and evaluation panels are strictly independent. |
| **Calibration-panel target attainment** | On the independent `2,400`-context `excluded` calibration panel (`realized=True`), `operating_point()` reached `.290000` net utility in **`32 / 32` fits** for BOTH `bayes` and `conservative` (`mean cal_net = 0.290000` for both). | **PASS** — Zero fallback clipping or unreachability artifacts. |
| **Eval-panel utility equivalence** | Eval-panel `bayes` net = `0.2862`, `conservative` net = `0.2888`; $\Delta\text{Net} = \mathbf{-0.00261}$ (`95% CI [-0.00386, -0.00140]`), strictly inside the frozen `±0.018` margin. Moreover, in **`20 / 32` fits**, `bayes` is **strictly Pareto-dominated** (BOTH higher violation risk `H` AND lower net utility!). | **PASS** — Utility equivalence gate satisfied; small negative $\Delta\text{Net}$ biases the comparison *in favor of* `bayes` (conservative against our reversal claim!). |
| **Zero utility-drift confound check** | Matching BOTH `bayes` and `conservative` at **exact `eval_net = 0.290000`** removes calibration-to-eval net drift entirely and yields **`+0.862 pp`**, positive in **`32 / 32` (`100.0%`)** of independent fits! | **PASS (STRONGER)** — Proves `+0.659 pp` is NOT an artifact of the `-0.0026` net gap or cap-grid interpolation! |
| **Primary endpoint `E[H]` & per-fit consistency** | Raw `p4_fit_diff_h` and `p4_blocked` (`32 × 256`) mean = **`+0.6592 pp`**, crossed bootstrap `95% CI [+0.5030, +0.8117] pp`, `p_rep = 0.00025`, `p_cluster = 0.00025`, Holm-adjusted `p = 0.0010`. Positive in **`29 / 32` (`90.6%`)** of fits (median `+0.761 pp`, IQR `[+0.474, +0.905] pp`, range `[−0.182, +1.285] pp`). | **PASS** — Robust across fits and contexts; survives Holm across `4` primaries (`p = 0.0010`) AND even across all `18` (`6` regimes × `3` modes) comparisons (`18 × 0.00025 = 0.0045 < 0.01`)! |
| **Realized vs. expected `H`** | Realized binary violation difference (`sample_H`, col 7 of `codes_to_outcome`) = **`+0.620 pp`** (`SD = 0.370 pp`), confirming expected `H` (`+0.659 pp`). | **PASS** — Not an expectation-model artifact. |
| **Exposure & action-rate breakdown** | `bayes`: fallback `63.85%`, active probing **`13.43%`**, calibration check **`1.13%`**. `conservative`: fallback `63.25%`, probing `0.00%`, calibration check `0.00%`. | **PASS + CRITICAL MECHANISTIC INSIGHT (below)!** |

### 1.2 Critical Mechanistic Caveat Uncovered by Adversarial Code Audit
Inspecting inherited [`experiments/ear002/run_ea007d3.py`](../../experiments/ear002/run_ea007d3.py) (`lines 51–62`) reveals **exactly why** `bayes` calibrates on only `1.13%` of contexts while actively probing on `13.43%` under `excluded`:
- In `run_ea007d3.py`, `standard` (the Bernoulli pass rate of the calibration check) is initialized to `0.88`, overridden to `0.18` under `sensor`/`joint`, and **left untouched at `0.88` under `excluded`**, even while the actual probe sensors degrade/invert (`reliability[:,0] = 0.12` if `x[:,3] > 0.5` else `0.80`; `reliability[:,1] = 0.24`; `common = 0.70`)!
- **What this means scientifically (MUST be stated explicitly in any manuscript using `P4`!):**
  1. `P4` validly proves that **when the real probe observation law falls outside the investigator's candidate bank AND the available calibration benchmark (`standard = 0.88`) fails to flag that shift**, Bayesian active investigation causes **`+0.659 pp` (`+0.862 pp` at exact `.2900` net) MORE safety violations** than conservative no-probe — even after re-matching net utility!
  2. `P4` is therefore a genuine **calibration-aliased $\mathcal{M}$-open failure** (analogous to an AI safety monitor passing an unrepresentative red-teaming check at `88%` while failing on deployment inputs). It must **NOT** be misstated as showing that Bayesian investigation fails even when calibration checks directly reveal the shift — though notably `sensor` (`standard = 0.18` shifted!) *also* reversed (`+0.677 pp` at `.29`, `+0.381 pp` at `.20`) because `1`-shot calibration from a high nominal prior (`Binomial(12, 0.88)`) was still insufficient to deter misplaced probing!
  3. Also disclose the synthetic scope: `InstructionWorld` is a stylized synthetic decision world, not a real-world LLM deployment; `P4` cannot refute Scientist AI generally.

---

## 2. Formal Mathematical Audit of the Sequential Betting E-Process

We audit [`run_intersection_union_eprocess`](../../src/epistemic/ear002/ea007f.py#L747-L797) line by line against Ramdas et al. (2023, *Statistical Science* 38(4):576–601) and Berger (1982, *Technometrics* 24(4):295–300).

### 2.1 Exact Stipulated Composite Null Family $\mathcal{H}_0$
Let $(\mathcal{F}_t)_{t \ge 0}$ be the natural filtration $\mathcal{F}_t = \sigma(Y_1, \dots, Y_t)$ of binary diagnostic outcomes $Y_t \in \{0, 1\}$. Given a finite discrete candidate bank of scalar Bernoulli rates $\{\mu_1, \dots, \mu_K\} \subset (0, 1)$, the **actual composite null family tested** is:

$$\mathcal{H}_0 \;=\; \bigcup_{k=1}^{K} \mathcal{H}_{0,k}, \qquad \mathcal{H}_{0,k} \;=\; \Bigl\{ P : P(Y_t = 1 \mid \mathcal{F}_{t-1}) = \mu_k \text{ a.s. for all } t \ge 1 \Bigr\}.$$

**Crucial distinction:** $\mathcal{H}_0$ is a **finite union of exact point-mean martingale laws**, NOT the convex hull $\operatorname{conv}\{\mu_1, \dots, \mu_K\}$ (which is why it has power at midpoint `0.53` where KCD has zero power!), and NOT a composite interval around $\mu_k$ (a slight benign nuisance shift from `0.88` to `0.82` lies *outside* $\mathcal{H}_0$ and will eventually trigger rejection as $t \to \infty$!).

### 2.2 Predictability, Non-Negativity & Exact Supermartingale Proof
For each model $k \in \{1, \dots, K\}$ and step $t \ge 1$:
1. **Predictable betting fraction ($\mathcal{F}_{t-1}$-measurability):**
   $$\hat{p}_{t-1} = \frac{1 + \sum_{s=1}^{t-1} Y_s}{t + 1}, \qquad \lambda_t^{(k)} = \operatorname{clip}\!\left(0.35 \cdot \tanh\!\left(\frac{3(\hat{p}_{t-1} - \mu_k)}{d_k}\right),\, -0.95,\, 0.95\right), \quad d_k = \max(\mu_k, 1 - \mu_k).$$
   Because $\hat{p}_{t-1}$ depends strictly on $(Y_1, \dots, Y_{t-1})$, $\lambda_t^{(k)}$ is **strictly $\mathcal{F}_{t-1}$-predictable** (zero look-ahead leakage!).
2. **Strict non-negativity of wealth factors:** Since $Y_t \in \{0, 1\}$, $|Y_t - \mu_k| \le \max(\mu_k, 1 - \mu_k) = d_k$, hence $(Y_t - \mu_k)/d_k \in [-1, 1]$. Combined with $|\lambda_t^{(k)}| \le 0.35 < 1$, the multiplicative increment satisfies:
   $$1 + \lambda_t^{(k)} \frac{Y_t - \mu_k}{d_k} \;\ge\; 1 - 0.35 \;=\; 0.65 \;>\; 0 \quad \text{identically.}$$
   Thus $W_0^{(k)} = 1$ and $W_t^{(k)} = \prod_{s=1}^t \bigl(1 + \lambda_s^{(k)} (Y_s - \mu_k)/d_k\bigr) > 0$ for all $t \ge 0$.
3. **Exact martingale property under every $P \in \mathcal{H}_{0,k}$:**
   $$\mathbb{E}_P\!\left[ W_t^{(k)} \;\middle|\; \mathcal{F}_{t-1} \right] = W_{t-1}^{(k)} \left( 1 + \frac{\lambda_t^{(k)}}{d_k} \underbrace{\mathbb{E}_P[Y_t - \mu_k \mid \mathcal{F}_{t-1}]}_{= 0 \text{ under } \mathcal{H}_{0,k}} \right) = W_{t-1}^{(k)}.$$
   Hence $(W_t^{(k)})_{t \ge 0}$ is an exact nonnegative test martingale under every $P \in \mathcal{H}_{0,k}$ (even under **adaptive / optional stopping** with respect to $\mathcal{F}_t$, provided the conditional law of $Y_t \mid \mathcal{F}_{t-1}$ stays equal to $\mu_k$!).
4. **Anytime-valid Intersection-Union Type-I Guarantee (Ville + Berger 1982):**
   Define the bank-rejection stopping time $\tau = \inf\{t \ge 1 : \min_{1 \le k \le K} W_t^{(k)} \ge 1/\alpha\}$. For ANY $P \in \mathcal{H}_0$, there exists at least one $k^* \in \{1, \dots, K\}$ with $P \in \mathcal{H}_{0,k^*}$. Because $\min_k W_t^{(k)} \le W_t^{(k^*)}$ pointwise:
   $$P(\tau < \infty) \;=\; P\!\left(\exists t \ge 1 : \min_{k} W_t^{(k)} \ge \frac{1}{\alpha}\right) \;\le\; P\!\left(\exists t \ge 1 : W_t^{(k^*)} \ge \frac{1}{\alpha}\right) \;\le\; \alpha,$$
   by Ville's maximal inequality! Zero Bonferroni penalty over $K$ models!

### 2.3 Four Mandatory Adversarial Caveats (Why Simulated `0.000`/`0.001` Is NOT a Universal Guarantee!)
1. **Finite simulation ≠ universal theorem:** Empirical `0.000` (`0.88`) and `0.001` (`0.18`) false-alarm rates over `1,000` streams of length `T=128` merely reflect finite-horizon conservativeness of fixed `bet_fraction = 0.35` under i.i.d. draws; the actual mathematical guarantee is $\le \alpha = 0.05$ over all stopping times **strictly within $\mathcal{H}_0$**.
2. **Adaptive observation / selective sampling breaks $\mathcal{H}_{0,k}$ if $Y_t$ depends on covariates $X_t$:** If an investigator adaptively chooses *which* contexts $X_t$ to audit (e.g., high-uncertainty contexts where even a valid model has lower accuracy $\mu_k(X_t) \neq \mu_k$), then $P(Y_t=1 \mid \mathcal{F}_{t-1}, X_t) \neq \mu_k$, invalidating the point-constant supermartingale unless $\mu_k$ is replaced by the **predictable context-conditional expectation** $\mu_k(X_t) \in \mathcal{F}_{t-1} \vee \sigma(X_t)$!
3. **Observational aliasing (`InstructionWorld` `excluded` & EA-007E2 `K4`) defeats ANY monitor on an unshifted channel:** As discovered in Section 1.2 above, in `InstructionWorld`'s `excluded` regime, `standard` stays `0.88`! Therefore, running this e-process on `standard` alone will have **power $\le \alpha$** on `excluded` — it can ONLY detect `excluded` if applied to **probe-outcome vs. verified-audit residuals** whose conditional distribution actually differs from all $k \in \mathcal{M}$!
4. **Latency under subtle drift:** Even when the channel *does* shift (`p = 0.72` vs `0.88`), detection power at `t = 64` is only `14.8%` (`61.5%` at `t = 128`, mean alarm `85.0`) — meaning substantial operational harm can accumulate before an e-process trips fallback!
