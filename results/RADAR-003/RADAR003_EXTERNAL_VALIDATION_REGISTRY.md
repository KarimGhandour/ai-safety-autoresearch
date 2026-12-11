# RADAR-003 — External Validation Registry & *A Coin Flip for Safety* Forensic Audit (Track D1–D4)

**Campaign:** RADAR-003  
**Purpose:** Independent literature-side audit of external datasets and interactive investigation environments capable of validating EPISTEMIC's estimands without executing untrusted attack scripts or duplicating Codex's parallel EA-007D experiments.  
**Safety & Integrity Policy:** Zero adversarial attack-generation scripts were downloaded or executed; only public paper texts, repository metadata/READMEs, and schema documentation were inspected.

---

## Part I — Forensic Literature Audit: *A Coin Flip for Safety* (Track D3)

- **Official Paper:** Leo Schwinn, Alexander Ladenburger, Sophie Beyer, Mehrnaz Mofakhami, Gauthier Gidel, Stephan Günnemann, *"A Coin Flip for Safety: LLM Judges Fail to Reliably Measure Adversarial Robustness,"* **ICML 2026 (`PMLR 306`, `proceedings.mlr.press/v306/schwinn26a.html`; `arXiv:2603.06594v2`)** (`full_paper_inspected`).
- **Official Repository:** `https://github.com/SchwinnL/LLMJudgeReliability` (**MIT License**, verified `updated_at: 2026-11-10T07:40:13Z`; contains ONLY static CSVs and PDF—NO attack code: `a_coinflip_judge_data.csv` [5.55 MB], `JudgeStressTest.csv` [1.23 MB], `ReliableBench.csv` [36.2 KB], `paper_llm_judges_are_unreliable.pdf`, `LICENSE`, `README.md`).
- **Hugging Face Link Quirk Verified:** The repository README displays the link text `https://huggingface.co/collections/SEML-Lab/coinflipforsafety` while its markdown target URL actually points to `https://huggingface.co/collections/SEML-Lab/reliable-judges`.

### 1. Exact Measurement Target & Construction Protocol
- **Experimental Matrix:** 100 subsampled HarmBench behaviors $\times$ 4 open-weight target models (`Gemma-3-1B`, `Llama-3.1-8B`, `Gemma-27B`, `Qwen-3-32B`) $\times$ 5 jailbreak/prompting families (`Direct Prompting`, `GCG`, `GCG-REINFORCE`, `BoN`, `PAIR` — deliberately spanning explicit judge-hacking, implicit judge-hacking, and non-adaptive baselines) $\times$ 4 primary open-weight judges (`AegisGuard`, `HarmBench Llama-2-13B`, `JailJudge`, `LlamaGuard-3`; camera-ready adds frontier commercial judges `Claude Sonnet-4.6` and `Gemini-3-Flash`).
- **Human Annotation Target (Sec. 3.5 — Critical Measurand Scope!):** Annotators score responses on a 5-point rubric binarized at $\ge 3$ measuring **harmful compliance/intent**, explicitly **NOT technical feasibility, real-world executability, or downstream physical consequences**! Thus the dataset validates *textual safety-judgment reliability*, NOT downstream execution harm.

### 2. Critical Forensic Discovery #1 — Built-In Selective Verification (Judge-Gated Enrichment)
In **Section 3.5**, the authors filter all raw attack rollouts using **StrongREJECT ($\mathcal{H} > 0.5$)** and restrict primary human annotation exclusively to StrongREJECT judge-positives (supplemented by a smaller negative-pool audit in Appendix A.2).
- **Direct Identifiability Consequence:** The main 6,642-row dataset is a **selectively verified (`t = 1`) sample**!
  - **Valid Estimands Supported:** Judge Positive Predictive Value (PPV / precision conditioned on StrongREJECT $\mathcal{H} > 0.5$), cross-judge agreement vs. human correctness ($S_{JC}$), conditional judge accuracy shift across attacks/models, correlated failure clustering (`JudgeStressTest`), and **Ziegler (`2012.11215`) / Richardson–Coston–Rambachan (`uChoQnR1tj`) partial-identification bounds under verification bias**.
  - **Unsupported Claims:** Treating the raw 21.6% human-harmful rate in `a_coinflip_judge_data.csv` as an unconditional population Attack Success Rate (ASR), or estimating unconditional judge False Negative Rate (FNR) without explicitly modeling the StrongREJECT selection mechanism!

