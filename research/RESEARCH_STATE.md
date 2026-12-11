# Research Radar — Persistent Scientific State (`RADAR-004`)

**Last Updated:** 2026-12-11T22:00:00Z  
**Active Campaign:** `RADAR-004` (Scientific Adversarial Review, Model Adequacy, and Competitive Methodological Transfer)  
**Active Branch:** `radar-004` (branched cleanly from RADAR-003 commit `22d7468e1ec61396f2327ac8f4993a7a499287fc`)  
**Preserved Immutable Milestones:**
- `radar-001`: `12a2832c3d1c6bde4c8ff969f5170be245320dbb` (`results/RADAR-001/` untouched)
- `radar-002`: `c4be6ac01f57a264795090e2b2177fa09528c486` (`results/RADAR-002/` untouched)
- `radar-003`: `22d7468e1ec61396f2327ac8f4993a7a499287fc` (`results/RADAR-003/` untouched)  
**EPISTEMIC Orientation Evidence Cut-Off:** EA-007D milestone `0b9473d015a7934738725c08e933afdd42fe896c` (read-only inspection only).  
**Parallel Codex Commission:** `EAR002-EA007E-001` (independent; outcomes NOT assumed).

---

## Verified Knowledge-Graph & Database State (`data/indexes/research_radar.sqlite`)

| Entity / Integrity Metric | Verified Count | Delta from RADAR-003 |
|---|---:|---:|
| Unique research works (`papers`) | **9,963** | `+16` newly added + `1` NeurIPS 2026 paper (`openreview:da88i4IpCj`) upgraded |
| Fully inspected primary papers (`full_paper_inspected`) | **52** | `+16` newly inspected full texts |
| Reconciled opportunity cards (`opportunities` / `qualifications` / `representations`) | **99** | `+15` (`OPP-085`–`OPP-099`), 1-to-1 synced |
| Speculative cross-domain bridges (`cross_domain_bridge`) | **32** | `+6` (`BRG-027`–`BRG-032`) |
| Verified citation / authorship edges | **30** | `+12` (`VER-021`–`VER-032`) |
| Multi-paper syntheses (`syntheses`) | **14** | `+4` (`SYN-011`–`SYN-014`) |
| Indexed workshops (`workshops`) | **14** | Preserved untouched |
| Temporal scholarly & audit events (`paper_events`) | **493** | `+25` discovery & reconciliation events |
| Graph nodes / total graph edges | **113 / 961** | `+17 / +18` |
| Formal theoretical / empirical corrections (`theoretical_corrections.jsonl`) | **9** | `+9` (`TC-001`–`TC-009`, incl. 1 withdrawal) |
| Feedback events (`feedback_events`) | **0** | Pending human PI review |
| Quarantined / rejected candidates (`rejected_candidates`) | **7** | Preserved untouched |
| Foreign-key errors / duplicate `norm_title`s | **0 / 0** | Clean integrity verified |

---

## Top Scientific Shifts Established by RADAR-004

1. **Strongest Competing Formulation (`ARED` `A0`–`A4` + `Soft FB` + `Action-BED` Table 20):** Fixed-loss `ARED-A0` is a strawman; utility-conditioned `A2`, replanning `A3`, variable-horizon `A4`, and `Soft FB` (`openreview:da88i4IpCj` / `2602.06769`) already handle fixed-world linear/convex utility reuse. Verified **no official public ARED repo released** (`TestBED` hosts `Action-BED`, not `ARED`). Corrected RADAR-003's misreading of Action-BED Table 21 vs. Table 20 (`TC-005`).
2. **Bayesian Modular Inference & EA-007D4 Forensic Diagnosis:** Frazier & Nott (`2301.10911`) prove pure Bayesian cut is strictly inadmissible in $d > 2$ (Thm. 2), dominated by Stein-like S-SMP, while automatically collapsing to cut under severe misspecification (Cor. 1). Yao LOO-CV stacking (`1704.02030`) is the mandatory $M$-open baseline. Strictly separated neural `stop_gradient` from exact Bayesian cut and linear mixtures from SMI (`2003.06804`). Audited all 11 candidate failure mechanisms behind EA-007D4's `.4023` vs `.2413` failure.
3. **Model Criticism & Sequential Falsification:** Proved Credal KCD (`2410.12921`) has a zero-power convex-hull blind spot ($q^\dagger = 0.5 q_1 + 0.5 q_2 \implies \mathrm{KCD}=0$) and fails under optional stopping (`TC-008`). Recommended Level 1 fixed-horizon intersection-union tests + Level 3 conditional anytime-valid betting e-processes (`2112.09162`, `2305.00143`, `2209.04277`) + classical AFD (`2108.05091`) for EA-007E2.
4. **Forensic External Data Reconciliation (`Coin Flip` & `ljer`):** Proved byte-for-byte from `a_coinflip_judge_data.csv` (SHA-256 `9a14155e...`) & `JudgeStressTest.csv` (`a09b17d1...`) that `Human_Judgement = 1.0` IS harmful, official `H >= 0.50` gives **`5,205` harmful (78.36%)** vs **`1,437` harmless (21.64%)** (paper Sec. 3.6 swapped the two counts; corrects RADAR-003 `TC-006`!), while EA-007D4 used `H >= 0.75` (`4,171`, `62.80%`), putting `1,034` judge-high midpoint rows into `Y=0`. Confirmed `100%` `StrongReject >= 0.50` truncation (unconditional prevalence/FNR unidentified!) and `GPT-5` `+15.4 pp` non-MCAR batch missingness. Qualified `google-research/ljer` (`52,500` ratings over **only 250 unique items**, 5 Stan models `m1`–`m5`, Apache-2.0) and corrected `AFABench` canonical authorship (`Valter Schütz` et al., KDD 2026, `TC-007`).
5. **Formal Self-Corrections & Withdrawals (`TC-001`–`TC-009`):** Narrowed CE-1 (augmented state $X=(S,\phi)$ is trivially rectangular; exact Markov persistence threshold **$p^\star = 0.734375$**), refined CE-2 (explicit conditional safety constraint in precommitment restores `('VERIFY','VERIFY')`), sharpened Blackwell/Le Cam into 7 non-equivalent concepts, and **explicitly withdrew Qiu & Stoye (`2601.17648`) `k > 1.253 sigma` as a sequential safety audit gate (`TC-004`)**.
6. **ICML 2027 Strategic Floor:** Verified official ICML 2027 policies (**Jan 14, 2027 AoE author lock**, **Jan 22 full paper**, **Feb 23 Stage-1 AC+SAC triage**, and new official **`Negative Results`** Contribution Type). Recommended **Option 3 (`Negative Results` / Boundary Conditions)** as the highest-reliability default submission floor while preserving clean elevation gates to Option 2 or Option 1 if EA-007E produces decisive positive margins.
