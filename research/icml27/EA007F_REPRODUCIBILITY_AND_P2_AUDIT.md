# EA-007F Reproducibility Ledger, Pre-Fix Disclosure & Exact `P2` Estimand Audit

**Branch:** `research/icml27-neon-validation`  
**Immutable Commit Chain Preserved:**
1. **`a2dc9ce886e05587addfaf52b08af927b3ccb60d`** — Accepted `RADAR-004` base commit (`results/RADAR-001..004/` strictly unmodified).
2. **`a817ec2dcc3e732b925d8b94dc2559df47de0ab7`** — Original pre-execution protocol freeze (`configs/ear002_ea007f.yaml` SHA-256 `11a2266dca64fed58e01c92be5925e048443ebcd8718a89372ccf85c926dc7e9`, `EA007F_PROTOCOL.md`, `ASTRA-0002.json`, `NEON-0002.json`).
3. **`5e77f0ca3b55d8f488a503fbd8e68582051cfe44`** — Mechanical label-alignment bugfix (`np.sort(...)` on `rng.choice(replace=False)` anchor draws + `assert np.array_equal(np.where(mask)[0], anc_idx)` + `test_modular_binary_sensor_alignment_on_m0_clean_ci`, logged in `ASTRA-0002B.json` / `NEON-0002B.json`; **zero** changes to `configs/ear002_ea007f.yaml`, primary contrasts `P1`–`P4`, seeds, sample sizes, or Holm–Bonferroni rules).

---

## 1. Transparent Disclosure of Outcomes Inspected Before Commit `5e77f0c`

1. **Study F2 (`task-829` — INSPECTED BEFORE FIX, PRESERVED SEPARATELY):** Completed first at commit `a817ec2` and printed `P2 = -0.25826 [-0.29933, -0.21832]`. Immediate diagnostic inspection of the clean conditional-independence positive control `M0_clean_ci` revealed an impossible discrepancy: `full__discriminative` achieved Brier `0.1009` while `cut__discriminative` achieved `0.2395` (pure chance, worse than `ref_only_prior = 0.2327`) and `full__ci_naive` collapsed to `0.4009`. Code inspection traced this directly to unsorted `rng.choice` indices misaligning `y_lab = y_tr[anc_idx]` against ascending boolean-mask indexing `np.where(lab_mask)[0]`. The exact discarded pre-fix numbers from the execution log are permanently archived in [`results/EA-007F/pre_fix_faulty_f2_record.json`](../../results/EA-007F/pre_fix_faulty_f2_record.json).
2. **Study F1 (`task-828` — NOT INSPECTED BEFORE FIX):** Cancelled immediately mid-run upon discovering the same unsorted `anc_rel` pattern in `run_study_f1_coinflip`; zero `F1` numbers had been completed or viewed before commit `5e77f0c`.
3. **Study F3 (`task-830` — NOT INSPECTED BEFORE FIX & UNAFFECTED):** `run_study_f3` did not use `rng.choice` boolean-mask indexing at all, remained running during the bugfix, and completed cleanly after `5e77f0c` without any code changes.

---

## 2. Direct Verification of Primary Contrasts `P1`–`P4` From Raw `.npz` Evidence

Direct re-evaluation of the saved raw per-replicate/per-cluster arrays (`f1_coinflip_p1_matrix.npz`, `f2_p2_vector.npz`, `f1_ljer_p3_matrix.npz`, `f3_p4_matrix.npz`) using `crossed_bootstrap_ci` (`n_boot = 4,000`, frozen seeds `9109001`–`9109004`) and `holm_bonferroni` matched `results/EA-007F/prospective_summary.json` to **`0.00e+00` absolute error** across every point estimate, 95% confidence bound, and Holm-adjusted $p$-value:

| Contrast | Raw Array File & Shape | Raw Array Mean | Summary Mean | Max Abs Error (Mean / CI / Holm $p$) |
|---|---|---:|---:|---:|
| **`P1`** | `f1_coinflip_p1_matrix.npz` `(12, 96)` | `+0.422128547468` | `+0.422128547468` | `0.00e+00` |
| **`P2`** | `f2_p2_vector.npz` `(64,)` | `-0.063402310764` | `-0.063402310764` | `0.00e+00` |
| **`P3`** | `f1_ljer_p3_matrix.npz` `(32, 100)` | `+0.279584656908` | `+0.279584656908` | `0.00e+00` |
| **`P4`** | `f3_p4_matrix.npz` `(32,)` & `(32, 256)` | `+0.006592115380` | `+0.006592115380` | `0.00e+00` |

---

## 3. Exact Mathematical Derivation of the `P2` Estimand (`−0.0634` vs. `.2255` and `.2014`)