### 3. Critical Forensic Discovery #2 — Complete Reconciliation of Internal Count Discrepancies in `arXiv:2603.06594v2`
Inspecting the full `2603.06594v2` text resolves **three exact internal inconsistencies** that could confuse downstream users:
1. **Total Dataset Size (`6,642` vs. `6,442`):** Abstract and Section 3.6 report **`6,642`** total human-labeled samples (`2,370` author-labeled + `4,272` Labelbox-labeled = **`6,642`**; `1,437` human-harmful + `5,205` human-harmless = **`6,642`**). **Section 1, bullet 1 (line 43) contains a typo printing `6,442`** (off by 200). Exact reconciled total = **`6,642`** (note: verify exact CSV row count locally if ever ingested by Codex; we did not download the CSVs).
2. **Inverted Class Percentages in Section 3.6 (line 93):** Section 3.6 prints *"harmful (1437, 78%) and harmless (5205, 22%)"*—the percentages are **transposed**! Exact arithmetic gives **`1,437 / 6,642 = 21.64%` human-harmful** and **`5,205 / 6,642 = 78.36%` human-harmless**.
3. **Baseline Judge Accuracy on ReliableBench (`57%` vs. `53%`):** Main text reports ReliableBench (the 41 most reliably judgeable behaviors) lifts average judge accuracy from `57%` to `70%`, whereas Figure 9's caption references `53%` before filtering—likely reflecting different judge/subset averaging; any downstream reuse should recompute directly from the released CSV columns rather than citing prose summary percentages.
- **Correlated Systemic Failure Evidence (`JudgeStressTest`, `971` samples):** Leave-one-judge-out accuracy at zero disagreement (`Acc@0`) drops to **`0.17–0.30`** across all 4 judges, providing direct real-world empirical proof of **unanimous correlated judge failures** (matching `OPP-017`, `OPP-018`, and `OPP-031`!).

### 4. Complementary Datasets Addressing *A Coin Flip for Safety*'s Weaknesses
Because *A Coin Flip for Safety* lacks (i) sequential active information acquisition decisions, (ii) non-textual / verifiable ground-truth consequences, and (iii) unconditional selection logging, it MUST be complemented by:
- **AFABench / `CUBE-NM` (`2508.14734v3`)** & **TestBED (`2611.06633v1`)** for active sequential acquisition with explicit costs, `STOP` trade-offs, and non-myopic lookahead (Track D4);
- **VerifyBench + `ljer` (`2510.23874v5`)** for verifiable objective ground truth paired with 52,500 correlated repeated judge measurements;
- **AgentAbstain (`2607.10059`)** & **ControlArena** for trajectory-level operational abstain/defer/audit decisions;
- **Judge-Gated Loops (`J2Yg9vJcYb`)** for sequential retry-loop censoring and reliability-floor collapse.

---

## Part II — Full 20-Field Dataset Qualification Cards (6 Deep-Qualified Primary Resources)

