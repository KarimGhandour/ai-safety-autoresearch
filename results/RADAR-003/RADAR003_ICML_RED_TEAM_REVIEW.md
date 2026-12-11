# RADAR-003 — Independent ICML 2027 Novelty Audit & Expert Red-Team Review

**Campaign:** RADAR-003  
**Audited Working Title:** *"Knowing Enough to Act: Decision-Relevant Investigation under Partial Identification"*  
**Target Venue:** ICML 2027 Main Track (Abstract: Jan 14, 2027 AoE; Full Paper: Jan 22, 2027 AoE)  
**Reviewer Stance:** Strictly adversarial, independent senior ICML Area Chair / Reviewer. **Do NOT assume this working title corresponds to a novel or publishable paper.**

---

## 1. Executive Verdict — Immediate Threat Assessment

**Brutally Honest Verdict:** Submitted under its current broad conceptual framing—*"a predictive safety system should distinguish decision-relevant from decision-irrelevant uncertainty, acquire evidence selectively to resolve consequential ambiguity, and account for uncertainty about its own acquisition mechanism"*—the paper faces an **unacceptably high risk of Weak Reject / Reject at ICML 2027 due to direct novelty collisions** across four active literatures, most acutely from a paper released **four days ago**:

### The Five Strongest Novelty Collisions (Ranked by Lethality)

