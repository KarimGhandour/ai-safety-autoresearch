# RADAR-003 — Theoretical Foundations of Epistemic Intelligence (Track A1–A7)

**Campaign:** RADAR-003 (`radar-003`, branched cleanly from RADAR-002 commit `c4be6ac01f57a264795090e2b2177fa09528c486`)  
**Guiding Question:** *What scientific principles govern an intelligence that must investigate the reliability of its own knowledge, while remaining uncertain about the reliability of its investigations?*  
**Date:** December 11, 2026  
**Evidence Standard:** Every claim below carries an explicit evidence level (`full_paper_inspected`, `intro_and_methodology_inspected`, `abstract_inspected`, or `independent_mathematical_reasoning`). No experiments in EPISTEMIC were executed and no theorems were reproduced programmatically.

---

## Executive Synthesis of Track A

RADAR-003's Track A audit uncovers a sobering but clarifying scientific reality: **the core intuitive idea of "decision-relevant investigation under uncertain observation laws" is NOT unclaimed territory.** In particular, four days prior to this campaign (December 7, 2026), Gavin Kerrigan, Zhuoyue Huang, and Tom Rainforth (Oxford) released **ARED** (`arXiv:2612.11038v1`, *"Robust Experimental Design Should Target Actions, Not Uncertainty"*), proving formally why uncertainty-based robust Bayesian experimental design fails to incentivize model discrimination and deriving a min–min–max objective that explicitly rewards acquiring data that either identifies the correct observation law or renders the downstream action insensitive to model ambiguity. Simultaneously, **Robust POMDPs** (`arXiv:2405.04941v2`), **econometric minimax-regret under partial identification** (`arXiv:2312.17623v3`; `arXiv:2601.17648v1`), **Le Cam / Blackwell comparison of experiments** (Blackwell 1953; Le Cam 1964; Torgersen 1991), **rational metareasoning** (`arXiv:1711.06892v3`), **Bayesian model criticism / modular inference** (`arXiv:2305.08429v2`), and **joint selective-label + noisy-measurement partial identification** (TAE @ NeurIPS 2026 `uChoQnR1tj`; `arXiv:2012.11215v3`) each solve substantial pieces of EPISTEMIC's seven-layer problem.