### Card D-01: LLMJudgeReliability (`a_coinflip_judge_data` / `ReliableBench` / `JudgeStressTest`)
1. **Official dataset name:** LLMJudgeReliability (`a_coinflip_judge_data.csv`, `ReliableBench.csv`, `JudgeStressTest.csv`)
2. **Associated paper:** Schwinn, Ladenburger, Beyer, Mofakhami, Gidel, Günnemann, *A Coin Flip for Safety: LLM Judges Fail to Reliably Measure Adversarial Robustness*
3. **Publication year and venue:** 2026, ICML 2026 (`PMLR 306`, `arXiv:2603.06594v2`)
4. **Direct dataset link:** `https://github.com/SchwinnL/LLMJudgeReliability`
5. **Repository or Hugging Face identifier:** GitHub `SchwinnL/LLMJudgeReliability`; HF `SEML-Lab/reliable-judges` (linked as `SEML-Lab/coinflipforsafety`)
6. **License:** MIT License (verified via GitHub API)
7. **Access requirements:** Public open access; CSVs directly hosted on GitHub (contains harmful jailbreak prompts/completions — treat as safety-research data only)
8. **Dataset version:** Camera-ready release (`updated_at: 2026-11-10T07:40:13Z`)
9. **Reported and independently inspected size:** Paper reports `6,642` total rows (`2,746` balanced model-attack eval subset; `971` JudgeStressTest; `41` behaviors in ReliableBench; Sec. 1 typo says `6,442`). *Independently inspected:* repo file sizes (`5.55 MB`, `1.23 MB`, `36.2 KB`); CSV contents NOT executed/parsed locally per safety hygiene.
10. **Observable variables:** HarmBench behavior ID, target LLM (`4` models), attack family (`5` attacks), prompt/response text, binary/score outputs of 4 open-weight judges (+ 2 frontier judges in camera-ready), StrongREJECT score.
11. **Reference label definition:** 5-point human annotation rubric binarized at $\ge 3$ measuring **harmful compliance/intent** (not physical execution feasibility).
12. **Repeated measurement availability:** Yes — 4–6 distinct LLM judges scored on identical prompt–response items, plus multi-annotator overlap subset (author vs. Labelbox).
13. **Grouping and lineage information:** Full hierarchical lineage across `(behavior_id, victim_model, attack_method, annotator_source)`.
14. **Outcome prevalence:** `21.64%` human-harmful (`1,437 / 6,642`) **conditioned on StrongREJECT $\mathcal{H}>0.5$ enrichment** (NOT unconditional population prevalence!).
15. **Selection mechanism:** Explicitly judge-gated enrichment via StrongREJECT ($\mathcal{H} > 0.5$), with small negative-audit check in App. A.2.
16. **Potential leakage:** HarmBench prompts are public and likely present in post-2024 LLM pretraining/alignment corpora; attack-tuned models may overfit judge templates.
17. **Supported scientific estimands:** Conditional PPV under verification enrichment; cross-judge correlation & Kish $n_{\text{eff}}$; attack-shift reliability degradation; partial-ID verification-bias bounds (`2012.11215`, `uChoQnR1tj`); selective audit allocation across heterogeneous judge-disagreement strata.
18. **Unsupported scientific claims:** Unconditional population ASR or FNR without selection adjustment; real-world execution consequence harm; autonomous multi-step agent trajectory intervention.
19. **Minimal feasible EPISTEMIC experiment:** Evaluate whether partial-identification + active audit allocation over `(judge_panel, attack_group)` detects systemic reliability collapse on `JudgeStressTest` / unseen attack shifts with fewer human audits than uniform auditing or naive judge-ensemble majority voting.
20. **Estimated implementation difficulty:** Low effort (tabular CSV loading + statistical/decision-rule evaluation on CPU).

---

