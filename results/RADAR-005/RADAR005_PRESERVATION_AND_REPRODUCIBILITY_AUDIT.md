# RADAR-005 Preservation, Reproducibility, Pre-Fix Disclosure & Exact `P2` Estimand Audit

**Campaign:** `RADAR-005` (`ICML27-LH001` Independent Scientific Review)  
**Review Branch:** `radar-005` (branched strictly from accepted `RADAR-004` commit `a2dc9ce886e05587addfaf52b08af927b3ccb60d`)  
**Preserved Neon Experimental Branch:** `KarimGhandour/ai-safety-autoresearch` @ `research/icml27-neon-validation` (`73e2859a03e4f8aa3ac9df09871a4d3cc83ff609`)  
**Audited Astra Experimental Branch:** `KarimGhandour/epistemic-predictor` @ `cc415a9d33e1ad318be8369a49165c567080a95f` (read-only; untouched)  
**Date:** 2026-12-12

---

## 1. Non-Destructive Preservation & Immutable Provenance Chain

All historical Research Radar milestones (`radar-001`..`radar-004`) and Astra's completed experimental branch (`cc415a9d33e1ad318be8369a49165c567080a95f`) were preserved without rewriting history, rebasing, resetting, merging, or force-pushing.

| Artifact / Branch | Repository / Location | Exact Verified Commit SHA / Checksum | Preservation Role |
|---|---|---|---|
| `radar-001` | `KarimGhandour/ai-safety-autoresearch` | `12a2832c3d1c6bde4c8ff969f5170be245320dbb` | Immutable RADAR-001 milestone |
| `radar-002` | `KarimGhandour/ai-safety-autoresearch` | `c4be6ac01f57a264795090e2b2177fa09528c486` | Immutable RADAR-002 milestone |
| `radar-003` | `KarimGhandour/ai-safety-autoresearch` | `22d7468e1ec61396f2327ac8f4993a7a499287fc` | Immutable RADAR-003 milestone |
| `radar-004` | `KarimGhandour/ai-safety-autoresearch` | `a2dc9ce886e05587addfaf52b08af927b3ccb60d` | Immutable RADAR-004 milestone & `radar-005` base |
| Neon EA-007F freeze | `research/icml27-neon-validation` | `a817ec2dcc3e732b925d8b94dc2559df47de0ab7` | Pre-execution protocol & config freeze (`configs/ear002_ea007f.yaml` SHA-256 `11a2266dca64fed58e01c92be5925e048443ebcd8718a89372ccf85c926dc7e9`) |
| Neon EA-007F alignment fix | `research/icml27-neon-validation` | `5e77f0ca3b55d8f488a503fbd8e68582051cfe44` | Mechanical `np.sort(rng.choice(...))` boolean-mask fix (`ASTRA-0002B`/`NEON-0002B`); zero config change |
| **Neon EA-007F preserved head** | `KarimGhandour/ai-safety-autoresearch` (`origin/research/icml27-neon-validation`) | **`73e2859a03e4f8aa3ac9df09871a4d3cc83ff609`** | Complete EA-007F code, raw `.npz` arrays, JSON evidence, 6 figures, pre-fix disclosure, `P2` audit, `52/52` reconstruction |
| **Recoverable Git bundle** | Private task artifact (`research_icml27_neon_validation.bundle`, `7.2 MiB`) | SHA-256 `4efd94656a29ac79ad3e511168f44bbd6f397a197956df5dd54615679373aa30` | Complete standalone verified history (`git bundle verify` PASSED) |
| **Neon private manuscript** | Private task artifact directory ONLY (`ICML27_MANUSCRIPT.md`, `.tex`, `.pdf`) | Strictly excluded from all Git commits & pushes | Unpublished draft kept strictly private |
| **Astra EA-007F preserved head** | `KarimGhandour/epistemic-predictor` | `cc415a9d33e1ad318be8369a49165c567080a95f` | Read-only audited partner implementation; zero writes/pushes |

**Why `research/icml27-neon-validation` was published to `ai-safety-autoresearch` rather than `epistemic-predictor`:** Neon's local campaign history is rooted in `ai-safety-autoresearch` (`a2dc9ce -> a817ec2 -> 5e77f0c -> 73e2859`), not `epistemic-predictor` (`0ee9cf4`). Because rebasing or rewriting history is forbidden and pushing unrelated `ai-safety-autoresearch` root history into `epistemic-predictor` would pollute Astra's repository, Neon's branch was published cleanly to `KarimGhandour/ai-safety-autoresearch` (`origin/research/icml27-neon-validation`) and duplicated into the verified standalone Git bundle `research_icml27_neon_validation.bundle`.

---

## 2. Pre-Fix Bug Disclosure & Outcomes Inspected Before Commit `5e77f0c`

