# Research Radar — Persistent Scientific State

**Current Campaign:** RADAR-002 — Scientific Deep Reading & EPISTEMIC Transfer Audit (Completed December 11, 2026 on branch `radar-002`; RADAR-001 commit `12a2832c3d1c6bde4c8ff969f5170be245320dbb` preserved untouched)  
**Database:** `data/indexes/research_radar.sqlite` (**9,917** reconciled unique-title papers after merging 27 cross-ID duplicate clusters / 28 redundant rows; **13** `full_paper_inspected`, **5** `intro_and_methodology_inspected`, **307** `abstract_inspected`, **9,592** `title_and_metadata_only`; 12 workshops, 52 reconciled opportunity cards, 14 cross-domain bridges, 5 multi-paper syntheses, 391 temporal events)  
**RADAR-002 Primary Deliverables:**
- [`results/RADAR-002/RADAR002_DEEP_READING_REPORT.md`](../results/RADAR-002/RADAR002_DEEP_READING_REPORT.md)
- [`results/RADAR-002/RADAR002_THEOREM_AND_ASSUMPTION_MATRIX.md`](../results/RADAR-002/RADAR002_THEOREM_AND_ASSUMPTION_MATRIX.md)
- [`results/RADAR-002/RADAR002_ICML_NOVELTY_AUDIT.md`](../results/RADAR-002/RADAR002_ICML_NOVELTY_AUDIT.md)
- [`results/RADAR-002/RADAR002_EPISTEMIC_TRANSFER_BRIEF.md`](../results/RADAR-002/RADAR002_EPISTEMIC_TRANSFER_BRIEF.md)
- [`results/RADAR-002/verified_opportunity_cards.jsonl`](../results/RADAR-002/verified_opportunity_cards.jsonl) & [`results/RADAR-002/reconciliation_audit.json`](../results/RADAR-002/reconciliation_audit.json)

**Preserved RADAR-001 Deliverables:** [`results/RADAR-001/DISCOVERY_REPORT.md`](../results/RADAR-001/DISCOVERY_REPORT.md) | [`results/RADAR-001/research_map.html`](../results/RADAR-001/research_map.html) (untouched)

---

## Completed Work (RADAR-002)

1. **Full Primary-Text Deep Reading (13/13 Priority Papers):** Acquired full PDFs and lossless arXiv HTML/MathML-LaTeX extractions (cached locally in gitignored `data/cache/radar002_papers/`) for all 13 priority papers across Group A (`OPP-027`, `OPP-029`, `OPP-028`, `OPP-047`), Group B (`OPP-021`, `OPP-022`, `OPP-023`, `OPP-050`), and Group C (`OPP-016`, `OPP-019`, `OPP-030`, `OPP-017`, `OPP-046`). Verified exact section/theorem/equation references, formal assumptions, experimental results, public code repositories (5/13 verified), and limitations—with zero experiments executed and zero reproduction claims.
2. **Six Mandatory Scientific Corrections Enforced:**
   - **C1:** CPR (`OPP-027`) minimizes Euclidean LP cost MSE, *not* probabilistic calibration, and certifies exact decision invariance only on in-sample integral LP correction instances with unique optima and $\alpha < 1$.
   - **C2:** Predict-then-Optimize (PTO) and Scientist AI are structurally related, *not* mathematically equivalent.
   - **C3:** Decision-aware sample weights (`OPP-029` RCIF, `OPP-028` RESTRO) break consequence invariance and disinterestedness under misspecification; `OPP-047` further proves calibration alone permits full Bayesian persuasion under sender-utility selection.
   - **C4:** Population/test-pool aggregate risk estimation (`OPP-016`, `OPP-019`, `OPP-017`) is distinct from learning conditional safety probabilities $P(\text{harm}\mid x,a)$; moreover, `OPP-016` Thm. 5.1 is a Berry–Esseen normal approximation (unspecified $\mathcal{O}(\cdot)$ constant), not an exact finite-sample guarantee.
   - **C5:** Partial-identification and CVaR bounds (`OPP-022`, `OPP-021`, `OPP-028`) require explicitly fixed target actions $a^\star$, covariate laws $P_X$, bounded losses, selection overlap/positivity, and externally justified sensitivity bounds ($\Gamma$ or $(L_x, L_\theta)$).
   - **C6:** Distinct diagnostic measurands ($M \neq D$ in causal DAGs, `OPP-030`) are structurally distinct from correlated errors on the same event (`OPP-017`).