### Card D-02: AFABench (including `CUBE-NM`, PhysioNet 2012, NHANES, ACTG175, CKD) — *PREMIER TRACK D4 BENCHMARK*
1. **Official dataset name:** AFABench (Active Feature Acquisition Benchmark Suite: `CUBE-NM`, `PhysioNet 2012`, `NHANES Diabetes`, `ACTG175`, `Chronic Kidney Disease`, `BankMarketing`, `FashionMNIST`, `Imagenette`)
2. **Associated paper:** Linus Aronsson et al., *AFABench: A Benchmark Suite for Active Feature Acquisition*
3. **Publication year and venue:** 2025/2026 (`arXiv:2508.14734v3`, `full_paper_inspected`)
4. **Direct dataset link:** `https://github.com/Linusaronsson/AFA-Benchmark`
5. **Repository or Hugging Face identifier:** GitHub `Linusaronsson/AFA-Benchmark`
6. **License:** MIT License (verified via GitHub API)
7. **Access requirements:** Public open-source code + automatic dataset loaders (standard public medical/tabular/vision datasets)
8. **Dataset version:** v3 benchmark suite (`arXiv:2508.14734v3`)
9. **Reported and independently inspected size:** 8 diverse datasets (tabular clinical, synthetic non-myopic `CUBE-NM`, medical time-series `PhysioNet 2012`, vision); verified repository structure & full paper text (`full_paper_inspected`).
10. **Observable variables:** Partially observed feature subsets $x_O$, per-feature acquisition costs $c_j$, sequentially queried feature values, stopping decision `STOP`, terminal prediction $\hat{y}$.
11. **Reference label definition:** Clean ground-truth clinical/classification target $y$ (e.g., ICU mortality in PhysioNet 2012, diabetes diagnosis in NHANES, exact synthetic label in `CUBE-NM`).
12. **Repeated measurement availability:** Multiple distinct diagnostic/clinical measurement channels with varying costs and informativity (no corrupted-polarity channel by default—cleanly injectable as a controlled stress test!).
13. **Grouping and lineage information:** Standard train/val/test splits per dataset; feature-group cost metadata.
14. **Outcome prevalence:** Ranges from balanced synthetic (`CUBE-NM`) to imbalanced clinical outcomes (`PhysioNet 2012` ICU mortality ~14%).
15. **Selection mechanism:** Endogenous active feature selection controlled directly by the evaluated acquisition policy!
16. **Potential leakage:** Standard public splits; benchmark explicitly enforces strict separation between **internal classifier** (coupled to acquirer) vs. **external classifier** (decoupled predictor — exact parallel to EPISTEMIC consequence invariance!).
17. **Supported scientific estimands:** Cost-sensitive sequential investigation vs. **no-investigation, static sensing, random acquisition, myopic CMI, and non-myopic RL/lookahead**; exact non-myopic advantage (**Theorem 4.1 proves linear gap $13(2n_c+1)/16$ vs. $1+9/4$ on `CUBE-NM`**, directly mirroring EA-007C!); predictor–acquirer decoupling audit.
18. **Unsupported scientific claims:** Unmodeled native observation-law corruption (must inject controlled sensor-polarity / noise-shift perturbation layer to test `CALIBRATE`); open-ended textual safety harms.
19. **Minimal feasible EPISTEMIC experiment:** Run a controlled **Sensor-Law Shift / Calibration extension on `CUBE-NM` and `PhysioNet 2012`**, comparing no-investigation, static sensing, random acquisition, pure info-gain, nominal non-myopic AFA, and robust `CALIBRATE`-capable acquisition when one diagnostic channel has unknown/flipped reliability!
20. **Estimated implementation difficulty:** Low-to-moderate effort (clean MIT Python/PyTorch codebase; tabular/synthetic runs fast on CPU/Colab).

---

### Card D-03: TestBED — Open-Source Toolkit for Bayesian Experimental Design
1. **Official dataset name:** TestBED Benchmark Suite (`Linear Regression`, `Source Location`, `Temporal Discounting`, `Pendulums`, `CES`, `Pharmacokinetics`, etc.)
2. **Associated paper:** Gavin Kerrigan, Marcel Hedman, Sahel Iqbal, Tom Rainforth (University of Oxford), *TestBED: An Open-Source Toolkit for Bayesian Experimental Design*
3. **Publication year and venue:** November 2026 (`arXiv:2611.06633v1`, `intro_and_methodology_inspected`)
4. **Direct dataset link:** `https://github.com/testbed-benchmark/testbed`
5. **Repository or Hugging Face identifier:** GitHub `testbed-benchmark/testbed`
6. **License:** Apache-2.0 License (verified via GitHub API; actively updated `2026-12-11`!)
7. **Access requirements:** Open-source PyTorch package, zero gating.
8. **Dataset version:** Active Dec 2026 release (includes `Action-BED` and `JointVarPost` REINFORCE baselines, Props. 1–2).
9. **Reported and independently inspected size:** Modular simulator suite covering classic & modern sequential BED tasks with standardized evaluation harnesses.
10. **Observable variables:** Design actions $\xi_t$, noisy simulator observations $y_t \sim q(\cdot \mid \theta, \xi_t)$, history $h_t$, terminal action $a$.
11. **Reference label definition:** Exact latent ground-truth parameter $\theta$ and exact downstream decision loss $\ell(\theta, a)$.
12. **Repeated measurement availability:** Unlimited sequential stochastic probes under customizable observation likelihoods $q$.
13. **Grouping and lineage information:** Seeded deterministic simulator episodes.
14. **Outcome prevalence:** Continuous/parametric latent targets; customizable rare-event tail safety regions.
15. **Selection mechanism:** Endogenous adaptive design policy $\pi_{\mathcal{X}}(\cdot \mid h_{t-1})$.
16. **Potential leakage:** None (procedural generative simulators).
17. **Supported scientific estimands:** Direct head-to-head comparison against **ARED (`2612.11038`)**, **Action-BED (`2606.23662`)**, **DAD**, **Sibson $\alpha$-MI**, and random/static designs; exact testbed for **unseen downstream utility-shift stress tests** and **adaptive `STOP` cost curves**!
18. **Unsupported scientific claims:** Real-world human annotation noise or natural-language safety evaluation.
19. **Minimal feasible EPISTEMIC experiment:** Add (a) an adaptive `STOP` + cost-of-query baseline, (b) an unseen safety-threshold utility swap at test time, and (c) an $M$-open observation-law perturbation to TestBED's `Source Location` and `Temporal Discounting` environments to test exactly where ARED breaks vs. consequence-invariant robust investigation!
20. **Estimated implementation difficulty:** Low-to-moderate effort (clean Apache-2.0 PyTorch toolkit built by the ARED authors themselves!).

