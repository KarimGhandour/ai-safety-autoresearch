# ICML27-LH001 — Provisional Manuscript Outline & Audited Initial Abstract (Pre-EA-007F)

**Status:** Created **BEFORE** freezing or executing EA-007F (per Section 9 mandate) so that EA-007F Studies F1, F2, and F3 target explicit manuscript-critical scientific claims rather than generating disconnected tables.  
**Confidentiality Notice:** This public repository file contains ONLY the sanitized manuscript structure, audited provisional abstract, and claim mapping. The **complete unpublished submission manuscript** (Markdown, LaTeX `.tex`, and compiled PDF) is strictly withheld from public Git branches and delivered solely via private task artifacts.

---

## 1. Provisional Title & Framing

- **Provisional Title:** *When Predictive Safety Fails: Measurement Misspecification, Overconfidence, and the Limits of Investigation*
- **Target Venue & Track:** ICML 2027 Main Conference — evaluated primarily for the official **`Negative Results` / `General`** contribution track (verified at `icml.cc/Conferences/2027/CallForPapers`; abstract lock Jan 14, 2027 AoE; full paper Jan 22, 2027 AoE; Stage-1 AC+SAC triage Feb 23, 2027).
- **Central Scientific Question:** *When can an apparently well-optimized probabilistic safety predictor become less reliable because of its measurement assumptions, and under what conditions can additional investigation recover useful decisions?*
- **Scope Discipline (Sec. 2 & Sec. 15):**
  - Does **NOT** claim that LawZero's complete Scientist AI architecture (`2502.15657`, `2606.29657`) fails or is refuted.
  - Strictly distinguishes proper scoring from formal disinterestedness, frozen weights from formal consequence invariance, recorded judgment datasets from real-world physical harm, and finite minimax analogues from published ARED (`2612.11038`).

---

## 2. Sentence-by-Sentence Audit of the Provisional Abstract (Pre-EA-007F Baseline)

| # | Provisional Abstract Sentence | Verified Archived Evidence Supporting It (Through `0ee9cf4` + `a2dc9ce`) | Exact Caveat / EA-007F Validation Target |
|---|---|---|---|
| **S1** | *"Probabilistic predictive safety systems aim to estimate the consequences of candidate actions independently of downstream decision-making."* | Conceptual motivation grounded in Bengio et al. (`2502.15657v2`, `2606.29657v2`, `bengio25a`) and decoupled Bayes decision theory. | Clarify that architectural separation is motivation, not formal Scientist AI non-agency (`TC-009`). |
| **S2** | *"Their reliability, however, depends on whether available measurements support the assumed consequence model."* | Supported by EA-007B (`.52` support-limited ID gap; uninformative interface), EA-007D4 (`.4023` vs `.2413`), EA-007E1 (`S0` `.071` vs `S1` `.277`). | Directly strengthened by EA-007F F1 (external shift + dual cutoffs) and F2 (factorial). |
| **S3** | *"We investigate failure modes arising from imperfect and dependent measurements, structural misspecification, and uncertainty about the mechanisms used to acquire additional evidence."* | Directly describes EA-007D/E + EA-007F scope. | Clean, accurate scope statement. |
| **S4** | *"Across controlled experiments and two external judgment datasets, we find that optimizing an assumed measurement likelihood can degrade reference-label prediction, and that protecting model parameters from auxiliary feedback does not necessarily prevent inference-time overconfidence."* | **Verified:** EA-007E1 historical replay (`ll`: `−19,421 -> −18,787`, test Brier `.305 -> .374`, 77% outer deciles); EA-007E1 `S1` (`Cut` `.277` = `Full` `.277` vs Ridge `.191`); EA-007E1 VB-Hard (NLL `1.340` vs `.368`, though Brier diff inconclusive across 100 items!). | **EA-007F F1 + F2 MUST sharpen:** (i) exact analytical + 4-factor decomposition of training-time vs. inference-time corruption (`F2`), and (ii) whether dependence-aware models / stacking / stress-shift (`CoinFlip -> JST`, `LJER` cross-arm) confirm or qualify this failure (`F1`)! |
| **S5** | *"In a synthetic decision environment, Bayesian investigation reduces expected violation exposure at matched utility, but its advantage reverses under an excluded observation law."* | **Verified:** EA-007E3 P4 (`H = .07746` vs conservative `.08048`, `−.302 pp`, CI `[−.435, −.175] pp`, Holm `p=.0002`, utility equivalent on familiar panel); excluded law reversed to `H = .0825` at net `.2905` vs conservative `.0805` at `.2992` (exploratory transported operating point!). | **EA-007F F3 MUST audit:** Does P4 survive threshold shifts, dependence repair, modest shift, and **newly matched** (not just transported) operating points under excluded laws? |
| **S6** | *"These findings characterize conditions under which additional evidence and investigation improve predictive safety, and conditions under which simpler discriminative predictors or conservative decisions remain preferable."* | Supported by EA-007D1/E1/E2/E3; directly sets up the balanced, non-sensational scientific conclusion. | Will be updated strictly to reflect finalized EA-007F F1–F3 verdicts (positive, negative, or inconclusive!). |

---

## 3. Target 8-Page ICML 2027 Section Blueprint

1. **Section 1 — Introduction (~1.0 page):**
   - Motivation: decoupled probabilistic consequence prediction (`Scientist AI` motivation, clearly scoped).
   - Core tension: Why optimizing an assumed generative measurement likelihood can *increase* confidence while *worsening* reference prediction, and why active investigation can lose to conservative no-probe under observation-law misspecification.
   - Summary of contributions strictly scoped to verified analytical mechanisms, external judgment pools (`Coin Flip` / `JST` + `VerifyBench / LJER`), controlled factorials, and bounded synthetic decision stress tests (`InstructionWorld`).