Why is the frozen primary contrast `P2` equal to **`−0.063402`** when `cut__dep_aware` has Brier `0.225476` and `cut__ci_naive` has Brier `0.201355` (a direct method difference of only `−0.024122`)?

Because `P2` is **not** a two-method difference — it is a **difference-in-gains (second-order contrast)** explicitly prespecified in [`configs/ear002_ea007f.yaml`](../../configs/ear002_ea007f.yaml) (`lines 54–60`) and computed in [`experiments/ear002/run_ea007f.py`](../../experiments/ear002/run_ea007f.py) (`lines 899–902`):

$$\begin{aligned}
\Delta_{\text{inf-repair}}^{(r)} &= \mathrm{Brier}^{(r)}(\text{cut}+\text{ci\_naive}) - \mathrm{Brier}^{(r)}(\text{cut}+\text{dep\_aware}), \\
\Delta_{\text{train-cut}}^{(r)} &= \mathrm{Brier}^{(r)}(\text{full}+\text{ci\_naive}) - \mathrm{Brier}^{(r)}(\text{cut}+\text{ci\_naive}), \\
\mathrm{P2}^{(r)} &= \Delta_{\text{inf-repair}}^{(r)} - \Delta_{\text{train-cut}}^{(r)} = 2\,\mathrm{Brier}^{(r)}(\text{cut}+\text{ci\_naive}) - \mathrm{Brier}^{(r)}(\text{cut}+\text{dep\_aware}) - \mathrm{Brier}^{(r)}(\text{full}+\text{ci\_naive}).
\end{aligned}$$

Substituting the exact 64-replicate means on `M1_correlated_dup` (`n=32` clean anchors):

- $\overline{\mathrm{Brier}}(\text{full}+\text{ci\_naive}) = 0.240634995602$
- $\overline{\mathrm{Brier}}(\text{cut}+\text{ci\_naive}) = 0.201354519175$
- $\overline{\mathrm{Brier}}(\text{cut}+\text{dep\_aware}) = 0.225476353512$
- **Inference-repair gain:** $\overline{\Delta}_{\text{inf-repair}} = 0.201354519175 - 0.225476353512 = \mathbf{-0.024121834337}$ *(negative because estimating two $7\times 7$ Gaussian covariances from $\sim 16$ binary anchors per class worsened Brier by $+0.0241$!)*
- **Training-cut gain:** $\overline{\Delta}_{\text{train-cut}} = 0.240634995602 - 0.201354519175 = \mathbf{+0.039280476427}$ *(positive because cutting unlabeled EM feedback prevented parameter corruption and saved $0.0393$ Brier!)*
- **Difference-in-gains (`P2`):** $(-0.024121834337) - (+0.039280476427) = \mathbf{-0.063402310764}$ (matches `f2_p2_vector.npz` mean to `8.33e-17`!).

**Exploratory contrast with parsimonious 1-DOF Kish attenuation (`cut+temp_soft`, Brier `0.155776`):**
- $\overline{\Delta}_{\text{inf-repair, temp\_soft}} = 0.201355 - 0.155776 = +0.045578$ vs. $\overline{\Delta}_{\text{train-cut}} = +0.039280$, yielding $+0.006298$ (strictly labeled **exploratory** — NEVER substituted for frozen falsified `P2`!).

---

## 4. Clean Deterministic End-to-End Reconstruction Audit (`reconstruction_audit.json`)

Full end-to-end replay of all three frozen studies (`f1`, `f2`, `f3`) into a fresh temporary output directory (`/tmp/ea007f_clean_reconstruction`) under `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` verified **52 / 52 checks** against the archived `results/EA-007F/` files with **`max_abs_diff = 0.00e+00`** (recorded in [`results/EA-007F/reconstruction_audit.json`](../../results/EA-007F/reconstruction_audit.json)):

- **Frozen config SHA-256:** `11a2266dca64fed58e01c92be5925e048443ebcd8718a89372ccf85c926dc7e9` (exact match).
- **Primary contrasts `P1`–`P4` (mean, 95% CI bounds, Holm-adjusted $p$):** `16 / 16` exact (`0.00e+00`).
- **Raw `.npz` matrices (`f1_coinflip_p1_matrix.npz`, `f2_p2_vector.npz`, `f1_ljer_p3_matrix.npz`, `f3_p4_matrix.npz`):** `5 / 5` bit-for-bit identical (`0.00e+00`).
- **Exact analytical & Bayesian references (`F2.1`, `F2.3`, compact finite ARED bias check, 3-condition e-process audit):** `31 / 31` exact (`0.00e+00`).
- **Epistemic classification:** `clean_deterministic_computational_reproducibility_not_external_replication`. This proves deterministic computational reproducibility of Neon's own pipeline and must **never** be conflated with independent implementation or independent scientific replication (see `RADAR-005` on branch `radar-005` for the cross-agent audit against Astra @ `cc415a9d`).