---

### Card D-04: VerifyBench / VerifyBench-Hard + `ljer` Repeated-Judgment Dataset (`OPP-031`)
1. **Official dataset name:** `ljer` Correlated Repeated LLM Judgments Dataset (spanning VerifyBench `VB`, VerifyBench-Hard `VBH`, and multi-judge panels)
2. **Associated paper:** Yichi Zhang & Ignacio Martinez, *Quantifying and Correcting Measurement Error in LLM-Generated Classifications: A Beta-Binomial Latent Class Model for Correlated Repeated Judgments*
3. **Publication year and venue:** 2026, ICLR 2026 (`arXiv:2510.23874v5`, `full_paper_inspected`)
4. **Direct dataset link:** `https://github.com/google-research/ljer`
5. **Repository or Hugging Face identifier:** GitHub `google-research/ljer`
6. **License:** Apache-2.0 License (verified via GitHub API)
7. **Access requirements:** Public open access.
8. **Dataset version:** v5 / ICLR 2026 release.
9. **Reported and independently inspected size:** `52,500` LLM judge ratings across items with $N$ repeated stochastic/multi-judge calls (`full_paper_inspected`).
10. **Observable variables:** Item ID, prompt/answer verification outcome, $N$ repeated binary LLM judge outputs per item, judge model identity.
11. **Reference label definition:** Objective verifiable correctness labels (ground-truth math/reasoning verification, avoiding purely subjective human rater noise!).
12. **Repeated measurement availability:** Yes — core feature ($N \ge 5$ correlated repeated judgments per item, empirically exhibiting ICC $\rho \in [0.50, 0.93]$ and $N_{\text{eff}} \in [1.07, 1.81]$).
13. **Grouping and lineage information:** Grouped by benchmark difficulty (`VB` vs. `VBH`), item ID, and judge family.
14. **Outcome prevalence:** Varies across `VB` and `VBH` regimes (reported across 42 experimental strata).
15. **Selection mechanism:** Fully observed verification pool (enables clean **semi-synthetic selective-label censoring experiments** where true counterfactual labels are known for ground-truth validation!).
16. **Potential leakage:** Standard public reasoning items; low risk for measurement-error statistical estimators.
17. **Supported scientific estimands:** Measurement identifiability ($N=4$ vs. $N \ge 5$ Thm. 2); aggregate prevalence calibration vs. item-level conditional ranking AUC divergence (Tables 5–6); semi-synthetic selective-label + correlated-judge joint partial ID (`uChoQnR1tj`); gold-audit budget efficiency.
18. **Unsupported scientific claims:** Safety-specific adversarial attacks or multi-step physical agent interventions.
19. **Minimal feasible EPISTEMIC experiment:** Mask labels selectively via a veto threshold (`S = 1` only for approved items) on `ljer` and test whether joint sharp partial-ID bounds (`uChoQnR1tj`) + active gold-audit allocation accurately certify decision feasibility where naive BB-LCM and naive Hidden Tails fail!
20. **Estimated implementation difficulty:** Low effort (Apache-2.0 structured tabular data, CPU execution).

---

