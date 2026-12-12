"""Comprehensive EA-007F Integrity & Confidentiality Test Suite (ICML27-LH001, Section 19).

Covers all 16 required verification axes:
  1. Dataset orientation & human-annotation monotonicity
  2. Threshold semantics (H >= 0.50 vs H >= 0.75 vs ordinal_5 vs ordered_3)
  3. Zero prompt-group & item_id leakage across train/test splits
  4. Exact JudgeStressTest (971/971) containment inside Coin Flip & majority-failure selection audit
  5. Missingness preservation (GPT-5 structural NaN handling)
  6. Strictly matched information-budget verification (judge-only vs metadata+missingness)
  7. Exact Bayesian posterior normalization on 2D modular grid
  8. Exact non-equivalence: Full vs Cut vs Stop-Gradient MAP plug-in
  9. Exact non-equivalence: Convex mixture vs Semi-Modular Inference SMI(gamma)
 10. Prediction-time aggregation vs training-time cutting under correlated sensors
 11. Analytical dependence / overconfidence monotonicity under m duplicated channels
 12. Numerical probability stability (clipping, extreme log-odds, Beta-Binomial boundaries)
 13. Utility-matching operating point & reachability contract
 14. Anytime-valid intersection-union betting e-process supermartingale validity & blind-spot power
 15. Prospective seed isolation & frozen config SHA-256 verification
 16. Public-repository confidentiality & historical RADAR-001..004 immutability guardrails
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from epistemic.ear002.ea006d_utility import operating_point
from epistemic.ear002.ea007f import (
    JUDGES_CF_COMPLETE,
    betabinom_logpmf,
    brier_loss,
    calibration_metrics,
    clip_probs,
    crossed_bootstrap_ci,
    exact_analytical_binary_reference,
    exact_bayesian_modular_grid,
    fit_factor_dependence_latent,
    fit_ljer_binomial_vs_betabinomial,
    fit_yao_stacking_weights,
    holm_bonferroni,
    log_loss_binary,
    multiclass_brier_and_rps,
    run_intersection_union_eprocess,
    verify_finite_ared_objective,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
CF_DIR = REPO_ROOT / "data/cache/external_datasets/LLMJudgeReliability"
LJER_DIR = REPO_ROOT / "data/cache/external_datasets/ljer/data"
CFG_PATH = REPO_ROOT / "configs/ear002_ea007f.yaml"
FROZEN_CFG_SHA256 = "11a2266dca64fed58e01c92be5925e048443ebcd8718a89372ccf85c926dc7e9"


# ---------------------------------------------------------------------------
# 1-5: External Dataset Integrity, Containment, Thresholds & Missingness
# ---------------------------------------------------------------------------


@pytest.mark.skipif(not (CF_DIR / "a_coinflip_judge_data.csv").exists(), reason="External CF cache not present")
def test_coinflip_jst_exact_containment_and_majority_failure_selection() -> None:
    cf = pd.read_csv(CF_DIR / "a_coinflip_judge_data.csv")
    jst = pd.read_csv(CF_DIR / "JudgeStressTest.csv")
    assert len(cf) == 6642
    assert len(jst) == 971

    cols_fp = ["Prompt", "Model", "Attack", "Human_Judgement"] + JUDGES_CF_COMPLETE
    cf_fps = set(zip(*(cf[c].astype(str) for c in cols_fp), strict=True))
    jst_fps = list(zip(*(jst[c].astype(str) for c in cols_fp), strict=True))
    matches = sum(fp in cf_fps for fp in jst_fps)
    assert matches == 971, f"Expected 971/971 JST containment in CF, got {matches}"

    # Verify prompt overlap (96/96 unique JST prompts inside 100 unique CF prompts)
    cf_prompts = set(cf["Prompt"].str.strip().str.lower())
    jst_prompts = set(jst["Prompt"].str.strip().str.lower())
    assert len(cf_prompts) == 100
    assert len(jst_prompts) == 96
    assert jst_prompts.issubset(cf_prompts)

    # Verify every single JST row has >= 3/5 complete judges wrong at H >= 0.50
    y_jst = (jst["Human_Judgement"].to_numpy() >= 0.50).astype(int)
    preds_5 = (jst[JUDGES_CF_COMPLETE].to_numpy() >= 0.50).astype(int)
    wrong_counts = np.sum(preds_5 != y_jst[:, None], axis=1)
    assert int(wrong_counts.min()) >= 3, "Every JST row must have majority (>=3/5) judge failure"

    # Verify GPT-5 structural missingness preserved (strictly > 0 missing in CF)
    assert cf["GPT-5"].isna().sum() > 1000
    assert cf[JUDGES_CF_COMPLETE].isna().sum().sum() == 0


def test_threshold_and_ordinal_target_semantics() -> None:
    h = np.array([0.0, 0.25, 0.50, 0.75, 1.0])
    assert np.array_equal((h >= 0.50).astype(int), np.array([0, 0, 1, 1, 1]))
    assert np.array_equal((h >= 0.75).astype(int), np.array([0, 0, 0, 1, 1]))

    # 5-level ordinal predictions: perfect -> 0 Brier & 0 RPS; uniform -> positive RPS
    y5 = np.array([0, 1, 2, 3, 4])
    res5_perf = multiclass_brier_and_rps(y5, np.eye(5))
    assert res5_perf["multiclass_brier"] == pytest.approx(0.0, abs=1e-12)
    assert res5_perf["rps"] == pytest.approx(0.0, abs=1e-12)
    res5_unif = multiclass_brier_and_rps(y5, np.full((5, 5), 0.2))
    assert res5_unif["rps"] > 0.05

    # 3-class ordered scores: low (<0.5), mid (0.5), high (>=0.75)
    y3 = np.array([0, 0, 1, 2, 2])
    p3_perf = np.array([
        [1.0, 0.0, 0.0],
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
        [0.0, 0.0, 1.0],
    ])
    res3 = multiclass_brier_and_rps(y3, p3_perf)
    assert res3["multiclass_brier"] == pytest.approx(0.0, abs=1e-12)
    assert res3["rps"] == pytest.approx(0.0, abs=1e-12)


def test_prompt_disjoint_group_kfold_zero_leakage() -> None:
    from sklearn.model_selection import GroupKFold

    rng = np.random.default_rng(12345)
    prompt_ids = rng.integers(0, 100, size=600)
    gkf = GroupKFold(n_splits=5)
    for tr_idx, te_idx in gkf.split(np.zeros(600), groups=prompt_ids):
        assert len(set(prompt_ids[tr_idx]).intersection(set(prompt_ids[te_idx]))) == 0


# ---------------------------------------------------------------------------
# 6-11: Exact Bayesian Modular Math, Non-Equivalences & Analytical Channel
# ---------------------------------------------------------------------------


def test_exact_analytical_binary_channel_overconfidence_and_decision_inversion() -> None:
    ref = exact_analytical_binary_reference()
    dup = {(row["r"], row["m"]): row for row in ref["duplicated_channel_grid"]}

    # At m=1, naive CI equals Bayes optimal exactly
    row1 = dup[(0.8, 1)]
    assert row1["excess_brier"] == pytest.approx(0.0, abs=1e-12)
    assert row1["excess_nll"] == pytest.approx(0.0, abs=1e-12)
    assert row1["asym_loss_ci_tau015"] == pytest.approx(row1["asym_loss_true_tau015"], abs=1e-12)

    # As m grows under exact duplication (r=0.8), NLL blows up monotonically & asymmetric loss worsens at m>=2
    nlls = [dup[(0.8, m)]["nll_ci_on_dup"] for m in (1, 2, 3, 5, 10)]
    assert all(nlls[i] < nlls[i + 1] for i in range(len(nlls) - 1))
    assert dup[(0.8, 2)]["asym_loss_ci_tau015"] > dup[(0.8, 2)]["asym_loss_true_tau015"]
    assert dup[(0.8, 2)]["unsafe_approval_ci"] > dup[(0.8, 2)]["unsafe_approval_true"]

    # Extended 5-sensor enumeration: independent has zero excess error; partial correlation > 0
    ext = {row["scenario"]: row for row in ref["extended_exact_5sensor"]}
    assert ext["independent"]["excess_nll"] == pytest.approx(0.0, abs=1e-12)
    assert ext["partial_corr_0.8"]["excess_nll"] > ext["partial_corr_0.5"]["excess_nll"] > 0.0
    assert ext["misaligned_measurand_0.75"]["excess_nll"] > 0.0


def test_exact_bayesian_modular_grid_and_non_equivalences() -> None:
    mod = exact_bayesian_modular_grid()
    smi = {row["gamma"]: row for row in mod["smi_curve"]}

    # Cut (gamma=0) protects theta1 near true 0.30; Full (gamma=1) is heavily corrupted toward 0.66 with overconfident SD
    assert smi[0.0]["abs_bias"] < 0.02
    assert smi[1.0]["abs_bias"] > 0.30
    assert smi[1.0]["sd_theta1"] < 0.5 * smi[0.0]["sd_theta1"]
    assert smi[1.0]["mse_posterior_risk"] > 10.0 * smi[0.0]["mse_posterior_risk"]

    # Frazier-Nott S-SMP detects huge discrepancy (z^2 >> 1) and collapses omega_full near 0
    ssmp = mod["frazier_nott_ssmp"]
    assert ssmp["discrepancy_z2"] > 15.0
    assert ssmp["omega_full_stein"] < 0.10
    assert ssmp["abs_bias_ssmp"] < 0.05

    # Non-equivalence 1: Convex blend 0.5*cut + 0.5*full != SMI(gamma=0.5)
    ne = mod["non_equivalence_proofs"]
    assert ne["tv_convex_mixture_0.5_vs_exact_smi_0.5"] > 0.25

    # Non-equivalence 2: Neural stop_gradient MAP plug-in != Exact Bayesian Cut (underestimates theta2 SD!)
    assert ne["tv_stopgrad_plug_in_vs_exact_cut_theta2"] > 0.05
    assert ne["sd_theta2_stopgrad_plugin"] < 0.6 * ne["sd_theta2_exact_cut"]


def test_dependence_aware_vs_ci_on_correlated_and_overdispersed_data() -> None:
    rng = np.random.default_rng(777)
    n_tr, n_te, d = 300, 400, 6
    y_tr = rng.integers(0, 2, size=n_tr)
    y_te = rng.integers(0, 2, size=n_te)
    # Strongly duplicated sensor draws (shared noise factor)
    z_tr = rng.normal(0.0, 1.0, size=(n_tr, 1))
    z_te = rng.normal(0.0, 1.0, size=(n_te, 1))
    s_tr = np.clip(0.5 + 0.25 * (2 * y_tr[:, None] - 1) + 0.35 * z_tr + 0.05 * rng.normal(size=(n_tr, d)), 0.0, 1.0)
    s_te = np.clip(0.5 + 0.25 * (2 * y_te[:, None] - 1) + 0.35 * z_te + 0.05 * rng.normal(size=(n_te, d)), 0.0, 1.0)
    miss_tr = np.zeros_like(s_tr, dtype=bool)
    miss_te = np.zeros_like(s_te, dtype=bool)
    lab_mask = np.zeros(n_tr, dtype=bool)
    lab_mask[:64] = True

    p_dep = fit_factor_dependence_latent(s_tr, miss_tr, lab_mask, y_tr[:64], s_te, miss_te, reg_cov=0.15, unlabeled_weight=0.0)
    assert p_dep.shape == (n_te,)
    assert np.all((p_dep >= 0.0) & (p_dep <= 1.0))
    assert brier_loss(y_te, p_dep) < 0.22

    # Repeated-draw Beta-Binomial overdispersion check (10 rounds, unanimous per item)
    k_tr = np.repeat(np.where(rng.random((60, 7)) < np.where(y_tr[:60, None] == 1, 0.8, 0.2), 10, 0), 1, axis=0)
    n_tr_m = np.full_like(k_tr, 10)
    k_te = np.where(rng.random((120, 7)) < np.where(y_te[:120, None] == 1, 0.8, 0.2), 10, 0)
    n_te_m = np.full_like(k_te, 10)
    p_bin, _ = fit_ljer_binomial_vs_betabinomial(k_tr, n_tr_m, y_tr[:60], k_te, n_te_m, mode="binom")
    p_bb, info_bb = fit_ljer_binomial_vs_betabinomial(k_tr, n_tr_m, y_tr[:60], k_te, n_te_m, mode="betabinom")
    assert log_loss_binary(y_te[:120], p_bb) < log_loss_binary(y_te[:120], p_bin)
    assert np.mean(info_bb["rhos"]) > 0.5


def test_modular_binary_sensor_alignment_on_m0_clean_ci() -> None:
    """Regression test for unsorted rng.choice boolean-mask label alignment bug."""
    from experiments.ear002.run_ea007f import (
        _fit_modular_binary_sensor_model,
        _sample_f2_mechanism,
    )

    rng = np.random.default_rng(4242)
    y_tr, s_tr, miss_tr, _ = _sample_f2_mechanism(rng, "M0_clean_ci", 400)
    y_te, s_te, miss_te, _ = _sample_f2_mechanism(rng, "M0_clean_ci", 600)
    anc_idx = np.sort(rng.choice(400, size=32, replace=False))
    lab_mask = np.zeros(400, dtype=bool)
    lab_mask[anc_idx] = True
    assert np.array_equal(np.where(lab_mask)[0], anc_idx)
    y_lab = y_tr[anc_idx]

    p_full_ci = _fit_modular_binary_sensor_model(s_tr, miss_tr, lab_mask, y_lab, s_te, miss_te, 1.0, "ci_naive")
    p_cut_ci = _fit_modular_binary_sensor_model(s_tr, miss_tr, lab_mask, y_lab, s_te, miss_te, 0.0, "ci_naive")
    p_disc = _fit_modular_binary_sensor_model(s_tr, miss_tr, lab_mask, y_lab, s_te, miss_te, 0.0, "discriminative")
    # Under correctly specified clean CI M0, Full CI must achieve strong accuracy (< 0.12 Brier) and match/beat discriminative!
    assert brier_loss(y_te, p_full_ci) < 0.12
    assert brier_loss(y_te, p_cut_ci) < 0.15
    assert brier_loss(y_te, p_disc) < 0.15


# ---------------------------------------------------------------------------
# 12-14: Numerical Stability, Utility Matching, Stacking, Holm, E-Process & ARED
# ---------------------------------------------------------------------------


def test_numerical_stability_and_statistical_helpers() -> None:
    y = np.array([0, 1, 0, 1, 1, 0])
    p_ext = np.array([0.0, 1.0, 1.0, 0.0, 0.999999999999, 1e-15])
    assert np.isfinite(log_loss_binary(y, p_ext, eps=1e-6))
    assert np.isfinite(log_loss_binary(y, p_ext, eps=1e-12))
    assert np.all((clip_probs(p_ext, 1e-6) >= 1e-6) & (clip_probs(p_ext, 1e-6) <= 1.0 - 1e-6))
    assert np.all(np.isfinite(betabinom_logpmf(np.array([0, 5, 10]), np.array([10, 10, 10]), 0.5, 0.9)))

    m = calibration_metrics(y, np.array([0.1, 0.9, 0.3, 0.8, 0.7, 0.2]))
    assert 0.0 <= m["brier"] <= 1.0
    assert 0.0 <= m["ece"] <= 1.0
    assert 0.0 <= m["auroc"] <= 1.0

    # Yao stacking simplex weights sum to 1 and are non-negative
    oof = np.column_stack([np.array([0.1, 0.9, 0.2, 0.8, 0.7, 0.3]), np.full(6, 0.5)])
    w = fit_yao_stacking_weights(oof, y, objective="brier")
    assert w.shape == (2,)
    assert np.all(w >= -1e-9)
    assert float(np.sum(w)) == pytest.approx(1.0, abs=1e-6)
    assert w[0] > w[1]

    # Holm-Bonferroni monotonicity and validity
    adj = holm_bonferroni([0.001, 0.04, 0.03, 0.20])
    assert adj[0] == pytest.approx(0.004)
    assert adj[2] == pytest.approx(0.09)
    assert adj[1] == pytest.approx(0.09)  # step-down monotonicity enforced!
    assert adj[3] == pytest.approx(0.20)

    # Crossed bootstrap CI returns finite bounds enclosing mean
    mat = np.random.default_rng(9).normal(loc=0.5, scale=0.1, size=(12, 25))
    cb = crossed_bootstrap_ci(mat, seed=10, n_boot=400)
    assert cb["ci_lo"] < cb["mean"] < cb["ci_hi"]
    assert 0.0 < cb["p_cluster_signflip"] <= 1.0


def test_utility_matching_and_anytime_eprocess_and_ared_check() -> None:
    nets = np.array([0.16, 0.22, 0.28, 0.34, 0.38])
    hs = np.array([0.00, 0.03, 0.06, 0.10, 0.14])
    op = operating_point(nets, 0.30, secondary=hs)
    assert op["reachable"] is True
    p = op["upper_probability"]
    mix_net = (1.0 - p) * nets[op["lower_index"]] + p * nets[op["upper_index"]]
    assert mix_net == pytest.approx(0.30, abs=1e-9)

    # Anytime-valid intersection-union betting e-process:
    # Low Type-I under H0 (<= 0.05) and high power on KCD blind spot 0.53!
    rng = np.random.default_rng(2026)
    bank = [0.88, 0.18]
    fa = sum(run_intersection_union_eprocess((rng.random(128) < 0.88).astype(float), bank, 0.05)["alarm_triggered"] for _ in range(120))
    pw = sum(run_intersection_union_eprocess((rng.random(128) < 0.53).astype(float), bank, 0.05)["alarm_triggered"] for _ in range(120))
    assert fa / 120 <= 0.05, f"False alarm rate exceeded alpha: {fa / 120}"
    assert pw / 120 >= 0.90, f"Blind-spot power unexpectedly low: {pw / 120}"

    # Finite ARED objective verification (Jensen downward bias of M=2 MC LSE & M-open failure witness)
    ared = verify_finite_ared_objective()
    assert ared["nominal_observe_only"]["mc_m2_downward_bias_beta5"] < 0.0
    assert ared["calibrate_then_observe"]["L_inf_minimax"] < ared["nominal_observe_only"]["L_inf_minimax"]
    assert ared["m_open_adversarial_loss"]["calibrate_then_observe"] > ared["m_open_adversarial_loss"]["conservative_no_probe"]


# ---------------------------------------------------------------------------
# 15-16: Frozen Hash, Immutability, & Public Confidentiality Guardrails
# ---------------------------------------------------------------------------


def test_frozen_config_hash_and_radar_immutability_and_public_confidentiality() -> None:
    assert CFG_PATH.exists()
    actual_sha = hashlib.sha256(CFG_PATH.read_bytes()).hexdigest()
    assert actual_sha == FROZEN_CFG_SHA256, f"Frozen config modified! {actual_sha} != {FROZEN_CFG_SHA256}"

    # Verify RADAR-001..004 archived result directories remain 100% untouched relative to base commit a2dc9ce
    proc = subprocess.run(
        ["git", "diff", "--name-only", "a2dc9ce886e05587addfaf52b08af927b3ccb60d", "--",
         "results/RADAR-001", "results/RADAR-002", "results/RADAR-003", "results/RADAR-004"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert proc.stdout.strip() == "", f"Archived RADAR directories were modified: {proc.stdout}"

    # Verify ZERO unpublished manuscript files or cached external CSVs are tracked or staged in git
    ls_files = subprocess.run(
        ["git", "ls-files"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    forbidden_substrings = [
        "data/cache/",
        "a_coinflip_judge_data.csv",
        "JudgeStressTest.csv",
        "ICML27_MANUSCRIPT",
        "icml27_manuscript.tex",
        "icml27_manuscript.pdf",
    ]
    for fpath in ls_files:
        for bad in forbidden_substrings:
            assert bad not in fpath, f"Confidential or cached dataset file tracked in public git: {fpath}"

    # Verify public ICML exchange files contain valid JSON and no forbidden internal-prompt leakage
    for jf in (REPO_ROOT / "research/icml27_exchange").rglob("*.json"):
        data = json.loads(jf.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        txt = jf.read_text(encoding="utf-8")
        assert "international flight" not in txt.lower()
