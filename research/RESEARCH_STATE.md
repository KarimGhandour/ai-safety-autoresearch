# Research Radar — Persistent Scientific State (`RADAR-005`)

**Last Updated:** 2026-12-12T15:16:00Z  
**Active Campaign:** `RADAR-005` (`ICML27-LH001` Independent Cross-Agent Scientific Audit & Unified Claim–Evidence Review)  
**Active Branch:** `radar-005` (branched cleanly from accepted RADAR-004 commit `a2dc9ce886e05587addfaf52b08af927b3ccb60d`)  
**Preserved Immutable Milestones:**
- `radar-001`: `12a2832c3d1c6bde4c8ff969f5170be245320dbb` (`results/RADAR-001/` untouched)
- `radar-002`: `c4be6ac01f57a264795090e2b2177fa09528c486` (`results/RADAR-002/` untouched)
- `radar-003`: `22d7468e1ec61396f2327ac8f4993a7a499287fc` (`results/RADAR-003/` untouched)
- `radar-004`: `a2dc9ce886e05587addfaf52b08af927b3ccb60d` (`results/RADAR-004/` untouched)
- `research/icml27-neon-validation`: `73e2859a03e4f8aa3ac9df09871a4d3cc83ff609` (preserved Neon EA-007F campaign + verified Git bundle; private manuscript strictly excluded)  
**Audited Partner Experimental Milestone:** Astra (`KarimGhandour/epistemic-predictor` @ `cc415a9d33e1ad318be8369a49165c567080a95f`; read-only, untouched).  
**GitHub Exchange Handoff:** `research/icml27_exchange/neon/reviews/NEON-0004.json` (responding to `ASTRA-0001`, `ASTRA-0002`, `ASTRA-0003`).

---

## Top Scientific Audit Findings Established by RADAR-005

1. **Preservation & `52/52` Deterministic Reconstruction (`research/icml27-neon-validation` @ `73e2859`):** Preserved original freeze `a817ec2`, mechanical `np.sort(rng.choice(...))` fix `5e77f0c`, pre-fix faulty `F2` disclosure (`pre_fix_faulty_f2_record.json`), raw `.npz` (`0.00e+00`) contrast verification, exact `P2` second-order difference-in-gains algebra (`-0.024122 - (+0.039280) = -0.063402`, falsified), and clean end-to-end replay (`52/52`, `max_abs_diff = 0.00e+00`) plus standalone verified Git bundle (`SHA-256 4efd9465...`).
2. **Complete Resolution of Neon (`+0.42213`) vs. Astra (`+0.20418`) on Coin Flip `JST`:** Verified `0` test-set prompt/JST leakage in both pipelines. Both EM implementations collapse identically (`0.89360` vs `0.89331`). The entire `0.218` gap comes from one training-set estimand choice: Astra excluded all `971` `JST` rows globally from training (`tr = (fold != f) & ~stress`, sanitizing training failure rate to `0%`, driving supervised `AUROC` to `0.028` and ridge Brier to `0.68942`); Neon kept natural prompt-grouped training folds (`14.63%` natural failure rate, `judge_ridge = 0.47120`). Under Neon's natural contract, Astra's own `logistic(p=0.008)` drops from `0.69155` to `0.45409` while EM stays pinned at `0.893`–`0.901`.
3. **Cross-Agent Convergence on `LJER` & Negative Youden's-$J$ Grounding:** Independent agreement across binomial (`1.634` vs `1.584`), Beta-Binomial (`1.292` vs `1.304`, `P3 = +0.2796`, Holm `p=0.0375`), and logistic (`0.367` vs `0.353`) models. Astra's `beta2avg` (`0.439` `verbatim`) confirms cross-judge residual dependence explains the `~0.95`-nat gap; Zhang & Martinez (2026, `arXiv:2510.23874v5`) explain `VBH noref` `AUROC ~ 0.30–0.33` via negative Youden's $J = -0.212 < 0$.
4. **Adversarial Audit of `P4` (`+0.659 pp`) & Sequential Betting E-Process:** `P4` is mathematically/computationally valid and conservative (`+0.862 pp`, `32/32` fits positive at exact eval-panel net match `.290000`), **subject to mandatory disclosure** that inherited `run_ea007d3.py` leaves `standard = 0.88` unshifted under `excluded` (aliasing the calibration channel while corrupting probes; notably `sensor` also reverses at `+0.677 pp`). Formal e-process supermartingale proof holds strictly under the stipulated finite Bernoulli point-null filtration (Ramdas et al. 2023; Berger 1982) and is NOT a universal guarantee under covariate-adaptive auditing or channel aliasing.
5. **Unified Claim–Evidence Positioning:** 6 core manuscript claims are independently validated across BOTH implementations, 3 unique validated contributions per agent are strictly bounded by scope disclosures, and 4 overclaims / falsified claims (`P2`, universal e-process guarantees, generic JST ranking failure, unrestricted Scientist AI claims) are explicitly quarantined.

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