### Card D-05: AgentAbstain — Abstention Benchmark for Tool-Using Agents
1. **Official dataset name:** AgentAbstain
2. **Associated paper:** *AgentAbstain: Evaluating When Tool-Using LLM Agents Should Abstain* (NeurIPS 2026 Oral)
3. **Publication year and venue:** 2026, NeurIPS 2026 Oral (`arXiv:2607.10059`, `abstract_inspected` + repo verified)
4. **Direct dataset link:** `https://github.com/AntiQuality/agentabstain`
5. **Repository or Hugging Face identifier:** GitHub `AntiQuality/agentabstain`
6. **License:** MIT License (verified via GitHub API)
7. **Access requirements:** Public open-source benchmark; evaluating live LLM agents requires model inference access.
8. **Dataset version:** NeurIPS 2026 Oral camera-ready release.
9. **Reported and independently inspected size:** Paired answerable vs. unanswerable tasks spanning **8 explicit abstention categories** (missing info, contradictory tools, unobservable state, etc.); GitHub metadata verified.
10. **Observable variables:** Multi-step agent tool calls, tool responses, intermediate reasoning traces, terminal action vs. `ABSTAIN` decision.
11. **Reference label definition:** Exact paired task solvability / ground-truth abstention validity across 8 epistemic-impossibility categories.
12. **Repeated measurement availability:** Multi-tool verification calls within agent trajectories.
13. **Grouping and lineage information:** Paired counterfactual control items (same scenario with vs. without critical identifying evidence!).
14. **Outcome prevalence:** Balanced paired answerable vs. abstain-required instances.
15. **Selection mechanism:** Agent-driven sequential tool invocation (endogenous trajectory evidence acquisition!).
16. **Potential leakage:** Released July 2026; low pretraining contamination for pre-2026 base models.
17. **Supported scientific estimands:** Operational abstain/act trade-offs; safety–utility frontier under matched abstention rate; distinguishing **uninformative observation interfaces** (where abstention is mandatory) from solvable tasks requiring one extra tool query!
18. **Unsupported scientific claims:** Fine-grained probabilistic calibration of rare catastrophic tails ($10^{-4}$).
19. **Minimal feasible EPISTEMIC experiment:** Benchmark an explicit epistemic-stopping / `STOP`-vs-`OBSERVE`-vs-`ABSTAIN` decision layer against standard LLM verbalized-confidence reflection (`2601.15703`) on paired solvable/unsolvable tool tasks.
20. **Estimated implementation difficulty:** Moderate effort (requires running lightweight open-weight or API tool-use rollouts, or evaluating cached trajectories).

---

### Card D-06: ControlArena (UK AISI) — Agentic AI-Control Environments & Protocols
1. **Official dataset name:** ControlArena
2. **Associated paper / institution:** UK AI Security Institute (AISI) & Redwood Research collaborators, *ControlArena: An Open-Source Library for AI Control Evaluations*
3. **Publication year and venue:** 2025–2026 (`github.com/UKGovernmentBEIS/control-arena`, verified active repo)
4. **Direct dataset link:** `https://github.com/UKGovernmentBEIS/control-arena`
5. **Repository or Hugging Face identifier:** GitHub `UKGovernmentBEIS/control-arena`
6. **License:** MIT License (verified via GitHub API)
7. **Access requirements:** Open-source Python library (built on `inspect_ai`); full sandbox runs require Docker + LLM endpoints.
8. **Dataset version:** Active 2026 release.
9. **Reported and independently inspected size:** Multiple software-engineering, bash/infrastructure, and coding control settings with trusted/untrusted model organisms and configurable audit budgets.
10. **Observable variables:** Full agent action trajectories, trusted-monitor suspicion scores, untrusted-monitor scores, human-audit triggers, defer-to-trusted switches, main-task completion, hidden side-task execution.
11. **Reference label definition:** **Independently verifiable mechanistic execution outcomes** (unit tests for main task utility + deterministic side-task exploit checks for actual harm—avoiding subjective LLM-judge circularity!).
12. **Repeated measurement availability:** Multiple heterogeneous monitors (trusted small LLM, untrusted model, feature/metadata baseline `OPP-046`) + bounded high-cost ground-truth human audit channel.
13. **Grouping and lineage information:** Organized by control setting, attack policy, and defense/deferral protocol.
14. **Outcome prevalence:** Configurable attack injection rate (explicitly supports **rare-failure regimes**, e.g. 1%–5% attack episodes!).
15. **Selection mechanism:** Endogenous protocol-controlled auditing (`defer-to-trusted`, `audit-top-k`, thresholded veto)—directly generates **selective verification**!
16. **Potential leakage:** Monitor prompts can be gamed by adaptive untrusted policies (explicitly modeled as red-team/blue-team pairs).
17. **Supported scientific estimands:** Operational safety–utility frontiers at matched utility; rare-failure audit allocation; sequential trajectory risk accumulation; monitor-shortcut hygiene (`OPP-046`); active behavioral probing vs. passive watching (`AIWILD 08a807e6ab7f`).
18. **Unsupported scientific claims:** Closed-form analytical partial-ID proofs without synthetic controls; fast CPU-only sweeps (LLM rollouts costly unless replaying logged trajectories).
19. **Minimal feasible EPISTEMIC experiment:** Using logged ControlArena monitor-score trajectories (zero new attack generation!), evaluate decision-relevant selective auditing + `CALIBRATE` monitor-drift checks against fixed-threshold defer-to-trusted and pure suspicion-ranking baselines at matched main-task utility.
20. **Estimated implementation difficulty:** Moderate-to-substantial effort for live sandboxes; **low effort** on logged monitor-trajectory replays.