1. **CRITICAL COLLISION #1 — ARED (`arXiv:2612.11038v1`, Kerrigan, Huang, Rainforth, Oxford, Dec 7, 2026):**
   - *Exact collision:* Proves mathematically why uncertainty-based robust BED fails to incentivize model discrimination (Prop. 2) and proves via **Theorem 3** that min–min–max action-targeted design rewards gathering data *"that either help identify the correct model, or for which the optimal downstream action is insensitive to which model is correct."* That sentence is almost word-for-word EPISTEMIC's provisional pitch!
   - *Survival condition:* EPISTEMIC **must cite ARED on page 1** and prove/demonstrate **exact regimes where ARED fails or does not apply**: (i) **consequence invariance / reuse across unseen downstream decision rules & safety thresholds** (where ARED/Action-BED's single-loss coupling collapses, cf. Action-BED App. G.1.3 Table 21 & EA-007A), (ii) **adaptive stopping (`STOP`) against a zero-investigation baseline** (ARED fixes horizon $T$), (iii) **hard safety feasibility constraints & zero-support partial identification** (ARED requires full generative sampling $r_0$ over $Q \ni q^\dagger$), and (iv) **$M$-open falsification ($q^\dagger \notin Q$)**.
2. **CRITICAL COLLISION #2 — Econometric Partial Identification & Decision Theory (`Montiel Olea, Qiu, Stoye 2312.17623v3`, *REStud* 2026; `Qiu & Stoye 2601.17648v1`, Jan 2026; Manski 2004–2025):**
   - *Exact collision:* The phrase *"Knowing Enough to Act under Partial Identification"* is literally the central theorem of statistical treatment choice under partial identification—and Qiu & Stoye (Jan 2026, Thm. 1) already prove the exact threshold ($k \le \sigma\sqrt{\pi/2}$) where partial identification does not even change the optimal decision!
   - *Survival condition:* Distinguish static single-shot welfare regret from **sequential active auditing / investigation that shrinks the identified set online under hard safety constraints and noisy measurement laws**.
3. **HIGH COLLISION #3 — Full-Sticky Non-Rectangular Robust POMDPs / Two-Sided POSGs (`Bovy et al. 2405.04941v2`; `Saghafian 2018`; `BA-POMDP` Ross et al. 2008):**
   - *Exact collision:* Any $M$-closed sequential controller choosing `{OBSERVE, CALIBRATE, STOP}` under finite rival observation laws is mathematically a special case of a full-sticky non-rectangular RPOMDP or BA-POMDP.
   - *Survival condition:* Never claim a new decision-process formalism; instead **use Counterexamples 1 & 2** to show why standard rectangular RPOMDPs fail calibration and why precommitment vs. dynamic consistency creates a genuine mean-utility vs. conditional-safety trade-off!
4. **HIGH COLLISION #4 — Active Fault Diagnosis (`Heirung & Mesbah 2019`; `Raimondo et al. 2016`; `Tzortzis & Polycarpou 2108.05091v1`):**
   - *Exact collision:* Control theory already separates dangerous plant states from faulty sensors via active probing inputs under hard safety chance constraints!
   - *Survival condition:* Cite AFD explicitly as the dynamical-systems parent of `CALIBRATE` and show how discrete/high-dimensional predictive safety under selective labels & contaminated judges differs from state-space physical fault isolation.
5. **HIGH COLLISION #5 — Joint Noisy + Selective Labels (`The Evaluation Gap`, Richardson, Coston, Rambachan, TAE @ NeurIPS 2026 `uChoQnR1tj`; `Ziegler 2012.11215v3`; `Agrahari & Joji J2Yg9vJcYb`):**
   - *Exact collision:* Joint sharp partial identification under selective labels AND noisy measurements already exists for static evaluation (`uChoQnR1tj` Prop. 4; `2012.11215` Props. 2–4).
   - *Survival condition:* Build *directly on top of* `uChoQnR1tj` / `OPP-022` / `OPP-018` rather than reinventing single-obstacle bounds, focusing on **active sequential audit allocation + operational safety feasibility + anchor contamination diagnostics**.

---

## 2. Nine-Class Claim Taxonomy (Enforcing Strict Epistemic Hygiene)

Before drafting a single paragraph of the ICML manuscript, every candidate statement in EPISTEMIC must be sorted into one of nine strict claim classes:

| # | Claim Class | Concrete EPISTEMIC Examples | Permissible Manuscript Framing |
|---|---|---|---|
| **1** | **Established Classical Theorem (External)** | Blackwell–Le Cam deficiency; Montiel Olea–Qiu–Stoye Thms. 1–4; Qiu–Stoye $k \le \sigma\sqrt{\pi/2}$; Bovy et al. RPOMDP stickiness Thm. 1; ARED Thm. 3; `uChoQnR1tj` Lemma 1 & Prop. 4; `OPP-018` Cor. 1; `OPP-031` Thm. 2. | Cite cleanly as foundations/baselines; **never** re-derive and present as new. |
| **2** | **Verified Conceptual Counterexample (`independent_mathematical_reasoning`)** | RADAR-003 CE-1 (rectangularity sets `CALIBRATE` value to 0) & CE-2 (precommitment vs. dynamic consistency); EA-007C exact finite recurrent example (`.1600 -> .2225`, worse-than-stopping under law reversal). | Present as sharp formal propositions/examples with exact algebraic proofs (not grand universal theorems). |
| **3** | **Confirmed Small-Scale Empirical Result (EPISTEMIC Milestone `44e6e744`)** | EA-007A `-0.00431` feasible regret reduction across 3 unseen decision specs; EA-007B ordinary scaling `96->3072` leaving `~0.52` full-pop ID width & richer rep lifting variance-shift detection `3.0%->59.2%`; InstructionWorld 15% vs. 100% query rate. | Report with exact registered effect sizes, environment scope, and confidence intervals; explicitly note scale limits. |
| **4** | **Honest Inconclusive / Negative Empirical Result (CRITICAL STRENGTH!)** | EA-007A world-mechanism shift inconclusive; calibration recovery hurting new-threshold regret; InstructionWorld matched-utility safety advantage inconclusive & no-investigation baseline highly competitive! | **Highlight prominently!** Negative/nuanced results against strong no-investigation baselines *increase* ICML credibility dramatically when framed as delineating boundary conditions. |
| **5** | **Unverified Pending Experimental Hypothesis (EA-007D — Do NOT Pre-Claim!)** | Whether robust investigation under rival observation laws beats no-investigation & nominal baselines prospectively; whether external judge audits validate tail bounds. | **FORBIDDEN to claim as results** until Codex completes and verifies EA-007D independently! |
| **6** | **Synthesis Hypothesis (Not Yet a Proven Theorem)** | Quotient/Le Cam unification of observational, monitor, and decision equivalence; extending `bengio25a` Lemma 4.1 supermartingale to imprecise/partially identified observation laws via e-processes. | Frame strictly as formal problem formulation / open theoretical direction, never as proved theorems. |
| **7** | **External Empirical Evidence (Inspected Primary Literature, Not Reproduced Here)** | *A Coin Flip for Safety* (`2603.06594`) `JST` Acc@0 `0.17–0.30`; `OPP-031` ICC `0.50–0.93` & prevalence vs. AUC split; `OPP-018` real-panel contamination failure; `AFABench CUBE-NM` Thm. 4.1; `J2Yg9vJcYb` `+0.16` loop inflation. | Cite as independent external evidence motivating problem assumptions; never claim local reproduction. |
| **8** | **Architectural / Normative Distinction (Not Automatically Novel)** | 7-layer EPISTEMIC stack (Reality $\to$ Reliability of Investigation); 6-action library (`THINK`, `OBSERVE`, `CALIBRATE`, `CROSS-CHECK`, `EXPAND`, `STOP`). | Use as an organizing conceptual lens—NOT as a claimed "new theoretical hierarchy" or "new formalism." |
| **9** | **Disqualified Overclaim (MUST DELETE IF PRESENT)** | "Proper scoring guarantees disinterestedness"; "EA-006 demonstrates motivated reasoning"; "LawZero Scientist AI lacks active experimentation"; "Our controller solves $M$-open epistemic reliability"; "Naive composition of selective-label and judge bounds certifies safety." | **Explicitly banned** from every manuscript draft! |

---

## 3. Twelve-Objection Expert ICML 2027 Red-Team Review

Below are the **12 deadliest objections** a sharp ICML 2027 reviewer (versed in Oxford BED, POMDPs, econometrics, control theory, and AI safety) will raise, paired with concrete falsifiers and actionable mitigations.

### Objection 1 — *"Isn't this just ARED (`2612.11038`) with AI safety terminology?"*
- **Severity:** Fatal if unaddressed.
- **Reviewer Argument:** Kerrigan, Huang, and Rainforth (Dec 2026) already proved that action-targeted robust experimental design naturally performs model discrimination ($\mathsf{I}_\ell^r$) precisely when rival observation laws change optimal actions. What can your method do that ARED cannot?
- **Falsifier / Test:** Run ARED (`TestBED` + RKHS/discrete ambiguity set) against EPISTEMIC under (a) **unseen test-time safety-threshold shifts**, (b) **explicit query cost with adaptive `STOP` vs. zero-investigation**, and (c) **zero-support censored training data**. If ARED beats or ties EPISTEMIC on all three, the paper lacks differentiation!
- **Mitigation:** Position ARED as the *strongest single-utility fixed-horizon benchmark*, and focus EPISTEMIC's claim on **consequence-invariant reuse + adaptive stopping + hard safety feasibility + zero-support partial ID**.

### Objection 2 — *"Your epistemic controller is just a finite-horizon BA-POMDP or Full-Sticky Robust POMDP."*
- **Severity:** High.
- **Reviewer Argument:** Augmenting the state with hidden sensor mode $\phi \in \Phi$ turns `OBSERVE` and `CALIBRATE` into ordinary actions in a BA-POMDP (Ross et al. 2008) or Full-Sticky RPOMDP (Bovy et al. 2024). Why invent a new taxonomy of six epistemic actions?
- **Mitigation:** Concede the $M$-closed fixed-utility embedding explicitly! Use **Counterexamples 1 & 2** to prove *why* naive rectangular RPOMDP solvers fail (`CALIBRATE` value collapses to 0) and why precommitment vs. dynamic consistency bifurcates mean utility vs. conditional safety.

### Objection 3 — *"Your own InstructionWorld results show doing nothing (`no-investigation`) is highly competitive and matched-utility safety is inconclusive!"*
- **Severity:** High (if framed as an advocacy paper); **Asset** (if framed as a boundary-condition paper!).
- **Reviewer Argument:** You claim an epistemic controller is necessary for safe AI, yet your own experiments fail to beat a zero-investigation policy at matched utility!
- **Mitigation:** Invert the thesis! Argue explicitly that **investigation is NOT universally beneficial**: characterize *mathematically and empirically* the exact boundary conditions (non-myopic gating `CUBE-NM`/EA-007C, persistent rival observation laws, high-stakes zero-support ambiguity beyond Qiu–Stoye's $1.253\sigma$ threshold) where active investigation strictly dominates doing nothing—and where doing nothing or static sensing SHOULD win!

### Objection 4 — *"Your experiments are toy synthetic grids—where is external non-synthetic validation?"*
- **Severity:** Fatal for ICML Main Track without external benchmarks.
- **Reviewer Argument:** Hand-crafted synthetic worlds (`InstructionWorld`, 2-step finite trees) can be engineered to favor any mechanism. Where are public, third-party datasets with real noisy measurements and sequential acquisition costs?
- **Mitigation:** Validate on **two complementary third-party public benchmarks**: (1) real correlated/shifted judge data (`LLMJudgeReliability` `2603.06594` or `VerifyBench/ljer` `2510.23874`), AND (2) a genuine third-party sequential acquisition benchmark (`AFABench` `CUBE-NM` + `PhysioNet 2012` `2508.14734` or `TestBED` `2611.06633`) with injected sensor-law reversal and unseen utility shift!

### Objection 5 — *"You claim partial identification + noisy judges, but `The Evaluation Gap` (`uChoQnR1tj`) and Ziegler (`2012.11215`) already proved sharp joint bounds."*
- **Severity:** High.
- **Reviewer Argument:** Static partial identification under simultaneous selective labels and measurement error is already solved in econometrics and TAE @ NeurIPS 2026.
- **Mitigation:** Cite `uChoQnR1tj` and `2012.11215` directly and shift the contribution from *static bound derivation* to **active audit/investigation allocation** that decides *which* selective strata or calibration anchors to query to certify safety feasibility under budget constraints—while incorporating `OPP-018`'s anchor-contamination check!

### Objection 6 — *"LawZero's Scientist AI (`2502.15657` Sec. 3.8.1) ALREADY includes a GFlowNet active experiment generator—aren't you attacking a strawman?"*
- **Severity:** High (especially with Mila/LawZero reviewers!).
- **Reviewer Argument:** You pretend Scientist AI is purely passive, ignoring Section 3.8.1's active experimentation proposal.
- **Mitigation:** Explicitly cite `2502.15657v2` Sec. 3.8.1 and `2606.29657v2` Req. 5.19 fn. 11! Pinpoint the real gap: Sec. 3.8.1 maximizes *pure mutual information* assuming *well-specified likelihoods* and *full support*, whereas EPISTEMIC addresses (i) decision-relevant stopping (`15%` vs `100%`), (ii) rival/inverted observation laws, and (iii) zero-support partial identification inside the audited Scaffold.

### Objection 7 — *"You ignore Active Fault Diagnosis (AFD) in control theory, which solved safe sensor-vs-plant disambiguation a decade ago."*
- **Severity:** Moderate–High.
- **Reviewer Argument:** Raimondo et al. (2016), Mesbah et al. (2017), and Tzortzis & Polycarpou (`2108.05091`) already design safety-constrained active probing inputs to separate sensor faults from hazardous system states under distributional ambiguity.
- **Mitigation:** Dedicate a clean Related Work comparison to AFD, adopt TV-separation / set-membership active probing as a **classical baseline** alongside pure info-gain and random probing, and clarify the statistical/discrete-monitor differences.

### Objection 8 — *"What if the `CALIBRATE` reference anchor is itself contaminated (`OPP-018`)?"*
- **Severity:** High.
- **Reviewer Argument:** Your entire story relies on `CALIBRATE` or independent gold audits resolving rival observation laws—but Sunkavalli (`2609.08826`) proved real human/LLM calibration anchors fail zero-contamination pre-tests!
- **Mitigation:** Explicitly state the **anchor-independence assumption**, integrate `OPP-018`'s diagnostic pre-test as a mandatory prerequisite before trusting calibration updates, and distinguish *mechanistically verifiable anchors* (code/test execution) from *potentially contaminated judgment anchors*.

### Objection 9 — *"You conflate aggregate prevalence correction with conditional item-level safety decisions (`OPP-031` Tables 5–6)."*
- **Severity:** High.
- **Reviewer Argument:** Adding 5%–10% gold labels fixes aggregate prevalence (MAD `0.286 -> 0.030`), NOT per-item decision AUC (`0.650 -> 0.517`). Why would a few audits improve per-action safety decisions?
- **Mitigation:** Explicitly distinguish two regimes where small audits *do* vs. *do not* help individual decisions: audits improve conditional safety **only when they identify a shared low-dimensional observation law** (e.g., global sensor polarity $\phi$, regime-level calibration curve, or covariate-group failure mode)—NOT when item errors are i.i.d. unstructured noise!

### Objection 10 — *"Your `-0.00431` regret gain in EA-007A is tiny—is it practically meaningful, and doesn't it vanish under world-mechanism shift?"*
- **Severity:** Moderate–High.
- **Reviewer Argument:** A `0.00431` improvement in feasible regret in a synthetic task with inconclusive results under world shift is weak evidence for separating prediction from decision optimization.
- **Mitigation:** Frame EA-007A as a **controlled mechanism test** (corroborated independently by Action-BED `2606.23662` App. G.1.3 Table 21's severe policy-swap collapse!) proving the exact boundary between *utility shift* (where separation helps) and *world-mechanism shift* (where separation alone is insufficient and active investigation/falsification is required).

### Objection 11 — *"Your 7-layer stack and 6-action library look like an unvalidated grand ontology rather than a crisp 8-page ICML paper."*
- **Severity:** Fatal if trying to cram all 7 layers into 8 pages!
- **Reviewer Argument:** Attempting to solve reality, measurement, identification, prediction, decision, investigation, AND $M$-open meta-reliability in 8 pages guarantees shallow math and scattered experiments.
- **Mitigation:** Ruthlessly scope the ICML 2027 submission to **ONE razor-sharp 8-page paper** (see `RADAR003_MANUSCRIPT_OPTIONS.md`, strictly $\le 3$ cohesive formulations), relegating the broader 7-layer taxonomy to a 1-paragraph roadmap/discussion!

### Objection 12 — *"How does this avoid `A Coin Flip for Safety`'s StrongREJECT selection bias if you evaluate on `LLMJudgeReliability`?"*
- **Severity:** Moderate–High (easy trap for unwary reviewers/authors!).
- **Reviewer Argument:** If you treat `a_coinflip_judge_data.csv` as an unconditional safety benchmark and compute population ASR or FNR, your estimates are mathematically invalid because Schwinn et al. (Sec. 3.5) pre-filtered everything by StrongREJECT $\mathcal{H} > 0.5$!
- **Mitigation:** **Turn this trap into a showcase!** Explicitly document the StrongREJECT selection gate (plus the reconciled `6,642` / `21.6%` figures) and evaluate strictly supported conditional-PPV / cross-judge agreement / verification-bias partial-ID estimands—demonstrating textbook measurement validity!