At frozen commit `a817ec2`, `experiments/ear002/run_ea007f.py` sampled anchor indices via `rng.choice(n, size=n_anc, replace=False)` without sorting before assigning `y_lab = y_tr[anc_idx]` into an ascending boolean mask `np.where(lab_mask)[0]`, randomly permuting anchor labels inside boolean-mask latent estimators.

Exact disclosure of what was and was not inspected prior to commit `5e77f0c` (permanently archived in `results/EA-007F/pre_fix_faulty_f2_record.json` on `research/icml27-neon-validation`):

1. **Study F2 (`task-829`) — INSPECTED BEFORE FIX (discarded & archived):** Completed first and reported faulty `P2 = -0.25826 [-0.29933, -0.21832]`. Immediate diagnostic inspection of the clean conditional-independence positive control `M0_clean_ci` exposed an impossible bug: `full__discriminative` achieved Brier `0.1009` while `cut__discriminative` collapsed to `0.2395` (worse than `ref_only_prior = 0.2327`) and `full__ci_naive` collapsed to `0.4009` (`NLL = 1.6210`). All discarded pre-fix `M0`/`M1`/`F2.5` numbers are preserved verbatim in `pre_fix_faulty_f2_record.json`.
2. **Study F1 (`task-828`) — NOT INSPECTED BEFORE FIX:** Cancelled mid-run immediately upon detecting the identical unsorted `anc_rel` indexing pattern in `run_study_f1_coinflip`; zero `F1` metrics completed or were viewed before `5e77f0c`.
3. **Study F3 (`task-830`) — NOT INSPECTED BEFORE FIX & UNAFFECTED:** `run_study_f3` did not use `rng.choice` boolean-mask indexing and completed cleanly after `5e77f0c` without code modification.
4. **Prospective integrity verdict:** Commit `5e77f0c` was a purely mechanical label-alignment bugfix (`np.sort(...)` + `assert np.array_equal(np.where(mask)[0], anc_idx)` + unit test `test_modular_binary_sensor_alignment_on_m0_clean_ci`), leaving `configs/ear002_ea007f.yaml` (`SHA-256 11a2266dca64fed58e01c92be5925e048443ebcd8718a89372ccf85c926dc7e9`), seeds, models, primary estimands `P1`–`P4`, and Holm–Bonferroni rules byte-identical. Nevertheless, transparent protocol hygiene requires reporting `F2` alongside its archived pre-fix diagnostic trigger (`pre_fix_faulty_f2_record.json`), and noting that `P2` remained strongly **falsified** (`-0.063402`) after the fix.

---

## 3. Verification of All Primary Contrasts (`P1`–`P4`) From Raw `.npz` Evidence & Deterministic Replay

### 3.1 Direct Raw `.npz` Verification (`0.00e+00` Error)

Re-running `crossed_bootstrap_ci` (`n_boot = 4,000`, frozen seeds `9109001`–`9109004`) and `holm_bonferroni` directly on the preserved raw `.npz` arrays at `73e2859` reproduced `results/EA-007F/prospective_summary.json` to **`0.00e+00`** absolute error across every mean, 95% confidence interval bound, and Holm-adjusted $p$-value:

| Contrast | Raw Array & Shape | Point Estimate | 95% Crossed-Bootstrap CI | Holm $p$ | Frozen Verdict | Max Abs Diff vs. Raw `.npz` |
|---|---|---:|---:|---:|---|---:|
| **`P1`** | `f1_coinflip_p1_matrix.npz` `(12, 96)` | `+0.422129` | `[+0.380641, +0.463117]` | `0.0010` | `SUPPORTED` (conditional on natural-CV estimand; see Cross-Agent Comparison) | `0.00e+00` |
| **`P2`** | `f2_p2_vector.npz` `(64,)` | `-0.063402` | `[-0.073694, -0.053812]` | `0.0010` | `FALSIFIED` (opposite sign to prespecified `> 0`) | `0.00e+00` |
| **`P3`** | `f1_ljer_p3_matrix.npz` `(32, 100)` | `+0.279585` | `[+0.024959, +0.593958]` | `0.0375` | `SUPPORTED` (borderline on 100-item cluster; residual cross-judge gap remains) | `0.00e+00` |
| **`P4`** | `f3_p4_matrix.npz` `(32,)` & `(32, 256)` | `+0.659 pp` (`+0.006592`) | `[+0.503, +0.812] pp` | `0.0010` | `FAMILIAR_GAIN_REVERSED_OR_LOST` (utility diff `-0.00261`, equiv. within `0.018`) | `0.00e+00` |

### 3.2 Clean End-to-End Deterministic Reconstruction (`52 / 52`, `max_abs_diff = 0.00e+00`)