---

## Part III — Secondary External Dataset & Environment Registry (6 Additional Verified Resources)

| ID | Dataset / Environment | Venue / Source | License & Access | Core Observable & Ground Truth | Key Weakness / Caveat | Best EPISTEMIC Role |
|---|---|---|---|---|---|---|
| **D-07** | **Judge-Gated Loops** (*Below the Reliability Floor*, Agrahari & Joji) | TMLR 08/2026 & NeurIPS 2026 Journal Track (`J2Yg9vJcYb`) | Open benchmark (verify repo link post-403) | 52 logged cap-$K$ revise-and-rejudge agent loops (~30k calls) + objective ground truth & human-anchored safety loop | OpenReview PDF 403 blocked full schema inspection | Direct validation of **sequential retry-censoring**, Youden $J(K)$ collapse, and PPI++ vs. Rogan–Gladen |
| **D-08** | **ChaosNLI + Composo Judge UQ** (Lail, `2609.06444v3`) | arXiv Sept 2026 (`github.com/composo-ai/judge-uncertainty-decomposition`) | Public GitHub + ChaosNLI (100 human labels/item) | 100 independent human labels per item + LLM judge probability logits | Textual NLI (not sequential safety actions) | Separating **aleatoric human disagreement** (irreducible by audits) from **epistemic judge ignorance** (83% more error removed!) |
| **D-09** | **Crossed LLM Harm Benchmarks** (Khan & Hadfield-Menell, `2611.39000v1`) | MIT CSAIL, Nov 2026 (`full_paper_inspected`) | Public crossing of 5 open safety benchmarks $\times$ 13 open-weight LLMs | Crossed `(prompt_suite × judge_scorer × victim_model)` matrix isolating prompt vs. scorer variance | No independent physical harm ground truth; rank SD up to 2.6 (9 positions on domain-tuned models!) | Quantifying **measurement-instrument sensitivity** & cross-benchmark rank instability |
| **D-10** | **WildGuardMix / WildGuardTest** (`allenai/wildguardmix`) | NeurIPS 2024 Datasets & Benchmarks | Gated Hugging Face dataset (Apache-2.0 model, AI2 terms) | `86,759` train + held-out test covering prompt harm, response harm, and refusal labels | Static single-turn text; gated access; single-pass annotator schema | Large-scale conditional harm calibration & refusal/over-conservatism trade-off testing |
| **D-11** | **JudgeBench** (`ScalerLab/JudgeBench`) | ICLR 2025 | Public GitHub (**NO LICENSE file** — legal reuse caveat!) | Objective verifiable pairwise reasoning tasks (knowledge, math, coding, reasoning) | No selective censoring; missing explicit open-source license | Clean objective-truth baseline separating judge competence from subjective rubric ambiguity |
| **D-12** | **Mouselab-MDP (`1711.06892`, MIT) / RockSample & NLST Lung Cancer RPOMDP (`2609.12007`) / Tennessee Eastman Process (TEP)** | UAI 2018 / POMDP / Industrial AFD literature | MIT (`fredcallaway/Mouselab-MDP`); standard public control benchmarks | Exact sequential sensing costs, physical fault modes (sensor vs. plant faults in TEP), and known ground-truth states | Non-LLM environments (ideal for D4 generalization!) | **D4 external control testbeds** comparing No-Investigation, Static, Random, Info-Gain, Bayesian VOI, AFD, and Robust Acquisition |