2. **Section 2 — Problem Formulation & Two Failure Pathways (~1.0 page):**
   - Formal separation of Reality ($Y$), Auxiliary Measurements ($\mathbf{S}$), Verification Selection ($V$), Verified Anchors ($z_1$), Unlabeled Observations ($z_2$), Prediction ($\hat{p}$), and Consequential Decision / Investigation ($\pi$).
   - **Exact Analytical Reference (F2.1):** Elementary symmetric binary channel with $m$ independent vs. duplicated/correlated readings proving closed-form log-odds inflation $(r/(1-r))^m$, Brier/NLL/threshold/asymmetric-loss blow-up — clearly credited as established Bayesian arithmetic, NOT a new theorem.
   - Explicit distinction between **Pathway 1 (Training-time parameter corruption)** and **Pathway 2 (Prediction-time evidence-aggregation corruption)**.
3. **Section 3 — Decomposing Structural Overconfidence: Training vs. Inference (F2, ~1.5 pages):**
   - Controlled 4-factor factorial (Feedback: Full / SMI / Cut / Ref-only × Prediction likelihood: Correct / CI / Dependence-aware / Softened / Discriminative × Anchor budget × Measurement mechanism).
   - Exact low-dimensional Bayesian modular reference (Full, Cut, SMI $\gamma$, Frazier–Nott S-SMP `2301.10911`), explicitly contrasting exact Bayesian cut vs. neural stop-gradient and SMI vs. convex predictive mixtures.
   - Structural reliability diagnostics vs. simple CV selection / Yao stacking (`1704.02030`) / temperature scaling + 10 identifiability boundary cases (F2.6).
4. **Section 4 — External Measurement Stress Testing (F1, ~1.75 pages):**
   - **Coin Flip (`6,642` rows) & `JudgeStressTest` (`971` rows):** Forensic provenance (dual cutoffs `H>=.50` vs `H>=.75` + ordinal/3-class, verification-bias estimand boundaries, `GPT-5` missingness, exact prompt/behavior overlap audit with `JST`!), historical likelihood-vs-Brier divergence replay, and matched-information comparator suite (ridge, logistic, GBDT, anchored EM, regularized/dependence-aware/temperature-calibrated latent, validation blend, Yao group-aware stacking).
   - **VerifyBench / `LJER` (`250` unique items, `52,500` ratings, `m1`–`m5`):** Item-clustered evaluation + cross-arm transfer (`verbatim -> noref`), testing Beta-Binomial overdispersion vs. CI latent vs. ridge vs. stacking, highlighting identical AUROC vs. severe NLL divergence and wide item-level uncertainty!
5. **Section 5 — Decision Consequences & Limits of Investigation (F3, ~1.5 pages):**
   - Bridging scoring rules to downstream safety decisions in `InstructionWorld` (preserving `H`, `D`, `S`, `Y` distinctions): why lower average Brier does not guarantee lower violations across thresholds.
   - Prospective scope audit of EA-007E3's familiar-condition matched-utility gain (`−.302 pp`): testing dependence repair, threshold shifts, modest shift, excluded observation laws (both transported and newly matched operating points!), `Calibration-First`, conservative `No-Probe`, adaptive stopping, and an optional verified anytime-valid intersection-union betting e-process alarm (`2112.09162`/`2305.00143`) with honest latency limits.
6. **Section 6 — Related Work & Positioning (~0.75 page):**
   - Bayesian modular inference & cutting feedback (`Plummer 2015`; `Carmona & Nicholls 2020`; `Frazier & Nott 2023/2024`; `Kock et al. 2026`); predictive stacking (`Yao et al. 2018`); robust & action-targeted BED (`ARED 2612.11038` — exact theoretical precedent, no claimed reproduction or superiority!; `Action-BED 2606.23662` Table 20); utility-transfer RL (`Barreto 2017`; `Soft FB 2602.06769`); active fault diagnosis (`Tzortzis & Polycarpou 2021`; `Heirung & Mesbah 2019`); anytime-valid sequential testing (`Shekhar/Podkopaev & Ramdas`); verification bias & partial ID (`Begg & Greenes 1983`; `Hidden Tails 2611.12713`; `uChoQnR1tj`); Scientist AI (`2502.15657`, `2606.29657`, `bengio25a`).
7. **Section 7 — Limitations, Practical Diagnostic Checklist & Conclusion (~0.5 page):**
   - Honest boundary statements (recorded judgments ≠ physical deployment harm; finite `N=250` items in `LJER`; verification truncation in `Coin Flip`; synthetic `InstructionWorld` scope; no universal algorithm claimed).

---

## 4. Evidence Hierarchy Governing All Manuscript Claims

1. **Tier 1 (Primary Confirmatory Claims):** Prespecified frozen prospective contrasts (`EA-007E P1–P4` + `EA-007F P1–P4`) requiring BOTH multiplicity-adjusted test AND crossed/item-clustered confidence interval support in the predicted direction.
2. **Tier 2 (Exact Analytical Mechanisms):** Closed-form / exact finite enumerations (F2.1 binary channel, F2.3 exact Bayesian modular grids, CE-1 $p^\star=0.734375$, CE-2, KCD witness) — mathematical illustrations, zero sampling noise.
3. **Tier 3 (Retrospective Forensic Diagnoses):** Historical `Coin Flip` replay, `JST` overlap/selection audit, `EA-007D4` decomposition — transparently labeled retrospective wherever previously exposed data are re-examined.
4. **Tier 4 (Exploratory / Secondary Observations):** Unregistered secondary metrics (e.g., VB-Hard NLL vs. AUROC, calibration curves, exploratory e-process alarms) — explicitly tagged exploratory and never elevated to confirmatory proof.
