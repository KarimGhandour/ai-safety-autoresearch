# RADAR-003 — Master Scientific Discovery Report
## The Scientific Foundations of Epistemic Intelligence: Cross-Domain Discovery, Theoretical Criticism, and External Evidence

**Project:** Research Radar  
**Campaign:** RADAR-003 (`radar-003`, branched from RADAR-002 commit `c4be6ac01f57a264795090e2b2177fa09528c486`; RADAR-001 preserved untouched at `12a2832c3d1c6bde4c8ff969f5170be245320dbb`)  
**Principal Investigator:** Karim Ghandour | **Scientific Director:** ChatGPT GPT-6.2 | **Research Discovery Engineer:** Gemini Neon  
**Date:** December 11, 2026 | **Target Publication:** ICML 2027 Main Track (Abstract: Jan 14, 2027 AoE; Full Paper: Jan 22, 2027 AoE)  
**Related Research Program:** EPISTEMIC (Milestone `44e6e744d0d07ae969836f407d69ae5e352fc0b2`; NOT cloned, modified, or executed; Codex's parallel `EAR002-EA007D-001` untouched and not pre-assumed)

---

## Section A — Executive Scientific Summary & Exact Reconciled Database Totals

RADAR-003 investigated the guiding scientific question:  
> *What scientific principles govern an intelligence that must investigate the reliability of its own knowledge, while remaining uncertain about the reliability of its investigations?*

### Verified Post-RADAR-003 Persistent State (`data/indexes/research_radar.sqlite`)
All numbers below were verified directly against `python3 -m research_radar status` (`0` foreign-key errors, `0` duplicate `norm_title` rows):

| Metric | RADAR-002 Baseline | RADAR-003 Verified Total | Delta |
|---|---:|---:|---:|
| Unique reconciled research works (`papers`) | 9,917 | **9,947** | +30 new works (+2 existing upgraded) |
| Full primary-text inspected (`full_paper_inspected`) | 13 | **36** | **+23 primary texts read in full** |
| Intro & methodology inspected | 5 | **13** | +8 |
| Abstract inspected | 307 | **308** | +1 |
| Title & metadata only | 9,592 | **9,590** | −2 |
| Structured Opportunity Cards (`opportunities`) | 52 (`OPP-001..052`) | **84 (`OPP-001..084`)** | **+32 new** (+3 Track C reconciled) |
| Cross-domain scientific bridges (speculative) | 14 | **26** | **+12 new bridges** |
| Verified citation / authorship graph edges | 0 | **18** | **+18 verified edges** (17 mapped) |
| Total knowledge-graph nodes / edges | 60 / 913 | **96 / 943** | +36 nodes / +30 edges |
| Multi-paper syntheses (`syntheses`) | 5 (`SYN-001..005`) | **10 (`SYN-001..010`)** | **+5 new 12-field syntheses** |
| Tracked workshops (`workshops`) | 12 | **14** | +2 newly discovered NeurIPS 2026 |
| Timestamped scholarly events (`paper_events`) | 391 | **468** | +77 Williams-contract events |
| Quarantined rejected candidates | 6 | **7** | +1 (`title:dbc789c928f7` cleaned) |
| Human feedback events | 0 | **0** | Zero synthetic feedback fabricated |

### Headline Scientific Conclusions
1. **Critical 4-Day-Old Novelty Collision Discovered (`OPP-053`):** On December 7, 2026, Gavin Kerrigan, Zhuoyue Huang, and Tom Rainforth (Oxford) released **ARED (`arXiv:2612.11038v1`)**, *"Robust Experimental Design Should Target Actions, Not Uncertainty."* ARED mathematically proves why uncertainty-based robust BED (`2603.14094`, `2511.07671`) fails to incentivize model discrimination and proves via **Theorem 3** that min–min–max action-targeted design rewards data that *"either help identify the correct model, or for which the optimal downstream action is insensitive to which model is correct."* Any ICML 2027 submission MUST cite ARED on page 1 and carve its contribution explicitly where ARED fails or does not apply: **consequence-invariant reuse across unseen safety thresholds, adaptive `STOP` vs. zero-investigation, hard safety feasibility, zero-support selective labels, and $M$-open falsification.**
2. **Exact Mathematical Boundaries Proven (`RADAR003_THEORETICAL_FOUNDATIONS.md`):**
   - **Counterexample 1:** Under stagewise $(s,a)$-rectangular robust POMDPs, the optimal value of `CALIBRATE` collapses from **$+0.17$** (`0.72` vs. `0.55` `STOP`) to **identically $0$** (`0.45 < 0.55`). Non-rectangular cross-time persistence (`Bovy et al. 2405.04941`) is mathematically *necessary* for sensor calibration to be rational.
   - **Counterexample 2:** Under persistent non-rectangular ambiguity, ex-ante precommitment achieves higher mean utility (`0.75`) than dynamically consistent investigation (`0.70`), **at the cost of leaving one context at 50% conditional error**—exposing dynamic consistency vs. precommitment as a fundamental safety vs. average-regret dichotomy.
   - **Blackwell–Le Cam Subsumption:** RADAR-002's informal equivalence synthesis is formally subsumed for Bayes-optimal models by **Le Cam $\mathcal{D}$-restricted statistical deficiency $\delta_{\mathcal{D}}(E, F)$**; EPISTEMIC must not reinvent a weaker theorem.
3. **Joint Selective-Label + Noisy-Judge Gap Broken Open (`OPP-065`, `OPP-066`, `OPP-067`, `OPP-068`):** Richardson, Coston, and Rambachan (TAE @ NeurIPS 2026 `uChoQnR1tj`) prove naive single-obstacle composition fails validity (`85.2%` coverage, Lemma 1) and derive sharp joint bounds (Prop. 4); Ziegler (`2012.11215`) solves sharp PPV/NPV under verification bias + imperfect gold standards; and Agrahari & Joji (`J2Yg9vJcYb`) show cap-$K$ retry loops erode Youden's $J$ (`+0.16` inflation) where PPI++ escapes Rogan–Gladen's $1/J^2$ blowup.
4. **Honest Scientist AI Audit & `OPP-018`/`OPP-031` Reconciliation (`RADAR003_SCIENTIST_AI_FOUNDATIONS.md`):** LawZero's `2502.15657v2` Sec. 3.8.1 **already proposes** a GFlowNet experiment generator maximizing expected information gain—so EPISTEMIC must NOT claim LawZero omits active experimentation, and instead pinpoint the exact three gaps (decision-relevant stopping, rival/inverted observation laws, and zero-support partial ID inside the audited Scaffold `2606.29657` Req. 5.19 fn. 11). `OPP-018` (`2609.08826`, Sunkavalli) and `OPP-031` (`2510.23874`, Zhang & Martinez) are canonically reconciled.
5. **Forensic Audit of *A Coin Flip for Safety* & External D4 Benchmarks (`RADAR003_EXTERNAL_VALIDATION_REGISTRY.md`):** Reconciled `6,642` (Sec. 1 typo `6,442`) and exact `21.64%` human-harmful (Sec. 3.6 transposed `78%/22%`) in `2603.06594v2`, exposed its built-in StrongREJECT ($\mathcal{H}>0.5$) selective-verification gate (Sec. 3.5), and qualified **12 external datasets/environments** led by **AFABench / `CUBE-NM` (`2508.14734`, MIT)**, **TestBED (`2611.06633`, Apache-2.0)**, and **`VerifyBench/ljer` (`2510.23874`, Apache-2.0)**.

---

## Section B — Complete Deliverables Index (`results/RADAR-003/`)

### 11 Analytical Markdown Reports
1. [`RADAR003_DISCOVERY_REPORT.md`](RADAR003_DISCOVERY_REPORT.md) — This master synthesis report (Sections A–L, 12 Mandatory Questions, 5 new 12-field syntheses).
2. [`RADAR003_THEORETICAL_FOUNDATIONS.md`](RADAR003_THEORETICAL_FOUNDATIONS.md) — Track A1–A7 primary-text mathematical foundations + verified Counterexamples 1 & 2.
3. [`RADAR003_CLOSEST_METHODS_MATRIX.md`](RADAR003_CLOSEST_METHODS_MATRIX.md) — 11-column formal comparison matrix across 16 closest frameworks.
4. [`RADAR003_CROSS_DOMAIN_DISCOVERIES.md`](RADAR003_CROSS_DOMAIN_DISCOVERIES.md) — Track B1–B8 (~38% attention incl. ~13% dedicated Serendipity B8).
5. [`RADAR003_SCIENTIST_AI_FOUNDATIONS.md`](RADAR003_SCIENTIST_AI_FOUNDATIONS.md) — Track C1–C5 LawZero primary audit + canonical `OPP-018`/`OPP-031` reconciliation.
6. [`RADAR003_WORKSHOP_INTELLIGENCE.md`](RADAR003_WORKSHOP_INTELLIGENCE.md) — Track C6 NeurIPS 2026 workshop audit + ICML 2027 watchlist.
7. [`RADAR003_EXTERNAL_VALIDATION_REGISTRY.md`](RADAR003_EXTERNAL_VALIDATION_REGISTRY.md) — Track D1–D4: *A Coin Flip for Safety* forensic audit + 20-field Dataset Cards + 8-column Estimand Support Matrix.
8. [`RADAR003_ICML_RED_TEAM_REVIEW.md`](RADAR003_ICML_RED_TEAM_REVIEW.md) — 5 novelty collisions, 9-class claim taxonomy, and 12-objection expert ICML red-team.
9. [`RADAR003_MANUSCRIPT_OPTIONS.md`](RADAR003_MANUSCRIPT_OPTIONS.md) — Strictly **3** coherent 8-page ICML 2027 manuscript formulations across all 8 required dimensions.
10. [`RADAR003_SCIENTIFIC_MEDITATIONS.md`](RADAR003_SCIENTIFIC_MEDITATIONS.md) — 7 deep reflections + researcher technical discussion questions (zero outreach).
11. [`RADAR003_EPISTEMIC_TRANSFER_BRIEF.md`](RADAR003_EPISTEMIC_TRANSFER_BRIEF.md) — Strictly **5** prioritized experimentally actionable recommendations (unexecuted).

### 9 Machine-Readable Artifacts & Interactive Landscape Map
- [`candidate_inventory.jsonl`](candidate_inventory.jsonl) (36 RADAR-003 new & upgraded full-text candidates)
- [`opportunity_cards.jsonl`](opportunity_cards.jsonl) (32 new `OPP-053..OPP-084` + 3 reconciled Track C cards)
- [`scientific_bridges.jsonl`](scientific_bridges.jsonl) (12 new speculative cross-domain bridges `BRG-015..BRG-026`)
- [`multi_paper_syntheses.jsonl`](multi_paper_syntheses.jsonl) (5 new 12-field syntheses `SYN-006..SYN-010`)
- [`dataset_registry.jsonl`](dataset_registry.jsonl) (12 qualified external datasets & environments `D-01..D-12`)
- [`theorem_assumption_matrix.jsonl`](theorem_assumption_matrix.jsonl) (16 formal methods & theorems)
- [`novelty_threats.jsonl`](novelty_threats.jsonl) (5 prioritized ICML 2027 novelty collisions)
- [`workshop_inventory.jsonl`](workshop_inventory.jsonl) (14 tracked workshops with access & presentation caveats)
- [`exploration_audit.json`](exploration_audit.json) (8 query families, resource/access audit, blinded human-review panel protocol)
- [`research_map.html`](research_map.html) (Standalone interactive map with all 9 RADAR-003 thematic views, visually separating **solid cyan Verified Citation/Authorship edges** from **dashed green Speculative Transfer-Hypothesis bridges**; RADAR-001 map untouched!)

---

## Section C — Explicit Answers to All 12 Mandatory Questions

1. **Q1 — Has selecting investigations under uncertain observation laws already been solved in a form directly applicable to EPISTEMIC?**  
   **Substantially yes for fixed-horizon, single-loss, unconstrained, $M$-closed problems—via Oxford's ARED (`arXiv:2612.11038v1`, Dec 7, 2026) and Control Theory's Active Fault Diagnosis (`2108.05091`).** No for the exact EPISTEMIC intersection combining (a) consequence-invariant reuse across unseen downstream safety thresholds, (b) adaptive `STOP` against strong zero-investigation baselines, (c) zero-support selective-label partial identification, and (d) nonparametric $M$-open falsification.
2. **Q2 — Is EPISTEMIC's epistemic controller simply a restricted Robust or Bayes-Adaptive POMDP?**  
   **Yes, in the $M$-closed fixed-utility regime.** Any finite-horizon controller selecting `{OBSERVE, CALIBRATE, CROSS-CHECK, STOP}` over finite rival observation laws embeds directly into a BA-POMDP (Ross et al. 2008) or a **full-sticky non-rectangular RPOMDP / Two-Sided POSG** (`Bovy et al. 2405.04941v2`). However, Counterexample 1 proves standard rectangular RPOMDPs annihilate calibration value, Counterexample 2 proves precommitment vs. dynamic consistency splits mean utility from conditional safety, and $M$-open `EXPAND` falls strictly outside both frameworks.
3. **Q3 — Can a consequential decision be justified when the underlying outcome probability is only partially identified?**  
   **Yes—and econometric statistical decision theory already proves exact rules (`Montiel Olea, Qiu, Stoye 2312.17623v3`; `Qiu & Stoye 2601.17648v1`).** Maximin welfare suffers total data-ignoring paralysis (Thm. 2), while plug-in threshold rules remain uniquely minimax-regret optimal whenever identification half-width $k \le 1.253\,\sigma$ (`2601.17648` Thm. 1). Under asymmetric safety constraints, justification requires certifying the *upper bound* of the sharp joint identified set lies below $\tau$—or acquiring controlled audits that shrink $k$.
4. **Q4 — Does Blackwell–Le Cam comparison of experiments replace RADAR-002's equivalence synthesis hypothesis?**  
   **Yes for Bayes-optimal models under known kernels.** Le Cam's **$\mathcal{D}$-restricted statistical deficiency** $\delta_{\mathcal{D}}(E, F)$ formally unifies observational equivalence, monitor-representation garbling, and decision-family sufficiency. EPISTEMIC must cite Blackwell (1953), Le Cam (1964), and Torgersen (1991) directly rather than proposing a weaker equivalence theorem, focusing open contributions on *misspecified fixed predictors* and *unknown observation kernels*.
5. **Q5 — Can an intelligence recognize its hypothesis family is inadequate ($M$-open) without possessing the missing hypothesis?**  
   **Detection: yes, ONLY via nonparametric/external discrepancy tests** such as Kernel Credal Discrepancy (`Chau & Schrab 2410.12921`, $H_{0,\in}: P_{\text{obs}} \in \mathcal{C}_{\text{model}}$) or posterior predictive checks—**never** via internal Bayesian posterior entropy, which collapses to zero onto the KL-projection inside a wrong model! **Mechanism attribution and hypothesis replacement** cannot be guaranteed purely from passive observation and remain blind to observationally equivalent / $A$-cryptic worlds (`OPP-050`).
6. **Q6 — How do selective observation and noisy measurements interact mathematically?**  
   **Nonlinearly—and naive bound composition is mathematically invalid.** Richardson, Coston, and Rambachan (`uChoQnR1tj` Lemma 1) prove naive composition achieves only `85.2%` nominal coverage, while Prop. 4 gives sharp closed-form joint bounds across $(\Gamma_R, \Gamma_D, \Gamma_C)$; Ziegler (`2012.11215`) gives sharp PPV/NPV under verification bias + imperfect standards; and `4iEUFDVg1I` + `OPP-031` prove large correlated multi-judge panels saturate Fisher information and cannot replace independent ground-truth audits.
7. **Q7 — Does LawZero's Scientist AI System 2 already play the role of EPISTEMIC's epistemic controller?**  
   **Partly yes—do not manufacture a missing component!** While `2606.29657v2` Def. 4.3 System-2 Explainer is strictly internal (`THINK`), **`2502.15657v2` Sec. 3.8.1 explicitly proposes a GFlowNet active experiment generator maximizing expected information gain!** The true gap is exact: Sec. 3.8.1 maximizes *pure mutual information* assuming *well-specified likelihoods* and *full support*, missing decision-relevant `STOP`, rival/inverted observation-law calibration, and zero-support partial ID inside the audited Scaffold (`2606.29657` Req. 5.19 fn. 11).
8. **Q8 — What did the canonical reconciliation of `OPP-018` vs. `OPP-031` reveal about contaminated calibration anchors?**  
   `OPP-018` (`2609.08826v1`, Sunkavalli) proves **all-ordinal panels are unidentifiable at any size $K$** under anchor–judge common error contamination (Cor. 1) and shows BOTH real benchmark panels tested (**HANNA** and **6-LLM GSM8K/SciQ**) fail the contamination pre-test! `OPP-031` (`2510.23874v5`, Zhang & Martinez, `google-research/ljer`) proves 5%–10% gold anchors slash prevalence MAD 10× (`0.286 -> 0.030`) **without improving item-level ranking AUC** (`0.650 -> 0.517`). Therefore `CALIBRATE` requires mechanistically verifiable anchors or `OPP-018`'s pre-test!
9. **Q9 — What did our independent forensic audit of *A Coin Flip for Safety* (`2603.06594`) establish?**  
   Reconciled exact total = **`6,642`** (Sec. 1 `6,442` is a typo), exact human-harmful prevalence = **`21.64%`** (`1,437/6,642`; Sec. 3.6 inverted `78%/22%`), confirmed MIT repo contains CSVs only (no attack code), and uncovered **built-in StrongREJECT ($\mathcal{H}>0.5$) selective verification (Sec. 3.5)**—meaning the dataset supports conditional PPV, correlated failure (`JudgeStressTest` Acc@0 `0.17–0.30`), and verification-bias partial ID, **NOT** unconditional population ASR or FNR!
10. **Q10 — Which non-judge external environments best validate decision-relevant investigation?**  
    **`AFABench` (`CUBE-NM` + `PhysioNet 2012`, `2508.14734`, MIT)** and **Oxford's `TestBED` (`2611.06633`, Apache-2.0)**—complemented by **`VerifyBench/ljer` (`2510.23874`, Apache-2.0)** for real correlated judge audits and **`AgentAbstain` (`2607.10059`, MIT)** / **`ControlArena` (MIT)** for operational abstain/audit frontiers.
11. **Q11 — Is our provisional ICML 2027 working title (*Knowing Enough to Act: Decision-Relevant Investigation under Partial Identification*) safe from novelty collision?**  
    **NO—high rejection risk as currently framed.** It collides head-on with **ARED (`2612.11038`)**, **Montiel Olea–Qiu–Stoye (`2312.17623`, `2601.17648`)**, **RPOMDPs (`2405.04941`)**, **Active Fault Diagnosis (`2108.05091`)**, and **The Evaluation Gap (`uChoQnR1tj`)**. See `RADAR003_MANUSCRIPT_OPTIONS.md` for three narrowly scoped, defensible 8-page alternatives.
12. **Q12 — Which single ICML 2027 manuscript path is strongest given the January 14/22, 2027 deadlines?**  
    Choose strictly between **Option 1** (*Consequence-Invariant Investigation & Calibration vs. ARED* on `TestBED` + `AFABench`, if EA-007D D1/D3 yields decisive separation) and **Option 2** (*Contamination-Safe Active Auditing under Joint Selective Labels & Noisy Judges* on `ljer` + `LLMJudgeReliability`, fastest CPU execution and highest statistical rigor if D2/D4 is cleaner). Do NOT attempt to cram all 7 EPISTEMIC layers into 8 pages!

---

## Sections D–G — Track Highlights & Discovery Mix Summary

- **Section D (Track A — Mathematical Foundations, ~34% attention):** Covered in full depth in [`RADAR003_THEORETICAL_FOUNDATIONS.md`](RADAR003_THEORETICAL_FOUNDATIONS.md) and [`RADAR003_CLOSEST_METHODS_MATRIX.md`](RADAR003_CLOSEST_METHODS_MATRIX.md). Key outputs: ARED (`OPP-053`), Action-BED (`OPP-054`), Maximin BED (`OPP-055`), GBOED (`OPP-056`), Bovy et al. RPOMDP (`OPP-057`) + Counterexamples 1 & 2, Montiel Olea–Qiu–Stoye (`OPP-058`, `OPP-059`), Yata (`OPP-060`), Callaway BMPS (`OPP-061`), Nott–Drovandi–Frazier (`OPP-062`), SBI Misspecification (`OPP-063`), Credal KCD (`OPP-064`), *The Evaluation Gap* (`OPP-065`), Ziegler (`OPP-066`), Fisher Estimability (`OPP-067`), *Below the Reliability Floor* (`OPP-068`), Chen–Li–Mao IV (`OPP-069`).
- **Section E (Track B — Cross-Domain Discovery & ~13% Serendipity, ~38% total attention):** Covered in [`RADAR003_CROSS_DOMAIN_DISCOVERIES.md`](RADAR003_CROSS_DOMAIN_DISCOVERIES.md). Standout transfers: Control Theory Active Fault Diagnosis (`OPP-070`), Clinical Active Feature Acquisition `AFABench` (`OPP-071`), Self-Driving Lab `SynAgent` verify–falsify (`OPP-076`), Decision-Aligned World Model `D-JEPA` (`OPP-077`), Multifidelity Risk & Reliability (`OPP-078`), Salesforce `Agentic UQ` Delusional Confirmation (`OPP-079`), Composo Judge UQ Decomposition (`OPP-080`), Lung-Cancer RPOMDP (`OPP-082`), `AgentAbstain` (`OPP-083`), and **Serendipity B8** Menu-Level Rational Inattention (`OPP-084`) + Nonparametric Credal Hypothesis Testing (`OPP-064`).
- **Section F (Track C — Scientist AI & NeurIPS 2026 Workshops, ~15% attention):** Covered in [`RADAR003_SCIENTIST_AI_FOUNDATIONS.md`](RADAR003_SCIENTIST_AI_FOUNDATIONS.md) and [`RADAR003_WORKSHOP_INTELLIGENCE.md`](RADAR003_WORKSHOP_INTELLIGENCE.md). Reconciled `OPP-001`, `OPP-018`, `OPP-031`, `2502.15657`, `2612.04113` (`OPP-074`), `bengio25a` (`OPP-075`), and added 2 new NeurIPS 2026 workshops (*Verification in the Age of AI Scientists*, *World Models in Physical AI*).
- **Section G (Track D — External Datasets, Forensics & Red-Team, ~13% attention):** Covered in [`RADAR003_EXTERNAL_VALIDATION_REGISTRY.md`](RADAR003_EXTERNAL_VALIDATION_REGISTRY.md), [`RADAR003_ICML_RED_TEAM_REVIEW.md`](RADAR003_ICML_RED_TEAM_REVIEW.md), and [`RADAR003_MANUSCRIPT_OPTIONS.md`](RADAR003_MANUSCRIPT_OPTIONS.md).

---

## Section H — Five New 12-Field Multi-Paper Syntheses (`SYN-006` – `SYN-010`)

All five syntheses are stored in full 12-field structured JSONL in [`multi_paper_syntheses.jsonl`](multi_paper_syntheses.jsonl) and in `data/indexes/research_radar.sqlite`:
1. **`SYN-006` (*technically_plausible*):** *Consequence-Invariant Robust Investigation* — Unites LawZero's stateless Predictor + audited Scaffold (`2606.29657`), ARED (`2612.11038`), Action-BED's utility-swap diagnostic (`2606.23662`), Bovy et al.'s full-sticky RPOMDP semantics (`2405.04941`), and AFD TV-separation probing (`2108.05091`).
2. **`SYN-007` (*technically_plausible*):** *Contamination-Safe Active Auditing Under Joint Selective Labels & Imperfect Judges* — Unites *The Evaluation Gap* (`uChoQnR1tj` Prop. 4), Ziegler (`2012.11215`), Sunkavalli's contamination pre-test (`2609.08826`), BB-LCM (`2510.23874`), Qiu–Stoye's $1.253\sigma$ switching threshold (`2601.17648`), and PPI++ (`J2Yg9vJcYb`).
3. **`SYN-008` (*technically_plausible*):** *Credal $M$-Open Falsification & Cutting Feedback* — Unites Kernel Credal Discrepancy (`2410.12921`), Bayesian cutting feedback (`2305.08429`), SBI misspecification diagnostics (`2503.12315`), `bengio25a`, and SynAgent verify–falsify (`2609.18598`).
4. **`SYN-009` (*technically_plausible*):** *Process-Valid Epistemic Evaluation* — Unites Delusional Confirmation (`2601.15703`), aleatoric vs. epistemic judge decomposition (`2609.06444`), crossed harm-benchmark variance (`2611.39000`), `JudgeStressTest` (`2603.06594`), and `AgentAbstain` (`2607.10059`).
5. **`SYN-010` (*conceptually_interesting*, Post-ICML):** *Menu-Level Rational Inattention & Restricted Le Cam Deficiency* — Unites axiomatic menu-level rational inattention (`de Oliveira et al. 2017`; `Robson et al. 2023`), `D-JEPA` (`2609.24749`), ARED (`2612.11038`), multifidelity reliability (`2611.05087`), and Scientist AI consequence invariance (`2606.29657`).

---

## Sections I–L — Methodological Hygiene, Access Limitations, Blinded Evaluation Protocol & Next Actions

- **Section I (Enforcement of All Ten Scientific Corrections):** Every report strictly distinguishes proper scoring from formal disinterestedness, full-text reading from reproduction, accepted workshop lists from live physical presentation, invited talks from peer-reviewed papers, aggregate prevalence correction from item-level ranking AUC, static partial-ID bounds from active audit allocation, and verified citations from speculative conceptual bridges. Zero synthetic human feedback was fabricated (`feedback_events = 0`).
- **Section J (Access Limitations & Data Hygiene Recorded Transparently):**
  - `api2.openreview.net` & `openreview.net/pdf` returned HTTP 403 from VM IP (mitigated via SQLite metadata, `neurips.cc/virtual/2026`, workshop websites, and arXiv preprints).
  - `export.arxiv.org/api/query` returned HTTP 429 (mitigated via polite direct `arxiv.org/html` & `arxiv.org/pdf` retrieval; 25/25 succeeded).
  - Wiley `doi:10.1002/aaai.70117` is paywalled (verified via Crossref + open-access `2502.15657v2`; never bypassed).
  - Corrupted RADAR-001 scraped row `title:dbc789c928f7` quarantined into `rejected_candidates`.
- **Section K (Blinded Human-Review Panel Protocol — Proposed, Unexecuted):** Recorded in [`exploration_audit.json`](exploration_audit.json): 24 anonymized candidate cards (12 RADAR-003 + 12 BM25/keyword baseline, stripped of provenance and scores) for PI/Scientific Director rating with +30/+90-day delayed outcome tracking under Williams chronological admissibility.
- **Section L (Recommended Immediate PI Actions):**
  1. Decide between **ICML 2027 Manuscript Option 1** vs. **Option 2** in [`RADAR003_MANUSCRIPT_OPTIONS.md`](RADAR003_MANUSCRIPT_OPTIONS.md) once Codex's parallel EA-007D outcomes arrive.
  2. Review the **Top-5 prioritized transfers** in [`RADAR003_EPISTEMIC_TRANSFER_BRIEF.md`](RADAR003_EPISTEMIC_TRANSFER_BRIEF.md)—especially Priority 1 (ARED head-to-head on `TestBED`) and Priority 2 (joint sharp bounds + `OPP-018` pre-test on `ljer` / `LLMJudgeReliability`)—before commissioning any new EPISTEMIC experiments.
  3. Open [`research_map.html`](research_map.html) to filter across all 9 RADAR-003 thematic views and inspect verified citation links vs. speculative bridges.