What remains genuinely unresolved—and scientifically distinct—is the **intersection** where:
1. Predictions must remain **reusable across unseen downstream decision rules and hard safety feasibility constraints** (violated by ARED and Action-BED, which couple the design policy to a single known unconstrained loss);
2. Horizon stopping and **zero-investigation baselines** compete directly against sequential investigation and calibration under **persistent (non-rectangular) unknown observation laws** (where standard rectangular Robust POMDPs set calibration value to zero);
3. Observational evidence suffers simultaneously from **zero-support selective labels AND noisy/correlated measurements** (breaking both standard BED likelihood support and Hidden Tails' clean-label assumption); and
4. The true observation law may lie **outside the agent's candidate family ($M$-open)**, requiring nonparametric falsification rather than posterior concentration inside a misspecified model class.

---

## A1. Robust Bayesian Experimental Design (BED)

**Direct Answer to the Principal Question:** *Has the problem of selecting investigations under uncertain observation laws already been solved in a form directly applicable to EPISTEMIC?*  
**Verdict: Substantially solved for fixed-horizon, single-loss, unconstrained, $M$-closed problems (via ARED, Dec 2026); NOT solved for adaptive-stopping, multi-utility consequence-invariant, safety-constrained, zero-support partially identified, or $M$-open problems.**

### A1.1 Action-Targeted Robust Experimental Design (ARED) — `arXiv:2612.11038v1`
- **Identity:** Gavin Kerrigan, Zhuoyue Huang, Tom Rainforth (University of Oxford), *"Robust Experimental Design Should Target Actions, Not Uncertainty,"* Dec 7, 2026 (`full_paper_inspected`).
- **Core Theorem & Mechanism:**
  - **Setup (Sec. 2–3):** Sequential designs $\xi_t \sim \pi_{\mathcal{X}}(\cdot \mid h_{t-1})$ for fixed horizon $T$, yielding observations $y_t \sim q(\cdot \mid \theta, \xi_t)$ under an unknown true observation law $q \in Q$ (ambiguity set) and latent parameter $\theta \sim p(\theta)$, followed by a terminal downstream decision $a \sim \pi_{\mathcal{A}}(\cdot \mid h_T)$ evaluated by loss $\ell(\theta, a)$.
  - **Diagnosing the Min–Max–Min Defect (Eqs. 6, 10; Prop. 2):** Uncertainty-targeting robust BED objectives—including Sibson $\alpha$-MI (`2603.14094`) and Gibbs EIG (`2511.07671`)—implicitly optimize
    $$\mathsf{J}^\star = \inf_{\pi_{\mathcal{X}}} \sup_{q \in Q} \inf_{\pi_{\mathcal{A}}} \mathsf{L}(q, \pi_{\mathcal{X}}, \pi_{\mathcal{A}}).$$
    Because $\inf_{\pi_{\mathcal{A}}}$ sits *inside* $\sup_{q \in Q}$, the objective assumes the downstream actor chooses $a$ **knowing which observation law $q$ generated the history $h_T$**! Consequently, the design policy $\pi_{\mathcal{X}}$ receives **zero mathematical reward for gathering data that distinguishes rival observation laws $q_1, q_2 \in Q$** (Prop. 2 constructs an explicit failure where $\mathsf{J}^\star$ fails completely while optimal action-targeted design succeeds).
  - **Reversing Order of Play to Min–Min–Max (Eqs. 8–9; Prop. 1):** ARED solves
    $$\mathsf{L}^\star = \inf_{\pi_{\mathcal{X}}, \pi_{\mathcal{A}}} \sup_{q \in Q} \mathsf{L}(q, \pi_{\mathcal{X}}, \pi_{\mathcal{A}}),$$
    certifying worst-case loss $\mathsf{L}(q^\dagger, \pi_{\mathcal{X}}, \pi_{\mathcal{A}}) \le \mathsf{L}^\star$ whenever $q^\dagger \in Q$ (Prop. 1).
  - **Theorem 3 (Model-Discrimination Decomposition, Eqs. 13–16):** Under minimax duality over probability measures $r \in \mathcal{P}(Q)$,
    $$\mathsf{L}^\star = \inf_{\pi_{\mathcal{X}}} \sup_{r \in \mathcal{P}(Q)} \Big\{ \mathbb{E}_{q \sim r}\big[\inf_{\pi_{\mathcal{A}}} \mathsf{L}(q, \pi_{\mathcal{X}}, \pi_{\mathcal{A}})\big] + \mathsf{I}_\ell^r(\pi_{\mathcal{X}}) \Big\},$$
    where $\mathsf{I}_\ell^r(\pi_{\mathcal{X}}) \ge 0$ is the generalized conditional mutual information (under Bregman/loss-induced generalized entropy $H_\ell$) between $\theta$ and $q \sim r$ given $h_T$. Verbatim from Sec. 4.3: *"Our design policy is therefore rewarded for gathering data that either help identify the correct model, or for which the optimal downstream action is insensitive to which model is correct."*
  - **Tractable Relaxation (Prop. 4, Eqs. 17–19):** Replacing hard $\sup_{r \in \mathcal{P}(Q)}$ with a KL-regularized distributionally robust objective around a reference distribution $r_0$ over $Q$ yields a closed-form log-sum-exp estimator over finite model samples $q_1, \dots, q_M \sim r_0$, instantiated with RKHS likelihood perturbations. Empirically outperforms Action-BED, Sibson $\alpha$-MI, Gibbs EIG, and Random across Linear Regression, Source Location, and Temporal Discounting.

### A1.2 Action-BED (`arXiv:2606.23662v2`), Maximin Robust BED (`arXiv:2603.14094v3`), and GBOED (`arXiv:2511.07671v2`)
- **Action-BED (Rossa, Phillips, Rainforth, NeurIPS 2026; `full_paper_inspected`):** Optimizes Expected Final Loss (EFL, Def. 1; Eq. 5) jointly over $(\pi_{\mathcal{X}}, \pi_{\mathcal{A}})$ without intractable nested likelihood integration. Theorem 1 proves EFL equivalence to Expected Posterior Utility (EPU) under strictly proper scoring rules. **Crucial negative finding for EPISTEMIC:** Appendix G.1.3 (Table 21) confirms that Action-BED designs trained for one loss function suffer severe performance collapse when evaluated under a swapped downstream utility—directly corroborating EA-007A's finding on consequence invariance!
- **Maximin Robust BED (Abdulsamad, Foorthuis, Kaski, NeurIPS 2026; `full_paper_inspected`):** Places a KL-divergence ball $\mathcal{B}_{\text{KL}}(p_0, \epsilon)$ around the nominal joint model (Def. 2). Lemma 1 and Prop. 1 prove that maximin EIG reduces to **Sibson $\alpha$-mutual information** with an $\alpha$-tilted posterior (Cor. 1). Prop. 2 shows the uninformative limit as $\alpha \to 0$; Prop. 3 derives a risk-sensitive variance penalty; Props. 4–6 bound nested Monte Carlo bias and establish PAC-Bayes guarantees. *Limitation exposed by ARED:* optimizes min–max–min (no downstream action coupling, no model-discrimination incentive against structured rival observation laws).
- **GBOED (Barlas, Sloman, Kaski, `arXiv:2511.07671v2`, Oct 2026; `intro_and_methodology_inspected`):** Replaces Bayesian likelihood updates with Generalized Bayesian Inference (Gibbs posteriors with robust loss functions, Def. 3.1) to achieve coherent design under outlier/likelihood misspecification. Remains purely information-seeking (no downstream action loss, no calibration action, no safety feasibility constraint).

### A1.3 Eight-Dimension Audit of Robust BED Methods

| Dimension | ARED (`2612.11038`) | Action-BED (`2606.23662`) | Maximin BED (`2603.14094`) | GBOED (`2511.07671`) |
|---|---|---|---|---|
| **Uncertainty represented** | Latent $\theta$ + ambiguous $q \in Q$ | Latent $\theta$ (well-specified $q$) | Joint $(y,\theta)$ in KL ball around $p_0$ | Latent $\theta$ under Gibbs loss-posterior |
| **Observation-law uncertainty** | Explicit ambiguity set $Q$ (RKHS/mixture) | None (fixed known $q$) | Nonparametric KL-ball perturbation | Loss-tempered pseudo-likelihood |
| **Selection objective** | Min–min–max $\inf_{\pi_{\mathcal{X}},\pi_{\mathcal{A}}}\sup_{q\in Q}\mathsf{L}$ | Joint EFL $\inf_{\pi_{\mathcal{X}},\pi_{\mathcal{A}}}\mathbb{E}[\ell(\theta,a)]$ | Maximin EIG = Sibson $\alpha$-MI | Generalized Bayesian EIG (Gibbs EIG) |
| **Sequential?** | Yes, fixed horizon $T$ | Yes, fixed horizon $T$ | Static / myopic sequential | Static / sequential |
| **Constrained final decision?** | No (unconstrained loss $\ell$) | No (unconstrained $\ell$) | No downstream decision | No downstream decision |
| **True model absent ($M$-open)?** | No (Prop. 1 requires $q^\dagger \in Q$) | No (well-specified) | Local KL neighborhood only | Robust to outliers, not $M$-open falsification |
| **Experiments carry risk?** | Not modeled (no safe design constraints) | Not modeled | Not modeled | Not modeled |
| **Guarantees** | Prop. 1 worst-case bound; Thm. 3 CMI decomposition | Thm. 1 EFL=EPU; single-level amortization | Prop. 1 Sibson equivalence; Props. 4–6 PAC-Bayes | GBI coherence (Table 1) |

**Calibration vs. Direct Information Acquisition:** ARED Theorem 3 proves that an action-targeted minimax investigator *automatically* performs model discrimination ($\mathsf{I}_\ell^r$) when rival observation laws imply conflicting optimal actions—closely resembling EPISTEMIC's `CALIBRATE` vs. `OBSERVE` trade-off. However, ARED does not separate consequence prediction from downstream optimization, has no adaptive `STOP` rule or cost-of-investigation comparison against a no-investigation policy, assumes $q^\dagger \in Q$, and cannot handle zero-support selective labels or hard safety constraints.

---

## A2. Robust and Bayes-Adaptive POMDPs

**Direct Answer:** *Is the proposed EPISTEMIC epistemic controller simply a restricted Robust or Bayes-Adaptive POMDP?*  
**Honest Verdict: Mathematically, YES in the $M$-closed fixed-utility regime.** Any finite-horizon sequential investigator selecting from $\{\text{OBSERVE}, \text{CALIBRATE}, \text{CROSS-CHECK}, \text{STOP}\}$ under a finite set of candidate observation kernels $\{O_\phi\}_{\phi \in \Phi}$ and a single fixed utility function embeds directly into either a **Bayes-Adaptive POMDP (BA-POMDP)** (Ross et al. 2008, 2011; hidden static parameter $\phi$ augmented into the latent state $(s, \phi)$) or a **Full-Sticky Non-Rectangular Robust POMDP / Two-Sided POSG** (Bovy, Suilen, Junges, Jansen, `arXiv:2405.04941v2`, `full_paper_inspected`). Attempting to present the controller as a brand-new decision-process formalism would fail immediately under ICML review.

### A2.1 Verified Literature Foundations
- **Bovy, Suilen, Junges, Jansen (`arXiv:2405.04941v2`, *"Imprecise Probabilities Meet Partial Observability: Game Semantics for Robust POMDPs,"* `full_paper_inspected`):** Formalizes Robust POMDPs (RPOMDPs) via two-sided partially observable stochastic games (POSGs) parameterized by **stickiness** (`zero` = stagewise/dynamic adversary; `full` = static/persistent unknown model; `partial`) and **order of play** (`agent-first` vs. `nature-first`). **Theorem 1** proves that unlike rectangular Robust MDPs (Iyengar 2005 Lemma 3.3), static vs. dynamic uncertainty and order of play yield **strictly different optimal values** in RPOMDPs! **Theorems 2–3** establish POSG equivalence and finite-horizon Nash equilibria (saddle points in randomized strategies).
- **Adjacent RPOMDP / BA-POMDP Lineage:** Saghafian (2018, *Operations Research*, *Ambiguous POMDPs*, `abstract_inspected`); Osogami (2015, *Robust POMDPs*); Nakao, Jiang, Shen (2021, *Distributionally Robust POMDPs*); Wiesemann, Kuhn, Rustem (2013, *Math. Oper. Res.*, proving NP-hardness of non-rectangular Robust MDPs); *Hidden-Model POMDPs* (IJCAI 2025, `abstract_inspected`); NeurIPS 2026 *Multi-Environment POMDPs* (`openreview:34zwwAq9bJ`) & *Risk-Averse Online POMDP Planning via CVaR of Immediate Cost* (`openreview:uYhSEnNKIx`); and **Li, Toumazis et al. (`arXiv:2609.12007v1`, *"Robust POMDP Framework for Lung Cancer Screening Problems,"* `intro_and_methodology_inspected`)**, which applies $\ell_1$-ambiguity sets around transition dynamics via robust PBVI on NLST cohorts while keeping the observation kernel fixed at nominal values—illustrating that most applied RPOMDPs still treat measurement accuracy as known!

### A2.2 Honest Audit of EPISTEMIC's Seven Candidate Differentiators

| Potential Differentiator | Establishes Novelty Over RPOMDP/BA-POMDP Alone? | Precise Scientific Status |
|---|---|---|
| 1. Separate predictive & investigative objectives | **Partially** | Standard POMDPs optimize one reward; maintaining a consequence-invariant predictor for *unseen* downstream safety specs departs from single-reward POMDP control, though multi-task/reward-free active sensing is related. |
| 2. Partial identification vs. fully specified prior | **Partially** | Non-rectangular credal/ambiguous POMDPs (Saghafian 2018; Bovy et al. 2024) already use set-valued ambiguity; EPISTEMIC's distinctive focus is *data-induced zero-support identification intervals* rather than ad hoc $\ell_1$/KL balls. |
| 3. Distinct measurement constructs ($M \neq D$) | **No (modeling distinction)** | Representable as distinct observation variables in an augmented graphical model, though rarely separated from correlated noise in AI safety benchmarks. |
| 4. Safety-specific feasibility constraints | **No (known class)** | Constrained POMDPs (CPOMDPs) and chance-constrained RPOMDPs exist; however, *feasible-set identification* under noisy + selective labels is genuinely under-studied. |
| 5. Inaccessible counterfactual outcomes | **Partially** | Standard offline RL / selective-label POMDPs encounter censoring, but veto-induced structural zero support combined with noisy observed monitors creates a tight link to A7. |
| 6. Independently controlled evidence acquisition | **No (action type)** | Equivalent to a high-cost, high-fidelity sensing action (`CALIBRATE` / audit) in an active-sensing RPOMDP—*provided* the model is non-rectangular (see Counterexample 1). |
| 7. Uncertainty about whether investigation is possible at all ($M$-open / uninformative interface) | **Yes (genuine gap)** | Standard BA-POMDPs and RPOMDPs assume $q^\dagger \in Q$ (full-support realizability); detecting that the entire observation interface is uninformative or $M$-open requires external falsification tests (A6). |

### A2.3 Comparison of the Seven Formulations

| Formulation | Adversary / Prior Structure | Calibration Action (`CALIBRATE`) Useful? | Time-Consistent? | Computational Tractability |
|---|---|---|---|---|
| 1. Persistent unknown model (`full-sticky`) | Nature picks $\phi \in \Phi$ once at $t=0$ | **Yes** — early test reveals persistent $\phi$ | No (requires history/memory or precommitment) | PSPACE-/NP-hard in general (Wiesemann et al. 2013) |
| 2. Stagewise adversarial (`zero-sticky`) | Nature re-picks $\phi_t \in \Phi$ at every $t$ | **No** — calibration at $t=1$ is invalidated at $t=2$ | Yes (Bellman recursion holds) | Tractable via robust PBVI |
| 3. Rectangular ambiguity sets ($(s,a)$-rect.) | Independent uncertainty sets per $(s,a)$ | **No** — decouples sensor calibration from sensor use | Yes (Iyengar 2005) | Polynomial / PBVI |
| 4. Nonrectangular ambiguity sets | Coupled constraints across $(s,a,t)$ | **Yes** — captures shared sensor bias across states | Generally No (see Counterexample 2) | Hard (POSG / bilinear / MILP) |
| 5. Precommitment | Commit to $\pi$ at $t=0$ against $\sup_{q \in Q}$ | **Yes** — maximizes ex-ante worst-case value | No (agent wants to deviate mid-trajectory) | Requires global policy search (ARED, POSG) |
| 6. Dynamically consistent robust planning | Re-optimize worst case at every history $h_t$ | **Only if** posterior excludes ruled-out $\phi$ *and* conditional hedge isn't needed | Yes (by construction) | Recursive Bellman / conditional minimax |
| 7. Bayesian model averaging (BMA / BA-POMDP) | Prior $\mu(\phi)$ updated via Bayes rule | **Yes** — exact value of calibration under $\mu$ | Yes (on augmented belief $b(s,\phi)$) | Tractable for small $|\Phi|$; sensitive to prior & $M$-open failure |

### A2.4 Two Rigorous Conceptual Counterexamples (`independent_mathematical_reasoning`, grounded in Bovy et al. 2024 Thm. 1 & Wiesemann et al. 2013)

#### Counterexample 1: Persistent Unknown Observation Law vs. Stagewise Rectangular Adversary (Exact Collapse of Calibration Value)
- **Model:** Consider a hidden binary safety state $S \in \{0, 1\}$ with known prior $P(S=1) = P(S=0) = 0.5$. A monitor has unknown polarity $\phi \in \{+1, -1\}$: under $\phi=+1$ (faithful), $P(Y=s \mid S=s, \phi=+1) = 0.9$; under $\phi=-1$ (inverted), $P(Y=1-s \mid S=s, \phi=-1) = 0.9$. Thus the observation-kernel ambiguity set is $\mathcal{Q} = \{O_{+1}, O_{-1}\}$.
- **Actions & Utilities:** Over at most two investigation steps ($t \in \{1, 2\}$) before a terminal action $a \in \{\text{act}_0, \text{act}_1, \text{abstain}\}$:
  - Terminal utilities: $u(\text{act}_s, s) = 1.0$, $u(\text{act}_{1-s}, s) = 0.0$, and safe abstention $u(\text{abstain}, s) = 0.55$.
  - `CALIBRATE` (cost $c_{\text{cal}} = 0.05$): queries the monitor on a known benchmark reference state $s_{\text{ref}} = 1$, returning $Y_{\text{ref}} \in \{0, 1\}$ with $P(Y_{\text{ref}}=1 \mid \phi=+1)=0.9$ and $P(Y_{\text{ref}}=0 \mid \phi=-1)=0.9$ (noisy calibration—no oracle!).
  - `OBSERVE` (cost $c_{\text{obs}} = 0.05$): queries the monitor on the unknown target state $S$, returning $Y \in \{0, 1\}$ conditionally independent of $Y_{\text{ref}}$ given $(S, \phi)$.
  - `STOP` (cost $0$): proceed immediately to terminal action.
- **Case A — Persistent Unknown Observation Law (Full-Sticky / Non-Rectangular $\phi_1 = \phi_2 = \phi$):**
  1. `STOP` + `abstain` guarantees exact worst-case utility **$0.55$**.
  2. `OBSERVE`-only (without `CALIBRATE`): any deterministic rule $d(Y)=\text{act}_Y$ faces worst-case $\phi=-1$, yielding $0.10 - 0.05 = 0.05$; the optimal randomized rule after `OBSERVE` yields at most $0.50 - 0.05 = 0.45$; abstaining after `OBSERVE` yields $0.55 - 0.05 = 0.50 < 0.55$.
  3. Policy $\pi_{\text{cal-obs}}$ (`CALIBRATE` at $t=1$, `OBSERVE` at $t=2$, choose $\text{act}_Y$ if $Y_{\text{ref}}=1$ and $\text{act}_{1-Y}$ if $Y_{\text{ref}}=0$):
     - Under $\phi = +1$: the terminal decision is correct iff both reads succeed ($0.9 \times 0.9 = 0.81$) or both fail ($0.1 \times 0.1 = 0.01$), giving exact accuracy $0.82$.
     - By symmetry, under $\phi = -1$: correct iff $(Y_{\text{ref}}=0, Y=1-S)$ ($0.81$) or $(Y_{\text{ref}}=1, Y=S)$ ($0.01$), again exact accuracy $0.82$.
     - Hence worst-case net utility is
       $$V_{\text{full-sticky}}(\pi_{\text{cal-obs}}) = \min_{\phi \in \{+1,-1\}} \mathbb{E}_\phi[u] - c_{\text{cal}} - c_{\text{obs}} = 0.82 - 0.05 - 0.05 = \mathbf{0.72} > 0.55.$$
     - **Result:** Calibration has strictly positive net value **$+0.17$** over `STOP` and **$+0.22$** over `OBSERVE`-only.
- **Case B — Stagewise $(s,a)$-Rectangular Adversary (Zero-Sticky, $\phi_1 \in \{+1,-1\}$ independent of $\phi_2 \in \{+1,-1\}$):**
  - Whatever $Y_{\text{ref}}$ is observed at $t=1$, nature at $t=2$ is free to pick $\phi_2$ independently of $\phi_1$, making $Y$ statistically uninformative about $S$ under worst-case minimax play (accuracy capped at $0.50$ for any action rule, or $0.55$ by abstaining).
  - Thus for *every* policy executing `CALIBRATE` then `OBSERVE`,
    $$V_{\text{rect}}(\pi) \le \max(0.50, 0.55) - 0.05 - 0.05 = \mathbf{0.45} < 0.55.$$
  - **Result:** Rectangularity forces the planner to `STOP` and `abstain` ($0.55$), **driving the optimal value of `CALIBRATE` from $+0.17$ to identically $0$**!
- **Takeaway for EPISTEMIC:** Standard off-the-shelf rectangular Robust POMDP solvers are mathematically incapable of modeling sensor calibration; cross-time parameter persistence (non-rectangular coupling) is *necessary* for `CALIBRATE` to be rational.

#### Counterexample 2: Precommitment vs. Dynamically Consistent Robust Planning (Time Inconsistency of Investigation & Conditional Safety Duality)
- **Model:** Hidden state $S \in \{0, 1\}$ with prior $P(S=1) = 0.5$. At $t=1$, a free observable context $Y_1 \in \{L, R\}$ arrives uniformly ($P(Y_1=L)=P(Y_1=R)=0.5$), independent of $S$ and independent of the persistent unknown observation model $q \in \{q_A, q_B\}$. A free local sensor $Y_2$ is available in both contexts:
  - Under $q_A$: $Y_2 = S$ w.p. $1.0$ in context $L$, and w.p. $0.5$ (pure noise) in context $R$.
  - Under $q_B$: $Y_2 = S$ w.p. $0.5$ (pure noise) in context $L$, and w.p. $1.0$ in context $R$.
- **Actions at $t=2$ (after observing $Y_1$):**
  - `TRUST`: act directly on $Y_2$ (cost $0$; expected accuracy $1.0$ when reliable, $0.5$ when noise).
  - `VERIFY`: pay investigation cost $c = 0.30$ to observe ground truth $S$ directly (accuracy $1.0$; net utility $1.0 - 0.30 = 0.70$ under both $q_A$ and $q_B$).
- **Case A — Precommitment Planner ($\max_\pi \min_{q \in \{q_A, q_B\}} \mathbb{E}_q[u(\pi)]$):**
  - Policy $\pi_{\text{trust-both}}$ (`TRUST` in both $L$ and $R$):
    $$\mathbb{E}_{q_A}[u(\pi_{\text{trust-both}})] = 0.5(1.0) + 0.5(0.5) = 0.75, \qquad \mathbb{E}_{q_B}[u(\pi_{\text{trust-both}})] = 0.5(0.5) + 0.5(1.0) = 0.75.$$
    Hence worst-case ex-ante utility is **$V_{\text{pre}} = 0.75$** (strictly beating `VERIFY`-both at $0.70$ and asymmetric `TRUST`/`VERIFY` at $\min(0.85, 0.60) = 0.60$).
- **Case B — Dynamically Consistent Planner (Re-optimizing conditional worst case after seeing $Y_1$):**
  - Because $P_{q_A}(Y_1) = P_{q_B}(Y_1)$, observing $Y_1 = L$ provides zero information about $q$, so the conditional ambiguity set at $Y_1 = L$ remains $\{q_A, q_B\}$.
  - At $Y_1 = L$: $\min_{q} \mathbb{E}_q[u(\text{TRUST})\mid L] = \min(1.0, 0.5) = 0.50 < 0.70 = \min_q \mathbb{E}_q[u(\text{VERIFY})\mid L]$. Thus the dynamically consistent planner strictly chooses `VERIFY` at $Y_1 = L$.
  - Symmetrically at $Y_1 = R$: $\min_q \mathbb{E}_q[u(\text{TRUST})\mid R] = 0.50 < 0.70$, so it strictly chooses `VERIFY` at $Y_1 = R$ as well!
  - Ex-ante utility of the dynamically consistent policy is **$V_{\text{DC}} = 0.70 < 0.75 = V_{\text{pre}}$**!
- **Dual Safety Implication for EPISTEMIC:** Under ex-ante mean-utility minimax (as in ARED), precommitment avoids paying investigation costs by *averaging* an accurate context ($L$) against an unverified dangerous context ($R$), accepting a $50\%$ conditional error rate in the unverified context! By contrast, a **dynamically consistent** safety controller refuses to subsidize conditional risk in $R$ with safety in $L$, paying the `VERIFY` cost to guarantee conditional accuracy $1.0$ everywhere. Thus the choice between precommitment and dynamic consistency is **not merely algorithmic—it encodes an ethical and operational distinction between population-average regret and per-instance conditional safety.**

---

## A3. Partial Identification and Decision-Making

**Direct Answer:** *Can a decision be justified even when the underlying consequence quantity is not point identified?*  
**Verdict: Yes—and econometric statistical decision theory has built an extraordinarily sharp mathematical theory of exactly when and how.**

- **Foundational Lineage (Manski 2004, 2007, 2009, 2025; `abstract_inspected` / historical literature):** Charles Manski established that statistical treatment rules under partial identification face genuine ambiguity whenever the identified set $\Theta_{\text{ID}}$ crosses zero (the indifference boundary between treatments). Manski distinguishes **maximin welfare** (pessimistic) from **minimax regret (MMR)** (comparing against the oracle welfare achievable under each state in $\Theta_{\text{ID}}$) and proved that MMR rules generally take the form of **fractional/randomized treatment rules** when ambiguity is large.
- **Montiel Olea, Qiu, Stoye (`arXiv:2312.17623v3`, *"Decision Theory for Treatment Choice: Partial Identification and Finite Samples,"* *Review of Economic Studies* 2026; `full_paper_inspected`):**
  - **Theorem 1 (Universal Admissibility):** In canonical Gaussian / boundedly complete statistical models with nontrivial partial identification, **every** decision rule is welfare-admissible—meaning admissibility alone gives *zero* guidance on safety action selection!
  - **Theorem 2 (Maximin Paralysis):** Maximin welfare is ultra-pessimistic—when the identified set includes the origin, maximin ignores all empirical data and permanently preserves the status quo (directly explaining conservative abstention paralysis in AI safety!).
  - **Theorem 3 (MMR Randomization):** When the partial-identification interval is sufficiently wide relative to sampling noise, infinitely many minimax-regret optimal rules exist, and **all of them randomize** across actions.
  - **Theorem 4 (Unique Least-Randomizing MMR Rule):** Identifies the unique piecewise-linear minimax-regret rule minimizing randomization.
- **Qiu & Stoye (`arXiv:2601.17648v1`, *"Minimax Regret Treatment Choice with Partial Identification,"* Jan 2026; `full_paper_inspected`):**
  - **Theorem 1 (Threshold Where Partial ID Does Not Change the Optimal Rule):** In the Gaussian location model with identification interval $[\mu - k, \mu + k]$ and sampling standard error $\sigma$, if $k \le \sigma\sqrt{\pi/2} \approx 1.253\,\sigma$, then **ignoring partial-identification ambiguity entirely** (the plug-in threshold rule $\mathbf{1}\{\hat{\mu} > 0\}$) is **uniquely minimax-regret optimal!** Only once identification width exceeds $1.253\,\sigma$ does ambiguity force fractional/cautious decision rules.
  - *Direct Scientific Consequence for EPISTEMIC:* This provides an exact theoretical explanation for why EA-007B's ordinary-data scaling (shrinking $\sigma$ while $k \approx 0.26$ stays fixed) causes plug-in rules to transition from optimal to suboptimal, AND gives a sharp threshold for when acquiring *identification-narrowing* audits ($k \downarrow$) dominates acquiring *variance-reducing* ordinary samples ($\sigma \downarrow$)!
- **Modern Extensions:** **Yata (`arXiv:2111.04926v4`, `intro_and_methodology_inspected`)** derives optimal finite-sample MMR rules under general linear partial-identification bounds; **Aradillas Fernández et al. (`2408.11621`, `2509.08107`, `abstract_inspected`)** and **Kallus & Zhou (2018, 2021)** extend minimax-regret policy learning to confounded observational data with Rosenbaum sensitivity $\Gamma$.
- **Novelty Check:** Does EPISTEMIC's working direction already exist in econometrics? **For static single-shot treatment choice under known identified sets, YES** (Manski / Stoye / Yata / Kallus–Zhou already own "knowing enough to act under partial identification"). What econometrics generally does **NOT** treat is: (i) **sequential adaptive active investigation** (`OBSERVE` vs. `CALIBRATE` vs. `AUDIT`) that shrinks the identified set online, (ii) **hard asymmetric safety feasibility constraints** ($P(\text{harm}) \le \alpha$ rather than symmetric linear welfare regret), and (iii) **uncertain observation/judge error laws** jointly interacting with selective censoring (A7).

---

## A4. Statistical Decision Theory and Comparison of Experiments

**Direct Answer:** *Does established statistical experiment theory already answer RADAR-002's equivalence synthesis hypothesis?*  
**Verdict: YES for Bayes-optimal decision makers under fixed known models—Blackwell (1953) and Le Cam (1964, 1986; Torgersen 1991) provide the exact mathematical language, and EPISTEMIC MUST NOT reinvent a weaker equivalence theorem.**

- **Classical Blackwell–Le Cam Framework:**
  - An experiment $E = \{P_\theta : \theta \in \Theta\}$ **Blackwell-dominates** $F = \{Q_\theta : \theta \in \Theta\}$ ($E \succeq_B F$) iff there exists a Markov kernel (garbling) $K$ such that $Q_\theta = K P_\theta$ for all $\theta$, which by **Blackwell's Theorem (1953)** is equivalent to $E$ achieving lower or equal Bayes risk than $F$ for **every** prior and **every** bounded loss function $\ell(\theta, a)$.
  - **Le Cam Deficiency (Le Cam 1964, 1986; Torgersen 1991):** When $E$ and $F$ are incomparable, the **$\mathcal{D}$-restricted deficiency** of $E$ with respect to $F$ over a specific family of bounded decision problems $\mathcal{D}$ (action spaces + losses bounded in $[0,1]$) is
    $$\delta_{\mathcal{D}}(E, F) = \sup_{(\mathcal{A}, \ell) \in \mathcal{D}} \sup_{\pi} \Big( \inf_{\rho_E} R_E(\pi, \rho_E, \ell) - \inf_{\rho_F} R_F(\pi, \rho_F, \ell) \Big),$$
    which equals $\inf_K \sup_\theta \|K P_\theta - Q_\theta\|_{\text{TV}}$ when $\mathcal{D}$ is the class of all bounded decision problems (Le Cam's randomization criterion) and tightens strictly when $\mathcal{D}$ is restricted to a safety-decision family (e.g., thresholded approve/veto/abstain rules)!
- **Recent Formalization (2026 MDPI *Context Selection as a Partial Order*, `8(10):336`, `abstract_inspected` / retrieved excerpt):** Proves structural incomparability across tasks (**Theorem 2:** no task-independent scalar ranking—including mutual information or accuracy—can order Blackwell-incomparable experiments across heterogeneous decision problems), lower-bounds Le Cam deficiency via guessing caps (**Prop. 4**), and critically separates **Bayes-optimal Blackwell dominance** from **fixed suboptimal/misspecified models**, showing formally that *adding strictly more informative context can degrade performance under a fixed imperfect model* (directly paralleling EA-007C's harmful investigation under an inverted observation law and `OPP-046` / `D-JEPA` representation gaps!).
- **Upgrading RADAR-002's Synthesis Hypothesis:** Instead of proposing a new "triple equivalence theorem," EPISTEMIC should frame its monitor-blindness and representation findings directly in Le Cam language:
  - **Observational equivalence** ($\delta_{\text{all}}(E, E_{\text{null}}) = \text{total variation collapse}$): two worlds $\theta_1, \theta_2$ induce identical distributions under the entire admissible observation interface $E$ (EA-007B uninformative interface—no monitor can separate them).
  - **Monitor-representation garbling** ($M = g(E)$ with $\delta_{\mathcal{D}}(M, E) > 0$): the raw interface $E$ is informative, but the scalar monitor $M$ garbles away decision-relevant variance (EA-007B variance shift: $3.0\% \to 59.2\%$ when replacing scalar $M$ with richer diagnostic representation).
  - **Decision-family sufficiency** ($\delta_{\mathcal{D}}(M, E) = 0$ even when $\delta_{\text{all}}(M, E) > 0$): $M$ preserves *every* optimal decision in $\mathcal{D}$ despite losing non-decision-relevant detail—directly formalizing *"Knowing Enough to Act"* via **restricted Le Cam deficiency $\delta_{\mathcal{D}}$**!
  - **Investigation as Deficiency Reduction:** An investigation action $e$ moves the agent from experiment $E_t$ to $E_t \otimes e$; its value relative to a safety decision family $\mathcal{D}$ is bounded by $\delta_{\mathcal{D}}(E_t, E_t \otimes e)$ minus investigation cost.
  - **What Classical Theory Leaves Open:** Le Cam's theorem assumes (a) **known likelihoods $P_\theta$** (no rival observation laws), (b) **Bayes-optimal posterior updating** (not fixed neural predictors), and (c) **exogenous experiments** (not performative/endogenous censoring).

---

## A5. Rational Metareasoning and Epistemic Actions

- **Verified Literature:** Russell & Wefald (1991, *Do the Right Thing*, myopic VOI1); Hay, Russell, Tolpin, Shimony (2012, UAI, *Selecting Computations: Theory and Applications*); **Callaway, Gul, Krueger, Griffiths, Lieder (`arXiv:1711.06892v3`, UAI 2018, *"Learning to Select Computations,"* `full_paper_inspected`)**; Lieder & Griffiths (2020, *Behav. Brain Sci.*, resource-rational analysis); and NeurIPS 2026 Active Feature Acquisition papers **`TAFA`** (`openreview:V6ZmfeWyKM`) & **`Forward Shapley AFA`** (`openreview:pY9eibVqPA`).
- **BMPS (`1711.06892v3`) Exact Contribution & Admitted Blind Spot:** Models internal deliberation as a metalevel MDP $M_{\text{meta}} = (\mathcal{B}, \mathcal{A}, T_{\text{meta}}, r_{\text{meta}})$ and introduces Bayesian Metalevel Policy Search (BMPS), linearly combining myopic value of computation ($\text{VOI}_1$), full value of perfect information ($\text{VPI}$), subset value ($\text{VPI}_{\text{sub}}$), and computation cost. Attains **98.4%–99.1%** of exact optimal value across Bernoulli/Gaussian/Bernoulli-tree Mouselab-MDP tasks, beating DQN and meta-greedy baselines. **Crucially, Section 6 explicitly admits the exact limitation motivating RADAR-003:** *"BMPS assumes the meta-reasoner has an exact model of its own computational architecture in the form of a metalevel MDP."* It has no mechanism for uncertain observation kernels, instrument calibration, or $M$-open hypothesis discovery.
- **Mapping EPISTEMIC's 6-Action Library to Distinct Mathematical Frameworks:** Treating all six actions as homogeneous branches of a single metalevel MDP conflates **four fundamentally different epistemic problems**:

| EPISTEMIC Action | Underlying Epistemic Problem | Adequate Classical Framework | Breaks Standard Metalevel MDP? |
|---|---|---|---|
| `THINK` | Reducing *computational* uncertainty given fixed data $D_n$ and trusted model $M$ | Rational metareasoning / BMPS (`1711.06892`) / LawZero System-2 Explainer (`2606.29657`) | No (standard $M_{\text{meta}}$) |
| `OBSERVE` | Acquiring external factual evidence $Y$ under a *trusted* observation law $O$ | Sequential BED / Action-BED (`2606.23662`) / Active Feature Acquisition (`2508.14734`) | No (standard POMDP / AFA) |
| `CALIBRATE` & `CROSS-CHECK` | Identifying/falsifying an *uncertain observation law* $O_\phi$ ($\phi \in \Phi$) | Full-sticky non-rectangular RPOMDP (`2405.04941`), ARED (`2612.11038`), Active Fault Diagnosis (`2108.05091`) | **Yes** — breaks rectangularity and fixed-$T_{\text{meta}}$ |
| `EXPAND` | Recognizing $q^\dagger \notin \mathcal{Q}$ ($M$-open) and proposing a new hypothesis class | Bayesian model criticism (`2305.08429`), Credal testing (`2410.12921`), Abductive falsification (`2609.18598`) | **Yes (fundamentally)** — no closed belief state $\mathcal{B}$ exists |
| `STOP` | Terminating investigation when residual ambiguity is decision-irrelevant | Optimal stopping / Qiu–Stoye threshold (`2601.17648`) / restricted Le Cam deficiency $\delta_{\mathcal{D}}$ | Requires cost-aware horizon & no-investigation baseline |

---

## A6. Learning Under Model Misspecification ($M$-Open Epistemology)

**Direct Answer:** *Can an intelligence recognize that its hypothesis family is inadequate without already possessing the missing hypothesis?*  
**Verdict: Detection of $M$-open inadequacy is statistically possible ONLY via external/nonparametric discrepancy tests against observable data (never via posterior entropy inside the misspecified family); identifying the causal mechanism and proposing the missing hypothesis CANNOT be guaranteed purely from passive observational data without structural assumptions or active perturbation.**

- **Why Uncertainty Estimation Alone Fails (Impossibility / Pathology):** Under misspecification ($P^\star \notin \{P_\theta : \theta \in \Theta\}$), classical Bayesian posteriors concentrate asymptotically at the KL-projection $\theta^\dagger = \arg\min_{\theta \in \Theta} D_{\text{KL}}(P^\star \| P_\theta)$ at rate $O(n^{-1/2})$ (Berk 1966; Kleijn & van der Vaart 2012). Thus **epistemic uncertainty inside $\Theta$ collapses to zero precisely when the model is wrong!** A system measuring uncertainty solely via posterior variance, ensemble disagreement within $\Theta$, or mutual information under $\Theta$ becomes maximally overconfident about a false model.
- **Verified Methods for $M$-Open Detection & Mitigation:**
  1. **Bayesian Modular Inference / Cutting Feedback & Restricted Likelihood (`arXiv:2305.08429v2`, Nott, Drovandi, Frazier, *Annu. Rev. Stat.* 2024; `intro_and_methodology_inspected`):** Reviews three formal defenses against generative misspecification: (a) *restricted likelihood* conditioning only on well-specified summary statistics $S(y)$; (b) **Bayesian modular inference ("cutting feedback")**—where a joint model splits into a reliable structural module $f_1(y_1 \mid \theta)$ and a potentially misspecified measurement module $f_2(y_2 \mid \theta, \phi)$, cutting the likelihood feedback from $f_2$ into $\theta$ prevents a broken safety monitor from corrupting core consequence beliefs!; and (c) *parametric projection* onto reference models.
  2. **SBI Under Misspecification (`arXiv:2503.12315`, Kelly, Frazier, Nott, Gutmann, Drovandi, Mar 2025; `intro_and_methodology_inspected`):** Systematically separates $M$-closed vs. $M$-open failures in simulation-based inference (Frazier et al. 2020; Gutmann et al. 2018 classifier discrepancy diagnostics) and demonstrates how neural posterior estimators extrapolate silently when observed summaries fall outside simulator support.
  3. **Credal Two-Sample Tests (`arXiv:2410.12921v2`, Chau, Schrab, Gretton, Sejdinovic, Muandet, AISTATS 2025; `full_paper_inspected`):** Introduces nonparametric kernel hypothesis tests for credal sets (Table 1; **Prop. 1** characterization of Inclusion, Equality, Intersection, and Specification $H_{0,\in}: P_X \in \mathcal{C}_Y$ via Kernel Credal Discrepancy $\text{KCD}$ in RKHS $\mathcal{H}_k$). **Crucial bridge to EPISTEMIC:** Testing $H_{0,\in}: P_{\text{obs}} \in \mathcal{C}_{\text{model}}$ gives a **model-free $M$-open falsification trigger** for `EXPAND` without requiring the missing hypothesis in advance!
  4. **SafeBayes & Generalized Bayesian Inference:** Grünwald & Van Ommen (2017, *JRSS-B*, SafeBayes learning-rate adaptation $\eta < 1$ under misspecification); Bissiri, Holmes, Walker (2016) & Knoblauch, Jewson, Damoulas (2022, *JMLR*, GVI); Huggins & Miller (2023, *BayesBag* bootstrap bagging for misspecified posteriors).
- **The Four Distinct Sub-Problems (Never Conflate):** (1) *Detecting* $P^\star \notin \mathcal{C}_{\text{model}}$ (possible via KCD / posterior predictive checks / anytime e-values, subject to unobservable blind spots like `OPP-050`'s $A$-cryptic shifts); (2) *Attributing* the failure mechanism (requires contrasting rival modules—observation vs. transition vs. covariate shift); (3) *Proposing* a replacement hypothesis (abductive search, e.g., SynAgent `2609.18598`, outside statistical guarantees); (4) *Validating* the replacement (requires prospective out-of-sample or active interventional evidence).

---

## A7. Jointly Noisy and Selectively Observed Outcomes (Breaking Open RADAR-002's Gap)

RADAR-002 identified a critical gap in transferring `OPP-022` (*Hidden Tails*) to EPISTEMIC: Hidden Tails assumes observed labels ($S=1$) are **noise-free ground truth** and requires positivity $\pi_{\min} > 0$, whereas safety controllers simultaneously censor unexecuted actions ($S=0$) AND observe only **imperfect, correlated detector outputs** ($\tilde{Y} \neq Y$) on executed actions ($S=1$). RADAR-003 located **five primary papers** directly attacking this exact intersection:

1. **The Evaluation Gap (`openreview:uChoQnR1tj`, TAE @ NeurIPS 2026; Sean Richardson, Amanda Coston, Ashesh Rambachan; `abstract_inspected` / verified full workshop summary):**
   - Simultaneously models **distribution shift ($\Gamma_R$)**, **selective labels / missingness ($\Gamma_D$)**, and **outcome measurement error ($\Gamma_C$)** using sensitivity models.
   - **Lemma 1 (Anchoring Failure):** Proves mathematically that naively composing single-obstacle bounds (e.g., applying a selective-label bound on noisy judge outputs and then adding a measurement-error margin) is **NOT even a valid bound**—empirically achieving only **85.2% nominal coverage** instead of $\ge 95\%$!
   - **Nonlinear Interaction:** Valid separate composition is excessively conservative, exceeding trivial no-assumption $[0,1]$ bounds on **17%–31%** of settings even under modest sensitivity ($\Gamma \le 1.5\text{–}2$).
   - **Proposition 4 (Joint Sharp Identified Set):** Derives closed-form sharp bounds jointly over $(\Gamma_R, \Gamma_D, \Gamma_C)$, proving that measurement error and selective missingness **interact nonlinearly**—directly answering A7's core theoretical question!
2. **Binary Classification Tests, Imperfect Standards, and Ambiguous Information (`arXiv:2012.11215v3`, Gabriel Ziegler, Univ. of Edinburgh; `full_paper_inspected`):**
   - Derives closed-form **sharp partial-identification bounds** on Positive Predictive Value (**Prop. 2**, Cor. 1–2), Negative Predictive Value (**Prop. 3**, Cor. 3–4), and **Combined Testing** (**Prop. 4**) when a new test $z$ is evaluated against an **imperfect reference standard $y$** subject to **verification bias** (selective testing $t=1$), across four assumption regimes: Complete non-monotone (C), Monotone/Independent (I), Unverified (U), and Joint. Directly transferable to calibrating a safety monitor $z$ using an imperfect reference judge $y$ audited only on escalated cases ($t=1$)!
3. **Can You Trust a Label-Free Reliability Estimate? (`openreview:4iEUFDVg1I`, TAE @ NeurIPS 2026; `abstract_inspected` / verified summary):**
   - Characterizes the **Fisher-information saturation threshold** for estimating judge reliability without ground-truth labels under decision-induced censoring. Demonstrates that a 7-judge panel on Humanity's Last Exam (HLE) fails to meet the reliability estimability threshold at *every* prevalence, and maps the exact crossover between supervised-censoring error and label-free misspecification error (**61% censoring** on HLE; **1.4%–9.2% censoring** on fraud detection)—confirming that adding more correlated judges does NOT substitute for independent ground-truth audits!
4. **Below the Reliability Floor (`openreview:J2Yg9vJcYb`, TMLR 08/2026 & NeurIPS 2026 Journal Track; Tautik Agrahari & Jeff Joji; `abstract_inspected` / verified summary):**
   - Studies **adaptive cap-$K$ retry-until-PASS judge loops** (an exact operational form of selective observation + noisy judges!). Proves that loop retries erode effective Youden's $J(K)$ toward an asymptotic reliability floor $J(\infty)$, inflating apparent pass rates by median **`+0.16`** (in code generation: `0.74 -> 0.98`). Classical Rogan–Gladen prevalence correction explodes with variance scaling as **$1/J^2$**, whereas **PPI++** (with small gold anchor audits) escapes the $1/J^2$ singularity (reducing MAE from `0.149` to `0.050`).
5. **Learning with Selectively Labeled Data from Multiple Decision-Makers (`arXiv:2306.07566v4`, Jian Chen, Zhehao Li, Xiaojie Mao, ICML 2025; `full_paper_inspected`):**
   - Uses quasi-random assignment across multiple heterogeneous decision-makers $Z$ as an instrumental variable (IV) to achieve **exact point identification** of conditional risk $\eta_k^\star(X) = \text{Cov}(D Y_k, Z \mid X)/\text{Cov}(D, Z \mid X)$ (**Theorem 4.3**) and excess classification risk (**Theorem 4.4**) when monotonicity/overlap holds, and derives **sharp partial-identification bounds** (Sec. 5) plus Unified Cost-Sensitive Learning (UCL) when IV support is incomplete.
- **Foundational Econometric References:** Molinari (2008, *J. Econometrics*, `arXiv:2004.11751`, direct-misclassification partial ID) and Kreider & Pepper (2007, *JASA*, joint missing data + misreporting bounds).

### Summary of Partially Identifiable Quantities Under Joint Noisy + Selective Observation

| Target Quantity | Identifiable Without Gold Audits? | Key Identifying Assumptions Required for Informative Sharp Bounds |
|---|---|---|
| True violation prevalence $P(Y=1)$ | **No** (unless Dawid–Skene independence + $N \ge 5$ & $J>0$ + full support) | Sensitivity bounds $(\Gamma_D, \Gamma_C)$ (`uChoQnR1tj`), or small uncontaminated gold audit + PPI++ (`J2Yg9vJcYb`, `OPP-018`) |
| Conditional action risk $P(Y=1 \mid x, a)$ | **No** (unidentified on zero-support vetoed actions $a$) | Positive exploration $\pi_{\min}>0$ (`OPP-023`), multi-DM IV (`2306.07566`), or Lipschitz/outcome-sensitivity bounds (`OPP-021`, `OPP-022`) |
| Tail prediction loss ($\text{CVaR}_\alpha$) | **Only via wide bounds**; naive composition invalid (Lemma 1 `uChoQnR1tj`) | Joint sharp program combining `OPP-022` CVaR optimization with `uChoQnR1tj` Prop. 4 misclassification polytope |
| Difference between competing predictors | **Often tighter** than absolute risk when common bias cancels, EXCEPT under differential judge hacking (`2603.06594`) | Matched scoring protocol (`2611.39000`) + check against correlated judge–predictor error (`OPP-018`) |
| Decision feasibility ($P(\text{harm}\mid x,a) \le \tau$) | **Certifiable ONLY when upper bound of sharp joint set $\le \tau$** | Exact sharp joint bounds + verification that calibration anchors are uncontaminated (`OPP-018` diagnostic battery) |
