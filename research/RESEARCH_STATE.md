# Research Radar — Persistent Scientific State

**Current Campaign:** RADAR-003 — The Scientific Foundations of Epistemic Intelligence: Cross-Domain Discovery, Theoretical Criticism, and External Evidence (**Completed December 11, 2026** on branch `radar-003`; RADAR-001 preserved untouched at `12a2832c3d1c6bde4c8ff969f5170be245320dbb`; RADAR-002 preserved untouched at `c4be6ac01f57a264795090e2b2177fa09528c486`)  
**Database:** `data/indexes/research_radar.sqlite` (**9,947** reconciled unique-title papers, `0` duplicate `norm_title`, `0` FK errors; **36** `full_paper_inspected`, **13** `intro_and_methodology_inspected`, **308** `abstract_inspected`, **9,590** `title_and_metadata_only`; **14** workshops, **84** opportunity cards `OPP-001..OPP-084`, **26** speculative cross-domain bridges, **18** verified citation/authorship edges, **96** graph nodes, **943** graph edges, **10** multi-paper syntheses `SYN-001..SYN-010`, **468** Williams-contract temporal events, **7** quarantined rejected candidates, **0** human feedback events — zero synthetic feedback fabricated!)

**RADAR-003 Primary Deliverables (`results/RADAR-003/`):**
- Master Report: [`RADAR003_DISCOVERY_REPORT.md`](../results/RADAR-003/RADAR003_DISCOVERY_REPORT.md) (Sections A–L, 12 Mandatory Questions, 5 new syntheses)
- Track A Foundations & Matrix: [`RADAR003_THEORETICAL_FOUNDATIONS.md`](../results/RADAR-003/RADAR003_THEORETICAL_FOUNDATIONS.md) | [`RADAR003_CLOSEST_METHODS_MATRIX.md`](../results/RADAR-003/RADAR003_CLOSEST_METHODS_MATRIX.md)
- Track B Cross-Domain: [`RADAR003_CROSS_DOMAIN_DISCOVERIES.md`](../results/RADAR-003/RADAR003_CROSS_DOMAIN_DISCOVERIES.md)
- Track C Scientist AI & Workshops: [`RADAR003_SCIENTIST_AI_FOUNDATIONS.md`](../results/RADAR-003/RADAR003_SCIENTIST_AI_FOUNDATIONS.md) | [`RADAR003_WORKSHOP_INTELLIGENCE.md`](../results/RADAR-003/RADAR003_WORKSHOP_INTELLIGENCE.md)
- Track D Datasets & Red-Team: [`RADAR003_EXTERNAL_VALIDATION_REGISTRY.md`](../results/RADAR-003/RADAR003_EXTERNAL_VALIDATION_REGISTRY.md) | [`RADAR003_ICML_RED_TEAM_REVIEW.md`](../results/RADAR-003/RADAR003_ICML_RED_TEAM_REVIEW.md) | [`RADAR003_MANUSCRIPT_OPTIONS.md`](../results/RADAR-003/RADAR003_MANUSCRIPT_OPTIONS.md)
- Reflections & Transfer Brief: [`RADAR003_SCIENTIFIC_MEDITATIONS.md`](../results/RADAR-003/RADAR003_SCIENTIFIC_MEDITATIONS.md) | [`RADAR003_EPISTEMIC_TRANSFER_BRIEF.md`](../results/RADAR-003/RADAR003_EPISTEMIC_TRANSFER_BRIEF.md)
- Interactive Map & Machine-Readable Exports: [`research_map.html`](../results/RADAR-003/research_map.html) + all 9 JSONL/JSON files in `results/RADAR-003/`

**Preserved Immutable Deliverables:** `results/RADAR-001/*` (commit `12a2832`) & `results/RADAR-002/*` (commit `c4be6ac`) untouched.

---

## Completed Work (RADAR-003)