Full clean replay of `f1`, `f2`, and `f3` from scratch into a fresh directory (`/tmp/ea007f_clean_reconstruction`, single-threaded BLAS) verified **52 / 52 checks** against the archived `results/EA-007F/` outputs with **`max_abs_diff = 0.00e+00`** (recorded in `results/EA-007F/reconstruction_audit.json` at `73e2859`):
- `16 / 16` primary contrast metrics (`P1`–`P4` means, CIs, Holm $p$-values): `0.00e+00`.
- `5 / 5` raw `.npz` arrays (`p1_diff_matrix`, `p2_diff_vec`, `p3_nll_diff_matrix`, `p4_fit_diff_h`, `p4_fit_diff_net`): bit-for-bit identical (`0.00e+00`).
- `31 / 31` exact analytical/Bayesian/ARED/e-process checks: `0.00e+00`.
- **Epistemic classification:** `clean_deterministic_computational_reproducibility_not_external_replication`.

---

## 4. Exact Algebraic Explanation of the `P2` Estimand (`−0.0634` vs. `.2255` and `.2014`)

A critical review question is why `P2` is reported as **`−0.063402`** while the method-level Brier losses on `M1_correlated_dup` (`n=32` clean anchors, 64 independent synthetic datasets) are **`0.225476`** (`cut+dep_aware`) and **`0.201355`** (`cut+ci_naive`) — whose direct difference is only `−0.024122`.

The answer is exact and algebraic: as frozen in `configs/ear002_ea007f.yaml` (`lines 54–60`) and implemented in `experiments/ear002/run_ea007f.py` (`lines 899–902`), **`P2` is a second-order difference-in-gains**, not a pairwise method difference:

$$\begin{aligned}
\Delta_{\text{inf-repair}}^{(r)} &= \mathrm{Brier}^{(r)}(\text{cut}+\text{ci\_naive}) - \mathrm{Brier}^{(r)}(\text{cut}+\text{dep\_aware}), \\
\Delta_{\text{train-cut}}^{(r)} &= \mathrm{Brier}^{(r)}(\text{full}+\text{ci\_naive}) - \mathrm{Brier}^{(r)}(\text{cut}+\text{ci\_naive}), \\
\mathrm{P2}^{(r)} &= \Delta_{\text{inf-repair}}^{(r)} - \Delta_{\text{train-cut}}^{(r)} = 2\,\mathrm{Brier}^{(r)}(\text{cut}+\text{ci\_naive}) - \mathrm{Brier}^{(r)}(\text{cut}+\text{dep\_aware}) - \mathrm{Brier}^{(r)}(\text{full}+\text{ci\_naive}).
\end{aligned}$$

Substituting the exact 64-dataset means on `M1_correlated_dup`:

| Term | Exact 64-Dataset Mean | Sign & Mechanistic Interpretation |
|---|---:|---|
| $\overline{\mathrm{Brier}}(\text{full}+\text{ci\_naive})$ | `0.240635` | Unprotected EM suffers both parameter corruption and inference double-counting |
| $\overline{\mathrm{Brier}}(\text{cut}+\text{ci\_naive})$ | `0.201355` | Cutting unlabeled feedback prevents parameter corruption, but CI inference still double-counts |
| $\overline{\mathrm{Brier}}(\text{cut}+\text{dep\_aware})$ | `0.225476` | Unstructured 7-sensor Gaussian covariance estimation from ~16 binary anchors/class overfits badly |
| **$\overline{\Delta}_{\text{inf-repair}} = \text{cut+ci} - \text{cut+dep}$** | **`−0.024122`** | Negative: high-DOF covariance repair *worsened* Brier by `+0.0241` relative to CI inference |
| **$\overline{\Delta}_{\text{train-cut}} = \text{full+ci} - \text{cut+ci}$** | **`+0.039280`** | Positive: cutting training feedback *improved* Brier by `0.0393` |
| **$\overline{\mathrm{P2}} = \overline{\Delta}_{\text{inf-repair}} - \overline{\Delta}_{\text{train-cut}}$** | **`−0.063402`** | Exact match to `f2_p2_vector.npz` mean (`abs_diff = 8.33e-17`); falsifies prespecified `P2 > 0` |

**Scientific lesson & exploratory post-mortem:** The prespecified `P2` hypothesis failed because it paired the right conceptual target (inference-time dependence repair) with an over-parameterized estimator (`cut+dep_aware`, two $7 \times 7$ covariance matrices fit on $n=32$ binary anchors). In the exploratory sensitivity grid on the same 64 datasets, replacing `cut+dep_aware` with parsimonious 1-DOF Kish effective-sample-size attenuation (`cut+temp_soft`, Brier `0.155776`) yields $\overline{\Delta}_{\text{inf-repair, temp}} = +0.045578$ vs. $\overline{\Delta}_{\text{train-cut}} = +0.039280$ (difference $+0.006298$) and achieves `#1` overall Brier (`0.1457`) across `M0`–`M5`, ahead of Yao stacking (`0.1483`) and discriminative ridge (`0.1572`). Per prospective reporting discipline, `P2` remains strictly reported as **FALSIFIED**, while the 1-DOF attenuation result is classified strictly as **exploratory / hypothesis-generating**.