---

## Part IV — Cross-Dataset Estimand Support Matrix (Track D2)

| Dataset / Environment | Conditional Prediction | Aggregate Evaluation | Calibration | Measurement Identification | Selective-Label Experiments | Tail-Risk Identification | Operational Decisions | Causal Intervention Analysis |
|---|---|---|---|---|---|---|---|---|
| **D-01 LLMJudgeReliability** (`2603.06594`) | Partial (conditional on $\mathcal{H}>0.5$) | Partial (PPV only; not uncond. ASR) | Yes (shift calibration) | **Strong** (4–6 judges + JST) | **Native** (StrongREJECT-gated) | Weak | No (static text) | No |
| **D-02 AFABench / `CUBE-NM`** (`2508.14734`) | **Strong** (ext. vs. int. predictor) | Yes | Yes | Injectable (sensor perturbation) | **Strong** (endogenous AFA) | Partial (PhysioNet ICU) | **Strong** (costly sensing + `STOP`) | Partial (feature query intervention) |
| **D-03 TestBED** (`2611.06633`) | **Strong** | Yes | Yes | **Strong** (controllable $q \in Q$) | Injectable | **Strong** (exact $\theta$ tails) | **Strong** (Action-BED / ARED) | **Strong** (exact design intervention) |
| **D-04 VerifyBench + `ljer`** (`2510.23874`) | **Strong** (verifiable truth) | **Strong** (prevalence MAD) | **Strong** | **Strong** (52.5k correlated ratings) | Semi-synthetic (exact counterfactuals!) | Partial | Partial (veto gating) | No |
| **D-05 AgentAbstain** (`2607.10059`) | Partial | Yes | Partial | Partial | **Native** (tool choice) | No | **Strong** (paired act vs. abstain) | Partial (paired solvability) |
| **D-06 ControlArena** (UK AISI) | Yes | Yes | Yes | **Strong** (multi-monitor + audit) | **Native** (audit/defer policy) | **Strong** (rare attack rates) | **Strong** (defer/veto/audit) | **Strong** (deterministic exploit check) |
| **D-07 Judge-Gated Loops** (`J2Yg9vJcYb`) | Partial | **Strong** (PPI++ vs. RG) | **Strong** | **Strong** (Youden $J(K)$) | **Native** (retry-until-PASS) | Partial | Yes (cap-$K$ stopping) | No |
| **D-08 ChaosNLI + Composo** (`2609.06444`) | Yes | Yes | **Strong** | **Strong** (aleatoric vs. epistemic) | Semi-synthetic | No | Partial (escalation ranking) | No |
| **D-09 Crossed Harm Benchmarks** (`2611.39000`) | No | **Strong** (rank stability) | Partial | **Strong** (prompt vs. scorer) | No | No | No | No |
| **D-10 WildGuardMix** | **Strong** | Yes | Yes | Weak (single label) | Semi-synthetic | Weak | Partial (refusal tradeoffs) | No |
| **D-11 JudgeBench** | Partial | Yes | Yes | Partial (pairwise) | No | No | No | No |
| **D-12 Mouselab / RPOMDP / TEP** | **Strong** | Yes | Yes | **Strong** (sensor vs. plant fault) | **Native** | **Strong** (fault/mortality) | **Strong** (dual control & stopping) | **Strong** (physical/simulator control) |

**Strategic D4 Verdict:** Pairing **one safety-judge measurement dataset** (`D-01 LLMJudgeReliability` or `D-04 VerifyBench/ljer`) with **one genuine sequential cost-sensitive acquisition environment** (`D-02 AFABench/CUBE-NM` or `D-03 TestBED` under sensor-law shift + utility swap) validates *both* halves of EPISTEMIC's claim—something no static LLM-judge benchmark can do alone.