1. **Primary-Text Deep Verification (+23 Full Papers $\to$ 36 Total):** Downloaded and losslessly parsed 25 Track A/B/D papers + 6 Track C Scientist AI / anchor-contamination texts into gitignored `data/cache/radar003_papers/`. Zero external experiments executed; zero EPISTEMIC code touched; zero attack code downloaded/run.
2. **#1 ICML 2027 Novelty Threat Identified & Dissected:** **ARED (`OPP-053`, `arXiv:2612.11038v1`, Kerrigan, Huang, Rainforth, Dec 7, 2026)** directly solves fixed-horizon, single-loss action-targeted robust experimental design with model-discrimination CMI (Thm. 3). Mapped the exact remaining defensible delta (consequence-invariant reuse across unseen utilities, adaptive `STOP` vs. no-investigation, hard safety feasibility, zero-support selective labels, $M$-open falsification) and produced strictly **3** coherent 8-page ICML manuscript options (`RADAR003_MANUSCRIPT_OPTIONS.md`).
3. **Exact Conceptual Counterexamples & Blackwell–Le Cam Upgrade:** Proved **CE-1** (stagewise rectangular RPOMDPs collapse `CALIBRATE` value from $+0.17$ to $0$) and **CE-2** (non-rectangular precommitment vs. dynamic consistency trades mean utility `0.75 vs. 0.70` against per-context conditional safety), and upgraded RADAR-002's equivalence synthesis hypothesis to classical **Le Cam $\mathcal{D}$-restricted deficiency $\delta_{\mathcal{D}}(E, F)$**.
4. **Joint Selective-Label + Noisy-Judge Gap Resolved:** Synthesized *The Evaluation Gap* (`OPP-065`, `uChoQnR1tj`, Lemma 1 naive-composition failure `85.2%` & Prop. 4 sharp joint bounds), Ziegler (`OPP-066`, `2012.11215`), Fisher estimability (`OPP-067`, `4iEUFDVg1I`), *Below the Reliability Floor* (`OPP-068`, `J2Yg9vJcYb`, PPI++ vs. $1/J^2$ Rogan–Gladen), and Qiu–Stoye's $1.253\sigma$ threshold (`OPP-059`, `2601.17648`).
5. **Track C Scientist AI Primary Audit & `OPP-018`/`OPP-031` Reconciliation:** Audited `OPP-001` (`2606.29657v2`), `2612.04113v1`, `2502.15657v2` (honestly acknowledging Sec. 3.8.1's GFlowNet experiment generator!), and `bengio25a`. Canonically reconciled **`OPP-018` = Sunkavalli (`2609.08826v1`)** vs. **`OPP-031` = Zhang & Martinez (`2510.23874v5`, `google-research/ljer`)**, fixing RADAR-002's mis-pairing in `RESEARCH_STATE.md`.
6. **Track D External Dataset Registry & *A Coin Flip for Safety* Forensics:** Audited `arXiv:2603.06594v2` + `SchwinnL/LLMJudgeReliability` (MIT; CSVs only), resolving `6,642` vs. Sec. 1 typo `6,442`, reconciling transposed Sec. 3.6 `78%/22%` $\to$ exact `21.64%` harmful, and exposing its built-in StrongREJECT ($\mathcal{H}>0.5$) selective-verification gate. Qualified **12 external datasets/environments** (`D-01..D-12`) with 20-field cards and an 8-column estimand support matrix.
7. **Cross-Domain & Serendipity Discovery (~38% incl. ~13% Serendipity):** Integrated Control Theory Active Fault Diagnosis (`OPP-070`), Clinical Active Feature Acquisition `AFABench` (`OPP-071`), Self-Driving Lab `SynAgent` (`OPP-076`), `D-JEPA` (`OPP-077`), Multifidelity Risk/CVaR (`OPP-078`), `Agentic UQ` Delusional Confirmation (`OPP-079`), Composo Judge UQ (`OPP-080`), Menu-Level Rational Inattention (`OPP-084`), and Nonparametric Credal KCD Testing (`OPP-064`).

---

## Prioritized Top-5 RADAR-003 EPISTEMIC Transfers (Unexecuted — Awaiting PI Commission)

1. **Priority 1:** Head-to-head ARED (`2612.11038`) vs. consequence-invariant adaptive-`STOP` investigation on Oxford's `TestBED` (`2611.06633`, Apache-2.0) under unseen safety-threshold swaps & query costs.
2. **Priority 2:** Sharp joint selective-label + noisy-judge bounds (`uChoQnR1tj` Prop. 4 / Ziegler `2012.11215`) + `OPP-018` anchor-contamination pre-test + PPI++ (`J2Yg9vJcYb`) validated on `VerifyBench/ljer` (`2510.23874`) and StrongREJECT-aware `LLMJudgeReliability` (`2603.06594`).
3. **Priority 3:** External non-myopic sensor-polarity-shift validation on `AFABench` (`CUBE-NM` & `PhysioNet 2012`, `2508.14734`, MIT) across 6 standardized baselines including `No-Investigation`.
4. **Priority 4:** Classical transparent baselines—Active Fault Diagnosis TV-separation probing (`2108.05091` Thm. III.3), Bayesian modular cutting feedback (`2305.08429`), and Qiu–Stoye switching gate ($k > 1.253\hat{\sigma}$, `2601.17648`)—tested before neural controllers.
5. **Priority 5:** Nonparametric $M$-open Kernel Credal Discrepancy alarm (`2410.12921`) + process-level Delusional Confirmation Rate (`2601.15703`).

---

## Immediate Next Actions (Awaiting PI & Scientific Director Decision)

1. Select between **Option 1** (Consequence-Invariant Investigation vs. ARED) and **Option 2** (Contamination-Safe Active Auditing under Joint Selective Labels & Noisy Judges) once Codex's parallel `EAR002-EA007D-001` concludes, ahead of the **January 14, 2027 AoE** ICML abstract deadline.
2. Run the proposed **Blinded Human-Review Panel** (`results/RADAR-003/exploration_audit.json`) when ready to begin empirical usefulness-prediction validation (zero synthetic feedback generated).