3. **Equivalence Synthesis Hypothesis Audited:** Investigated quotient/fibre formulations connecting observational equivalence, monitor-score equivalence, and decision equivalence—explicitly documented as a **synthesis hypothesis** (not an established theorem), including four precise mathematical breakdowns (ambient-space mismatch, hazard sign reversal, endogenous non-stationarity, and non-implication hierarchy).
4. **RADAR-001 Data & Code Reconciliation:** Merged 27 cross-ID duplicate title clusters (9,945 $\to$ 9,917 unique papers, 0 FK errors), linked missing arXiv IDs/full author lists/code URLs across all 13 priority cards + `OPP-009` (Sebastien Kawada, Manolis Kellis), synchronized `evidence_level` across SQLite tables, fixed the unreachable dead-code branch in `qualification.py::assess_distractor_risk`, and honestly relabeled it as an unvalidated card-schema completeness check (`check_card_completeness`).

---

## Prioritized Top-5 EPISTEMIC Transfers (Unexecuted — Awaiting PI Commission)

1. **Priority 1 (Track A):** Sharp selective-label CVaR certificates & Tail Identification Value (TIV) auditing (`OPP-022`, `github.com/E-zClap/hidden-tails`) under explicit fixed $a^\star$, $\pi_{\min}>0$, and $\Gamma$ sensitivity sweep.
2. **Priority 2 (Track A):** Mandatory benchmark hygiene suite combining simple-feature/metadata/length shortcut floors (`OPP-046`), class-stratified Kish $n_{\text{eff}}$ & unanimous-error checks (`OPP-017`), and measurand-DAG Jacobian-rank identifiability checks (`OPP-030`).
3. **Priority 3 (Track A):** Heterogeneous long-tail & downstream-utility-shift stress test comparing disinterested strictly-proper probabilistic prediction vs. expectation-DFL (SPO+), risk-averse DFL (`OPP-028` RESTRO), post-hoc `OPP-027` CPR, `OPP-029` RCIF, and `OPP-047` persuasive coarsening.
4. **Priority 4 (Track A/B):** Endogenous veto-loop calibration contrast mapping forced-exploration `OPP-023` DR-OCP ($\pi_{\min}>0$) vs. deterministic-threshold `OPP-021` Robust RRM ($\pi_{\min}=0$) with explicit exploration-harm accounting.
5. **Priority 5 (Track A, Evaluation Only):** `OPP-019` PPAT (`github.com/kiaashour/PPAT`) strictly scoped to aggregate test-pool safety auditing + `OPP-016` Thm. 5.4 judge-adoption boundary screen.

---

## Active Unresolved Research Questions & Next Exploration Branches (RADAR-003+)

- **Unresolved Technical Questions:** (1) How to extend `OPP-022`'s sharp CVaR certificates and TIV auditing when *observed* labels ($S=1$) are themselves noisy/correlated detector outputs rather than verified ground truth? (2) How do high-dimensional neural world models preserve partial-identification bounds without low-dimensional Euclidean Lipschitz constants (`OPP-021`)? (3) Can multi-view likelihood-ratio monitor ensembles close `OPP-050`'s $A$-cryptic blind spots without prior knowledge of post-shift $T$?
- **Recommended Next Campaigns:**
  1. **PI Review & Separate Experimental Commission:** Review `RADAR002_EPISTEMIC_TRANSFER_BRIEF.md` and `RADAR002_ICML_NOVELTY_AUDIT.md` ahead of the **January 14, 2027 AoE** ICML 2027 abstract deadline (full paper **January 22, 2027 AoE**).
  2. **RADAR-003 (Deep-Read Next Wave):** Full-text verification of `OPP-001` (*Safety from Honesty*, `arXiv:2606.29657`), `OPP-031` (*Diagnosing Correlated Contamination in Judge Calibration Anchors*, `arXiv:2609.08826`), and top AIWILD / TAE workshop posters once OpenReview access or arXiv preprints appear.
  3. **RADAR-004 (Rare-Event Simulation & Formal Runtime Verification):** Cross-domain discovery in OR rare-event importance sampling, control barrier functions, and runtime verification.
  4. **RADAR-005 (Blind Evaluation Panel):** Run a blind PI usefulness evaluation comparing Research Radar against simple retrieval baselines (replacing any unvalidated schema heuristic with empirically validated feedback models).
