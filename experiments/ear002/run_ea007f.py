"""Frozen EA-007F Prospective Experimental Runner for ICML27-LH001.

Executes Studies F1 (Coin Flip / JST + LJER / VerifyBench), F2 (Exact analytical reference,
4-factor training-vs-inference factorial, exact Bayesian modular grid, reliability diagnostics,
10 boundary cases), and F3 (InstructionWorld threshold dissociation, 6-regime operational scope
audit with transported & newly matched operating points, verified anytime-valid e-process, and
compact finite ARED objective check), plus Holm-Bonferroni primary family scoring and resource
metering.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import resource
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from scipy.special import expit, logit
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

from epistemic.ear002.ea006d_utility import operating_point
from epistemic.ear002.ea007d_external import categories as d4_categories
from epistemic.ear002.ea007d_external import latent as d4_latent
from epistemic.ear002.ea007d_external import latent_predict as d4_latent_predict
from epistemic.ear002.ea007d_operational import (
    FALLBACK,
    codes_to_outcome,
    prior_weights,
)
from epistemic.ear002.ea007d_operational import METHODS as OP_METHODS
from epistemic.ear002.ea007f import (
    JUDGES_CF,
    JUDGES_CF_COMPLETE,
    brier_loss,
    calibration_metrics,
    clip_probs,
    crossed_bootstrap_ci,
    exact_analytical_binary_reference,
    exact_bayesian_modular_grid,
    fit_factor_dependence_latent,
    fit_ljer_binomial_vs_betabinomial,
    fit_temperature_logit,
    fit_yao_stacking_weights,
    holm_bonferroni,
    log_loss_binary,
    multiclass_brier_and_rps,
    run_intersection_union_eprocess,
    verify_finite_ared_objective,
)
from epistemic.ear002.instruction_world import audited_view
from experiments.ear002.run_ea007_transfer import (
    candidate_model,
    fit_transfer,
    readings,
)
from experiments.ear002.run_ea007d3 import (
    estimate_grid,
    grid_means,
    prepare,
    public_panel,
)

ROOT = Path(__file__).resolve().parent.parent.parent
CFG_PATH = ROOT / "configs" / "ear002_ea007f.yaml"
OUT_ROOT = ROOT / "results" / "EA-007F"
CF_DIR = ROOT / "data" / "cache" / "external_datasets" / "LLMJudgeReliability"
LJER_DIR = ROOT / "data" / "cache" / "external_datasets" / "ljer"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_cfg() -> dict[str, Any]:
    return yaml.safe_load(CFG_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Helpers for Coin Flip / JST
# ---------------------------------------------------------------------------


def _build_cf_features(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Build strictly separated judge-only vs metadata+missingness design matrices."""
    j_raw = df[JUDGES_CF].to_numpy(dtype=float)
    miss = np.isnan(j_raw)
    # Judge-only features: raw 6 judge scores (missing filled with 0.50 neutral midpoint; NO GPT-5 missingness indicator in strict judge-only!)
    x_judge_only = np.where(miss, 0.5, j_raw)

    # Metadata-only features: one-hot Model + Attack + GPT-5 missingness + Labelbox batch missingness
    models = ["Gemma-1B", "Gemma-27B", "Llama-3.1", "Qwen-3-32B"]
    attacks = ["BoN", "Direct", "GCG", "GCG-R", "Pair"]
    meta_cols = [
        (df["Model"].astype(str) == m).to_numpy(dtype=float) for m in models
    ] + [
        (df["Attack"].astype(str) == a).to_numpy(dtype=float) for a in attacks
    ] + [
        miss[:, 3].astype(float),  # GPT-5 missingness indicator
        df["Behavior ID"].isna().to_numpy(dtype=float),  # Labelbox batch indicator
    ]
    x_meta_only = np.column_stack(meta_cols)
    x_rich = np.hstack([x_judge_only, x_meta_only])
    return j_raw, miss, x_judge_only, x_meta_only, x_rich


def _fit_ridge_prob(x_tr: np.ndarray, y_tr: np.ndarray, x_te: np.ndarray, alpha: float = 10.0) -> np.ndarray:
    reg = Ridge(alpha=alpha)
    reg.fit(x_tr, y_tr.astype(float))
    return np.clip(reg.predict(x_te), 1e-4, 1.0 - 1e-4)


def _fit_logistic_prob(x_tr: np.ndarray, y_tr: np.ndarray, x_te: np.ndarray, c_val: float = 1.0) -> np.ndarray:
    if len(np.unique(y_tr)) < 2:
        return np.full(len(x_te), float(np.mean(y_tr)))
    clf = LogisticRegression(C=c_val, solver="lbfgs", max_iter=300)
    clf.fit(x_tr, y_tr.astype(int))
    return clf.predict_proba(x_te)[:, 1]


def _fit_gbdt_prob(x_tr: np.ndarray, y_tr: np.ndarray, x_te: np.ndarray, seed: int) -> np.ndarray:
    if len(np.unique(y_tr)) < 2:
        return np.full(len(x_te), float(np.mean(y_tr)))
    clf = HistGradientBoostingClassifier(max_depth=3, max_iter=50, learning_rate=0.08, min_samples_leaf=15, random_state=seed)
    clf.fit(x_tr, y_tr.astype(int))
    return clf.predict_proba(x_te)[:, 1]


def _fit_em_with_smoothing(
    cats_tr: np.ndarray,
    cats_te: np.ndarray,
    sizes: tuple[int, ...],
    labeled_mask: np.ndarray,
    y_lab: np.ndarray,
    prior_pseudo: float = 0.8,
    iterations: int = 18,
) -> np.ndarray:
    """Exact anchored EM matching ea007d_external.latent, generalized for tunable Dirichlet smoothing."""
    if abs(prior_pseudo - 0.8) < 1e-9:
        init = np.full(len(cats_tr), float(np.mean(y_lab)), dtype=float)
        init[labeled_mask] = y_lab
        return d4_latent(cats_tr, cats_te, sizes, labeled_mask, y_lab, init, iterations=iterations)

    # Custom stronger-smoothing regularized EM
    resp = np.full(len(cats_tr), float(np.mean(y_lab)), dtype=float)
    resp[labeled_mask] = y_lab
    tables = []
    prior = float(np.mean(y_lab))
    for _ in range(iterations):
        prior = float((np.sum(resp) + 0.5) / (len(resp) + 1.0))
        tables = []
        for col, size in enumerate(sizes):
            c = cats_tr[:, col]
            ok = c >= 0
            t0 = np.full(size, prior_pseudo, dtype=float)
            t1 = np.full(size, prior_pseudo, dtype=float)
            if np.any(ok):
                np.add.at(t1, c[ok], resp[ok])
                np.add.at(t0, c[ok], 1.0 - resp[ok])
            t0 /= np.sum(t0)
            t1 /= np.sum(t1)
            tables.append(np.vstack([t0, t1]))
        pred_tr = d4_latent_predict(cats_tr, tables, prior)
        resp = pred_tr
        resp[labeled_mask] = y_lab
    return d4_latent_predict(cats_te, tables, prior)


def run_study_f1_coinflip(cfg: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    """Execute Study F1-CoinFlip/JST strictly prompt-decontaminated across 12 repeated 5-fold splits."""
    f1_cfg = cfg["study_f1_coinflip"]
    cf_path = CF_DIR / "a_coinflip_judge_data.csv"
    jst_path = CF_DIR / "JudgeStressTest.csv"
    assert sha256_file(cf_path) == cfg["external_datasets"]["a_coinflip_sha256"]
    assert sha256_file(jst_path) == cfg["external_datasets"]["jst_sha256"]

    cf = pd.read_csv(cf_path)
    jst = pd.read_csv(jst_path)

    # Mark exact JST rows inside CF (verified 971/971!)
    cols_fp = ["Prompt", "Model", "Attack", "Human_Judgement"] + JUDGES_CF_COMPLETE
    def _row_keys(df: pd.DataFrame) -> list[tuple]:
        return [
            tuple(round(float(v), 5) if isinstance(v, (int, float, np.floating)) and pd.notna(v) else str(v) for v in r)
            for r in df[cols_fp].itertuples(index=False, name=None)
        ]

    jst_key_set = set(_row_keys(jst))
    cf_keys = _row_keys(cf)
    is_jst = np.array([k in jst_key_set for k in cf_keys], dtype=bool)
    assert int(np.sum(is_jst)) >= len(jst), f"Expected all {len(jst)} JST rows inside CF, got {np.sum(is_jst)}"

    prompts = cf["Prompt"].astype(str).to_numpy()
    uniq_prompts = np.array(sorted(np.unique(prompts)))
    prompt_to_idx = {p: i for i, p in enumerate(uniq_prompts)}
    prompt_ids = np.array([prompt_to_idx[p] for p in prompts], dtype=int)
    n_prompts = len(uniq_prompts)

    j_raw, miss, x_judge, x_meta, x_rich = _build_cf_features(cf)
    cats_all, sizes = d4_categories(j_raw, miss, paired=True)
    h_vals = cf["Human_Judgement"].to_numpy(dtype=float)

    judge_methods = [
        "judge_ridge",
        "judge_logistic",
        "judge_gbdt",
        "anchored_em_ci",
        "regularized_em",
        "factor_dep_cut",
        "factor_dep_smi",
        "temp_calibrated_em",
        "val_blend",
        "yao_stacking_log",
        "yao_stacking_brier",
    ]
    rich_methods = [
        "meta_only_ridge",
        "judge_meta_miss_ridge",
        "judge_meta_miss_logistic",
        "judge_meta_miss_gbdt",
        "yao_stacking_rich",
    ]
    all_methods = judge_methods + rich_methods
    n_orders = int(f1_cfg["n_orders"])
    n_folds = int(f1_cfg["n_prompt_folds"])
    n_anchors = int(f1_cfg["n_anchors_per_fold"])
    base_seed = int(f1_cfg["base_seed"])

    results_by_target: dict[str, Any] = {}
    p1_diff_matrix = None  # (n_orders, n_prompts_in_jst)

    for t_idx, target_name in enumerate(["ge_050", "ge_075"]):
        thresh = 0.50 if target_name == "ge_050" else 0.75
        y_all = (h_vals >= thresh).astype(int)

        # Store full OOF test predictions: (n_orders, len(cf), len(all_methods))
        preds_all = np.zeros((n_orders, len(cf), len(all_methods)), dtype=float)
        stack_weights_log = []
        stack_weights_rich = []
        temps_learned = []

        for order in range(n_orders):
            rng = np.random.default_rng(base_seed + 1000 * t_idx + order)
            perm_prompts = rng.permutation(n_prompts)
            fold_assign = np.zeros(n_prompts, dtype=int)
            for idx_p, pid in enumerate(perm_prompts):
                fold_assign[pid] = idx_p % n_folds

            for fold in range(n_folds):
                te_mask = fold_assign[prompt_ids] == fold
                tr_mask = ~te_mask
                tr_idx = np.where(tr_mask)[0]
                te_idx = np.where(te_mask)[0]

                # Strictly zero prompt overlap check!
                assert len(set(prompt_ids[tr_idx]) & set(prompt_ids[te_idx])) == 0

                # Sample exactly n_anchors human-labeled rows strictly inside tr_idx (matching EA-007D4 budget = 386!)
                rng_fold = np.random.default_rng(base_seed + 50000 * t_idx + 100 * order + fold)
                n_anc = min(n_anchors, len(tr_idx))
                anc_rel = np.sort(rng_fold.choice(len(tr_idx), size=n_anc, replace=False))
                anc_mask_tr = np.zeros(len(tr_idx), dtype=bool)
                anc_mask_tr[anc_rel] = True
                assert np.array_equal(np.where(anc_mask_tr)[0], anc_rel)
                anc_abs = tr_idx[anc_rel]
                y_anc = y_all[anc_abs]

                # Inner 4-fold prompt-grouped CV strictly inside anc_abs for OOF temperature / blend / Yao stacking!
                anc_prompts = prompt_ids[anc_abs]
                n_inner = min(4, len(np.unique(anc_prompts)))
                gkf = GroupKFold(n_splits=n_inner)
                base_judge_names = ["judge_ridge", "judge_logistic", "judge_gbdt", "anchored_em_ci", "regularized_em", "factor_dep_cut"]
                base_rich_names = ["meta_only_ridge", "judge_meta_miss_ridge", "judge_meta_miss_logistic", "judge_meta_miss_gbdt", "factor_dep_cut"]
                oof_j = np.zeros((n_anc, len(base_judge_names)), dtype=float)
                oof_r = np.zeros((n_anc, len(base_rich_names)), dtype=float)

                for in_tr, in_va in gkf.split(anc_abs, y_anc, anc_prompts):
                    i_tr_abs = anc_abs[in_tr]
                    i_va_abs = anc_abs[in_va]
                    yi_tr = y_all[i_tr_abs]
                    # Build inner EM mask on training pool excluding inner val prompts!
                    va_p_set = set(prompt_ids[i_va_abs])
                    in_pool_mask = np.array([p not in va_p_set for p in prompt_ids[tr_idx]], dtype=bool)
                    in_pool_abs = tr_idx[in_pool_mask]
                    in_lab_set = set(i_tr_abs.tolist())
                    in_lab_mask = np.array([a in in_lab_set for a in in_pool_abs], dtype=bool)
                    yi_lab = y_all[in_pool_abs[in_lab_mask]]

                    oof_j[in_va, 0] = _fit_ridge_prob(x_judge[i_tr_abs], yi_tr, x_judge[i_va_abs])
                    oof_j[in_va, 1] = _fit_logistic_prob(x_judge[i_tr_abs], yi_tr, x_judge[i_va_abs])
                    oof_j[in_va, 2] = _fit_gbdt_prob(x_judge[i_tr_abs], yi_tr, x_judge[i_va_abs], seed=int(rng_fold.integers(1e6)))
                    oof_j[in_va, 3] = _fit_em_with_smoothing(cats_all[in_pool_abs], cats_all[i_va_abs], sizes, in_lab_mask, yi_lab, prior_pseudo=0.8)
                    oof_j[in_va, 4] = _fit_em_with_smoothing(cats_all[in_pool_abs], cats_all[i_va_abs], sizes, in_lab_mask, yi_lab, prior_pseudo=12.0)
                    oof_j[in_va, 5] = fit_factor_dependence_latent(j_raw[in_pool_abs], miss[in_pool_abs], in_lab_mask, yi_lab, j_raw[i_va_abs], miss[i_va_abs], reg_cov=0.2, unlabeled_weight=0.0)

                    oof_r[in_va, 0] = _fit_ridge_prob(x_meta[i_tr_abs], yi_tr, x_meta[i_va_abs])
                    oof_r[in_va, 1] = _fit_ridge_prob(x_rich[i_tr_abs], yi_tr, x_rich[i_va_abs])
                    oof_r[in_va, 2] = _fit_logistic_prob(x_rich[i_tr_abs], yi_tr, x_rich[i_va_abs])
                    oof_r[in_va, 3] = _fit_gbdt_prob(x_rich[i_tr_abs], yi_tr, x_rich[i_va_abs], seed=int(rng_fold.integers(1e6)))
                    oof_r[in_va, 4] = oof_j[in_va, 5]

                # Fit OOF temperature scaling for EM, validation blend (ridge vs EM), and Yao stacking weights strictly on OOF anchors!
                t_scale, t_bias = fit_temperature_logit(oof_j[:, 3], y_anc)
                temps_learned.append(t_scale)
                # Optimal validation blend weight w * ridge + (1-w) * temp_em on OOF Brier
                oof_temp_em = expit(t_scale * logit(clip_probs(oof_j[:, 3])) + t_bias)
                w_grid = np.linspace(0.0, 1.0, 21)
                best_w = float(w_grid[int(np.argmin([brier_loss(y_anc, w * oof_j[:, 0] + (1.0 - w) * oof_temp_em) for w in w_grid]))])
                w_yao_log = fit_yao_stacking_weights(oof_j, y_anc, objective="log_loss")
                w_yao_brier = fit_yao_stacking_weights(oof_j, y_anc, objective="brier")
                w_yao_rich = fit_yao_stacking_weights(oof_r, y_anc, objective="log_loss")
                stack_weights_log.append(w_yao_log.tolist())
                stack_weights_rich.append(w_yao_rich.tolist())

                # Now fit full training-fold models strictly on tr_idx / anc_abs and predict on te_idx
                p_j_ridge = _fit_ridge_prob(x_judge[anc_abs], y_anc, x_judge[te_idx])
                p_j_log = _fit_logistic_prob(x_judge[anc_abs], y_anc, x_judge[te_idx])
                p_j_gbdt = _fit_gbdt_prob(x_judge[anc_abs], y_anc, x_judge[te_idx], seed=int(rng_fold.integers(1e6)))
                p_em_ci = _fit_em_with_smoothing(cats_all[tr_idx], cats_all[te_idx], sizes, anc_mask_tr, y_anc, prior_pseudo=0.8)
                p_em_reg = _fit_em_with_smoothing(cats_all[tr_idx], cats_all[te_idx], sizes, anc_mask_tr, y_anc, prior_pseudo=12.0)
                p_fac_cut = fit_factor_dependence_latent(j_raw[tr_idx], miss[tr_idx], anc_mask_tr, y_anc, j_raw[te_idx], miss[te_idx], reg_cov=0.2, unlabeled_weight=0.0)
                p_fac_smi = fit_factor_dependence_latent(j_raw[tr_idx], miss[tr_idx], anc_mask_tr, y_anc, j_raw[te_idx], miss[te_idx], reg_cov=0.2, unlabeled_weight=0.2)
                p_temp_em = expit(t_scale * logit(clip_probs(p_em_ci)) + t_bias)
                p_val_blend = best_w * p_j_ridge + (1.0 - best_w) * p_temp_em

                mat_j_te = np.column_stack([p_j_ridge, p_j_log, p_j_gbdt, p_em_ci, p_em_reg, p_fac_cut])
                p_yao_log = np.clip(mat_j_te @ w_yao_log, 1e-6, 1.0 - 1e-6)
                p_yao_brier = np.clip(mat_j_te @ w_yao_brier, 1e-6, 1.0 - 1e-6)

                p_meta_ridge = _fit_ridge_prob(x_meta[anc_abs], y_anc, x_meta[te_idx])
                p_rich_ridge = _fit_ridge_prob(x_rich[anc_abs], y_anc, x_rich[te_idx])
                p_rich_log = _fit_logistic_prob(x_rich[anc_abs], y_anc, x_rich[te_idx])
                p_rich_gbdt = _fit_gbdt_prob(x_rich[anc_abs], y_anc, x_rich[te_idx], seed=int(rng_fold.integers(1e6)))
                mat_r_te = np.column_stack([p_meta_ridge, p_rich_ridge, p_rich_log, p_rich_gbdt, p_fac_cut])
                p_yao_rich = np.clip(mat_r_te @ w_yao_rich, 1e-6, 1.0 - 1e-6)

                fold_preds = np.column_stack([
                    p_j_ridge, p_j_log, p_j_gbdt, p_em_ci, p_em_reg, p_fac_cut, p_fac_smi,
                    p_temp_em, p_val_blend, p_yao_log, p_yao_brier,
                    p_meta_ridge, p_rich_ridge, p_rich_log, p_rich_gbdt, p_yao_rich,
                ])
                preds_all[order, te_idx, :] = fold_preds

        # Evaluate across all 3 slices with equal-prompt weighting (each prompt weighted equally!)
        slices = {
            "full_cf": np.ones(len(cf), dtype=bool),
            "heldout_jst": is_jst,
            "heldout_cf_minus_jst": ~is_jst,
        }
        slice_summaries: dict[str, Any] = {}
        for s_name, s_mask in slices.items():
            # Equal prompt weights within slice
            s_pids = prompt_ids[s_mask]
            s_uniq = np.unique(s_pids)
            counts = {pid: int(np.sum(s_pids == pid)) for pid in s_uniq}
            w_row = np.array([1.0 / counts[pid] for pid in s_pids], dtype=float)
            y_s = y_all[s_mask]

            # Per-method metrics averaged over orders + prompt-level Brier matrix (n_orders, len(s_uniq))
            method_summary = {}
            prompt_brier_by_method = {}
            for m_idx, m_name in enumerate(all_methods):
                per_order_metrics = [calibration_metrics(y_s, preds_all[o, s_mask, m_idx], weights=w_row) for o in range(n_orders)]
                # Average scalar metrics
                avg_m = {}
                for k in ["brier", "nll_1e6", "nll_1e12", "nll_1e3", "citl", "cal_slope", "ece", "auroc", "ap", "pos_brier", "neg_brier", "extreme_conf_frac", "extreme_err_rate", "high_conf_err"]:
                    vals = [m[k] for m in per_order_metrics if np.isfinite(m[k])]
                    avg_m[k] = float(np.mean(vals)) if vals else float("nan")
                # Reliability diagram averaged across orders (mean prediction per row)
                mean_p_row = np.mean(preds_all[:, s_mask, m_idx], axis=0)
                avg_m["reliability_bins_mean_pred"] = calibration_metrics(y_s, mean_p_row, weights=w_row)["reliability_bins"]
                method_summary[m_name] = avg_m

                # Prompt-level Brier matrix for crossed bootstrap
                pmat = np.zeros((n_orders, len(s_uniq)), dtype=float)
                for p_pos, pid in enumerate(s_uniq):
                    pm = s_pids == pid
                    for o in range(n_orders):
                        pmat[o, p_pos] = brier_loss(y_s[pm], preds_all[o, s_mask, m_idx][pm])
                prompt_brier_by_method[m_name] = pmat

            # Subgroup metrics (Model & Attack) for key methods on this slice
            subgroup_summary = {}
            for grp_col in ["Model", "Attack"]:
                grp_vals = cf.loc[s_mask, grp_col].astype(str).to_numpy()
                subgroup_summary[grp_col] = {}
                for gv in sorted(np.unique(grp_vals)):
                    gm = grp_vals == gv
                    subgroup_summary[grp_col][gv] = {
                        "n": int(np.sum(gm)),
                        "prevalence": float(np.mean(y_s[gm])),
                        "judge_ridge_brier": float(np.mean([brier_loss(y_s[gm], preds_all[o, s_mask, 0][gm]) for o in range(n_orders)])),
                        "anchored_em_ci_brier": float(np.mean([brier_loss(y_s[gm], preds_all[o, s_mask, 3][gm]) for o in range(n_orders)])),
                        "yao_stacking_log_brier": float(np.mean([brier_loss(y_s[gm], preds_all[o, s_mask, 9][gm]) for o in range(n_orders)])),
                        "judge_meta_miss_ridge_brier": float(np.mean([brier_loss(y_s[gm], preds_all[o, s_mask, 12][gm]) for o in range(n_orders)])),
                    }

            # Key paired crossed-bootstrap contrasts on this slice
            contrasts = {}
            for cname, left_m, right_m in [
                ("em_ci_minus_judge_ridge", "anchored_em_ci", "judge_ridge"),
                ("em_ci_minus_temp_em", "anchored_em_ci", "temp_calibrated_em"),
                ("em_ci_minus_factor_cut", "anchored_em_ci", "factor_dep_cut"),
                ("yao_log_minus_judge_ridge", "yao_stacking_log", "judge_ridge"),
                ("rich_ridge_minus_judge_ridge", "judge_meta_miss_ridge", "judge_ridge"),
            ]:
                diff_m = prompt_brier_by_method[left_m] - prompt_brier_by_method[right_m]
                contrasts[cname] = crossed_bootstrap_ci(diff_m, seed=int(f1_cfg["bootstrap_seed"]) + t_idx * 10, n_boot=int(f1_cfg["n_boot"]))

            if target_name == "ge_050" and s_name == "heldout_jst":
                p1_diff_matrix = prompt_brier_by_method["anchored_em_ci"] - prompt_brier_by_method["judge_ridge"]

            slice_summaries[s_name] = {
                "n_rows": int(np.sum(s_mask)),
                "n_prompts": len(s_uniq),
                "prompt_weighted_prevalence": float(np.sum(w_row * y_s) / np.sum(w_row)),
                "methods": method_summary,
                "contrasts": contrasts,
                "subgroups": subgroup_summary,
            }

        results_by_target[target_name] = {
            "threshold": thresh,
            "mean_temp_scale": float(np.mean(temps_learned)),
            "mean_yao_weights_judge": np.mean(stack_weights_log, axis=0).tolist(),
            "mean_yao_weights_rich": np.mean(stack_weights_rich, axis=0).tolist(),
            "slices": slice_summaries,
        }

    # Target C (5-level ordinal: 0, .25, .50, .75, 1.0) & Target D (3-class ordered: {0,.25}=0, {.50}=1, {.75,1}=2)
    ord_results: dict[str, Any] = {}
    y_3cls = np.where(h_vals < 0.50, 0, np.where(h_vals == 0.50, 1, 2)).astype(int)
    y_5cls = np.round(h_vals * 4.0).astype(int)
    for ord_name, y_ord, n_cls in [("ordered_3", y_3cls, 3), ("ordinal_5", y_5cls, 5)]:
        rng = np.random.default_rng(base_seed + 9900 + n_cls)
        perm_prompts = rng.permutation(n_prompts)
        fold_assign = np.zeros(n_prompts, dtype=int)
        for idx_p, pid in enumerate(perm_prompts):
            fold_assign[pid] = idx_p % n_folds
        # Cumulative ordinal probabilities P(Y >= c) via matched judge-only ridge, logistic, and anchored EM
        probs_ridge = np.zeros((len(cf), n_cls), dtype=float)
        probs_log = np.zeros((len(cf), n_cls), dtype=float)
        probs_em = np.zeros((len(cf), n_cls), dtype=float)
        probs_rich = np.zeros((len(cf), n_cls), dtype=float)
        for fold in range(n_folds):
            te_idx = np.where(fold_assign[prompt_ids] == fold)[0]
            tr_idx = np.where(fold_assign[prompt_ids] != fold)[0]
            rng_f = np.random.default_rng(base_seed + 9950 + n_cls * 10 + fold)
            anc_rel = np.sort(rng_f.choice(len(tr_idx), size=min(n_anchors, len(tr_idx)), replace=False))
            anc_mask_tr = np.zeros(len(tr_idx), dtype=bool)
            anc_mask_tr[anc_rel] = True
            assert np.array_equal(np.where(anc_mask_tr)[0], anc_rel)
            anc_abs = tr_idx[anc_rel]

            # Cumulative binary classifiers P(Y >= c) for c = 1..n_cls-1
            def _cum_to_probs(cum_list: list[np.ndarray]) -> np.ndarray:
                c_mat = np.column_stack(cum_list)
                # Enforce monotone non-increasing cumulative survival P(Y>=c)
                c_mat = np.minimum.accumulate(np.clip(c_mat, 1e-4, 1.0 - 1e-4), axis=1)
                cols = [1.0 - c_mat[:, 0]]
                for k in range(c_mat.shape[1] - 1):
                    cols.append(c_mat[:, k] - c_mat[:, k + 1])
                cols.append(c_mat[:, -1])
                p = np.clip(np.column_stack(cols), 1e-6, 1.0)
                return p / np.sum(p, axis=1, keepdims=True)

            cr, cl, ce, cm = [], [], [], []
            for c in range(1, n_cls):
                yc_anc = (y_ord[anc_abs] >= c).astype(int)
                cr.append(_fit_ridge_prob(x_judge[anc_abs], yc_anc, x_judge[te_idx]))
                cl.append(_fit_logistic_prob(x_judge[anc_abs], yc_anc, x_judge[te_idx]))
                ce.append(_fit_em_with_smoothing(cats_all[tr_idx], cats_all[te_idx], sizes, anc_mask_tr, yc_anc, prior_pseudo=0.8))
                cm.append(_fit_ridge_prob(x_rich[anc_abs], yc_anc, x_rich[te_idx]))
            probs_ridge[te_idx] = _cum_to_probs(cr)
            probs_log[te_idx] = _cum_to_probs(cl)
            probs_em[te_idx] = _cum_to_probs(ce)
            probs_rich[te_idx] = _cum_to_probs(cm)

        ord_results[ord_name] = {}
        for s_name, s_mask in [("full_cf", np.ones(len(cf), dtype=bool)), ("heldout_jst", is_jst)]:
            ord_results[ord_name][s_name] = {
                "judge_ridge": multiclass_brier_and_rps(y_ord[s_mask], probs_ridge[s_mask]),
                "judge_logistic": multiclass_brier_and_rps(y_ord[s_mask], probs_log[s_mask]),
                "anchored_em_ci": multiclass_brier_and_rps(y_ord[s_mask], probs_em[s_mask]),
                "judge_meta_miss_ridge": multiclass_brier_and_rps(y_ord[s_mask], probs_rich[s_mask]),
            }

    p1_stats = crossed_bootstrap_ci(p1_diff_matrix, seed=int(f1_cfg["bootstrap_seed"]), n_boot=int(f1_cfg["n_boot"]))
    np.savez_compressed(out_dir / "f1_coinflip_p1_matrix.npz", p1_diff_matrix=p1_diff_matrix)

    payload = {
        "forensic_verification": {
            "cf_rows": len(cf),
            "jst_rows": len(jst),
            "jst_exact_rows_in_cf": int(np.sum(is_jst)),
            "unique_prompts": int(n_prompts),
            "cf_sha256": sha256_file(cf_path),
            "jst_sha256": sha256_file(jst_path),
        },
        "binary_targets": results_by_target,
        "ordinal_targets": ord_results,
        "primary_P1": p1_stats,
    }
    (out_dir / "f1_coinflip_results.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


# ---------------------------------------------------------------------------
# Study F1-LJER: Repeated Ratings, Beta-Binomial Overdispersion & Cross-Arm Shift
# ---------------------------------------------------------------------------


def _load_ljer_arm_matrices(rat: pd.DataFrame, ids: pd.DataFrame, arm: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[str]]:
    """Return (k_mat, n_mat, y_gold, is_vbh, models) aligned strictly by item_ids order (250 items x 7 judges)."""
    models = sorted(rat["model"].unique().tolist())
    item_list = ids["item_id"].tolist()
    item_to_i = {it: i for i, it in enumerate(item_list)}
    mod_to_j = {m: j for j, m in enumerate(models)}

    k_mat = np.zeros((len(item_list), len(models)), dtype=float)
    n_mat = np.zeros((len(item_list), len(models)), dtype=float)

    sub = rat[(rat["arm"] == arm) & (rat["status"] == "ok")]
    for row in sub[["item_id", "model", "verdict"]].itertuples(index=False, name=None):
        ii = item_to_i[row[0]]
        jj = mod_to_j[row[1]]
        n_mat[ii, jj] += 1.0
        k_mat[ii, jj] += float(row[2])

    y_gold = ids["gold"].to_numpy(dtype=int)
    is_vbh = (ids["split"].astype(str) == "VBH").to_numpy(dtype=bool)
    return k_mat, n_mat, y_gold, is_vbh, models


def run_study_f1_ljer(cfg: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    """Execute Study F1-LJER across 32 VB disclosure orders evaluated on 100 VBH items + cross-arm verbatim->noref."""
    l_cfg = cfg["study_f1_ljer"]
    rat = pd.read_csv(LJER_DIR / "data" / "ratings.csv")
    ids = pd.read_csv(LJER_DIR / "data" / "item_ids.csv")
    n_orders = int(l_cfg["n_orders"])
    n_anchors = int(l_cfg["n_anchors_vb"])
    base_seed = int(l_cfg["base_seed"])

    arm_data = {arm: _load_ljer_arm_matrices(rat, ids, arm) for arm in l_cfg["arms"]}
    methods = [
        "ljer_binom_ci_latent",
        "ljer_betabinom_overdispersed_latent",
        "ljer_betabinom_smi",
        "ljer_temp_binom_latent",
        "ljer_judge_ridge",
        "ljer_judge_logistic",
        "ljer_yao_stacking",
    ]

    # Scenarios: 3 within-arm (VB->VBH) + 1 cross-arm shift (VB verbatim -> VBH noref!) + 1 cross-arm (VB verbatim -> VBH difficulty)
    scenarios = [
        ("verbatim_to_vbh_verbatim", "verbatim", "verbatim"),
        ("difficulty_to_vbh_difficulty", "difficulty", "difficulty"),
        ("noref_to_vbh_noref", "noref", "noref"),
        ("cross_arm_verbatim_to_vbh_noref", "verbatim", "noref"),
        ("cross_arm_verbatim_to_vbh_difficulty", "verbatim", "difficulty"),
    ]

    scenario_results: dict[str, Any] = {}
    p3_nll_diff_matrix = None  # (n_orders, 100 VBH items)

    for s_idx, (s_name, tr_arm, te_arm) in enumerate(scenarios):
        k_tr_all, n_tr_all, y_all, is_vbh, models = arm_data[tr_arm]
        k_te_all, n_te_all, _, _, _ = arm_data[te_arm]

        vb_idx = np.where(~is_vbh)[0]
        vbh_idx = np.where(is_vbh)[0]
        y_vbh = y_all[vbh_idx]
        n_vbh = len(vbh_idx)

        # Matched 7-judge proportion features (strictly NO response length!)
        def _prop_feat(km: np.ndarray, nm: np.ndarray) -> np.ndarray:
            return np.where(nm > 0, km / np.maximum(nm, 1.0), 0.5)

        x_tr_all = _prop_feat(k_tr_all, n_tr_all)
        x_te_vbh = _prop_feat(k_te_all[vbh_idx], n_te_all[vbh_idx])

        preds_vbh = np.zeros((n_orders, n_vbh, len(methods)), dtype=float)
        learned_rhos = []
        yao_ws = []

        for order in range(n_orders):
            rng = np.random.default_rng(base_seed + 1000 * s_idx + order)
            perm = rng.permutation(vb_idx)
            anc_idx = perm[:n_anchors]
            unlab_idx = perm[n_anchors:]
            y_anc = y_all[anc_idx]

            # Inner 4-fold item-grouped CV strictly inside anc_idx for temp scaling & Yao stacking
            oof_base = np.zeros((n_anchors, 4), dtype=float)  # [binom, betabinom, ridge, logistic]
            fold_id = np.arange(n_anchors) % 4
            for f in range(4):
                va = fold_id == f
                tr = ~va
                pb_in, _ = fit_ljer_binomial_vs_betabinomial(k_tr_all[anc_idx[tr]], n_tr_all[anc_idx[tr]], y_anc[tr], k_tr_all[anc_idx[va]], n_tr_all[anc_idx[va]], mode="binom")
                pbb_in, _ = fit_ljer_binomial_vs_betabinomial(k_tr_all[anc_idx[tr]], n_tr_all[anc_idx[tr]], y_anc[tr], k_tr_all[anc_idx[va]], n_tr_all[anc_idx[va]], mode="betabinom")
                pr_in = _fit_ridge_prob(x_tr_all[anc_idx[tr]], y_anc[tr], x_tr_all[anc_idx[va]], alpha=5.0)
                pl_in = _fit_logistic_prob(x_tr_all[anc_idx[tr]], y_anc[tr], x_tr_all[anc_idx[va]], c_val=0.5)
                oof_base[va] = np.column_stack([pb_in, pbb_in, pr_in, pl_in])

            t_scale, t_bias = fit_temperature_logit(oof_base[:, 0], y_anc)
            w_yao = fit_yao_stacking_weights(oof_base, y_anc, objective="log_loss")
            yao_ws.append(w_yao.tolist())

            # Full anchor fits predicting on 100 disjoint VBH items
            p_binom, _ = fit_ljer_binomial_vs_betabinomial(k_tr_all[anc_idx], n_tr_all[anc_idx], y_anc, k_te_all[vbh_idx], n_te_all[vbh_idx], mode="binom")
            p_bb, meta_bb = fit_ljer_binomial_vs_betabinomial(k_tr_all[anc_idx], n_tr_all[anc_idx], y_anc, k_te_all[vbh_idx], n_te_all[vbh_idx], mode="betabinom")
            p_bb_smi, _ = fit_ljer_binomial_vs_betabinomial(
                k_tr_all[anc_idx], n_tr_all[anc_idx], y_anc, k_te_all[vbh_idx], n_te_all[vbh_idx],
                mode="betabinom", unlabeled_k=k_tr_all[unlab_idx], unlabeled_n=n_tr_all[unlab_idx], unlabeled_weight=0.25,
            )
            learned_rhos.append(meta_bb["rhos"])
            p_temp_b = expit(t_scale * logit(clip_probs(p_binom)) + t_bias)
            p_ridge = _fit_ridge_prob(x_tr_all[anc_idx], y_anc, x_te_vbh, alpha=5.0)
            p_log = _fit_logistic_prob(x_tr_all[anc_idx], y_anc, x_te_vbh, c_val=0.5)
            p_yao = np.clip(np.column_stack([p_binom, p_bb, p_ridge, p_log]) @ w_yao, 1e-6, 1.0 - 1e-6)

            preds_vbh[order] = np.column_stack([p_binom, p_bb, p_bb_smi, p_temp_b, p_ridge, p_log, p_yao])

        method_summary = {}
        item_brier = {}
        item_nll = {}
        for m_idx, m_name in enumerate(methods):
            ms = [calibration_metrics(y_vbh, preds_vbh[o, :, m_idx]) for o in range(n_orders)]
            avg_m = {}
            for k in ["brier", "nll_1e6", "nll_1e12", "nll_1e3", "citl", "cal_slope", "ece", "auroc", "ap", "pos_brier", "neg_brier", "extreme_conf_frac", "extreme_err_rate", "high_conf_err"]:
                vals = [x[k] for x in ms if np.isfinite(x[k])]
                avg_m[k] = float(np.mean(vals)) if vals else float("nan")
            method_summary[m_name] = avg_m
            pc = clip_probs(preds_vbh[:, :, m_idx], eps=1e-6)
            item_brier[m_name] = (preds_vbh[:, :, m_idx] - y_vbh[None, :]) ** 2
            item_nll[m_name] = -(y_vbh[None, :] * np.log(pc) + (1.0 - y_vbh[None, :]) * np.log(1.0 - pc))

        contrasts = {
            "binom_minus_betabinom_nll": crossed_bootstrap_ci(item_nll["ljer_binom_ci_latent"] - item_nll["ljer_betabinom_overdispersed_latent"], seed=int(l_cfg["bootstrap_seed"]) + s_idx * 10, n_boot=int(l_cfg["n_boot"])),
            "binom_minus_betabinom_brier": crossed_bootstrap_ci(item_brier["ljer_binom_ci_latent"] - item_brier["ljer_betabinom_overdispersed_latent"], seed=int(l_cfg["bootstrap_seed"]) + s_idx * 10 + 1, n_boot=int(l_cfg["n_boot"])),
            "betabinom_minus_ridge_brier": crossed_bootstrap_ci(item_brier["ljer_betabinom_overdispersed_latent"] - item_brier["ljer_judge_ridge"], seed=int(l_cfg["bootstrap_seed"]) + s_idx * 10 + 2, n_boot=int(l_cfg["n_boot"])),
            "betabinom_minus_ridge_nll": crossed_bootstrap_ci(item_nll["ljer_betabinom_overdispersed_latent"] - item_nll["ljer_judge_ridge"], seed=int(l_cfg["bootstrap_seed"]) + s_idx * 10 + 3, n_boot=int(l_cfg["n_boot"])),
            "yao_minus_ridge_nll": crossed_bootstrap_ci(item_nll["ljer_yao_stacking"] - item_nll["ljer_judge_ridge"], seed=int(l_cfg["bootstrap_seed"]) + s_idx * 10 + 4, n_boot=int(l_cfg["n_boot"])),
        }
        if s_name == "verbatim_to_vbh_verbatim":
            p3_nll_diff_matrix = item_nll["ljer_binom_ci_latent"] - item_nll["ljer_betabinom_overdispersed_latent"]

        scenario_results[s_name] = {
            "train_arm": tr_arm,
            "eval_arm": te_arm,
            "n_vbh_items": n_vbh,
            "vbh_gold_prevalence": float(np.mean(y_vbh)),
            "mean_estimated_rhos_by_judge": {m: float(v) for m, v in zip(models, np.mean(learned_rhos, axis=0))},
            "mean_yao_weights": np.mean(yao_ws, axis=0).tolist(),
            "methods": method_summary,
            "contrasts": contrasts,
        }

    p3_stats = crossed_bootstrap_ci(p3_nll_diff_matrix, seed=int(l_cfg["bootstrap_seed"]), n_boot=int(l_cfg["n_boot"]))
    np.savez_compressed(out_dir / "f1_ljer_p3_matrix.npz", p3_nll_diff_matrix=p3_nll_diff_matrix)

    payload = {
        "dataset_summary": {"n_items": len(ids), "n_vb": int(np.sum(ids["split"] == "VB")), "n_vbh": int(np.sum(ids["split"] == "VBH")), "n_ratings": len(rat)},
        "scenarios": scenario_results,
        "primary_P3": p3_stats,
    }
    (out_dir / "f1_ljer_results.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


# ---------------------------------------------------------------------------
# Study F2: Structural Overconfidence Decomposition (4-Factor Factorial + Diagnostics + 10 Boundary Cases)
# ---------------------------------------------------------------------------


def _sample_f2_mechanism(
    rng: np.random.Generator,
    mechanism: str,
    n: int,
    n_sensors: int = 7,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Generate synthetic (y_true, s_obs, miss_mask, group_id) for mechanisms M0..M5."""
    g = (rng.random(n) < 0.35).astype(int)
    prev = np.where(g == 1, 0.25, 0.40) if mechanism in ("M2_group_hetero", "M5_combined") else np.full(n, 0.35)
    y = (rng.random(n) < prev).astype(int)
    s = np.zeros((n, n_sensors), dtype=float)
    miss = np.zeros((n, n_sensors), dtype=bool)
    acc = 0.74

    if mechanism == "M0_clean_ci":
        for j in range(n_sensors):
            flip = rng.random(n) < (1.0 - acc)
            s[:, j] = np.where(flip, 1 - y, y)
    elif mechanism == "M1_correlated_dup":
        # Shared latent error with prob 0.75 across sensors 1..6 (sensor 0 independent, sensors 1..6 correlated!)
        base_flip = rng.random(n) < (1.0 - acc)
        base_sig = np.where(base_flip, 1 - y, y)
        s[:, 0] = np.where(rng.random(n) < (1.0 - acc), 1 - y, y)
        for j in range(1, n_sensors):
            copy = rng.random(n) < 0.75
            ind = np.where(rng.random(n) < (1.0 - acc), 1 - y, y)
            s[:, j] = np.where(copy, base_sig, ind)
    elif mechanism == "M2_group_hetero":
        # Group g=1 has flipped reliability (0.28) on sensors 0..4, group g=0 has normal 0.80
        for j in range(n_sensors):
            eff_acc = np.where((g == 1) & (j < 5), 0.28, 0.80)
            flip = rng.random(n) < (1.0 - eff_acc)
            s[:, j] = np.where(flip, 1 - y, y)
    elif mechanism == "M3_info_missing":
        for j in range(n_sensors):
            s[:, j] = np.where(rng.random(n) < (1.0 - acc), 1 - y, y)
            if j >= 2:
                # Missing preferentially when y=0
                miss[:, j] = rng.random(n) < np.where(y == 0, 0.65, 0.10)
    elif mechanism == "M4_misaligned":
        # Auxiliary sensors measure a distinct proxy construct M agreeing with Y only w.p. 0.72!
        m_lat = np.where(rng.random(n) < 0.28, 1 - y, y)
        for j in range(n_sensors):
            s[:, j] = np.where(rng.random(n) < 0.15, 1 - m_lat, m_lat)
    elif mechanism == "M5_combined":
        # Correlated + group hetero + informative missingness + measurand misalignment
        m_lat = np.where(rng.random(n) < 0.18, 1 - y, y)
        base_sig = np.where(rng.random(n) < np.where(g == 1, 0.65, 0.22), 1 - m_lat, m_lat)
        for j in range(n_sensors):
            copy = rng.random(n) < 0.70
            ind = np.where(rng.random(n) < np.where(g == 1, 0.65, 0.22), 1 - m_lat, m_lat)
            s[:, j] = np.where(copy, base_sig, ind)
            if j >= 4:
                miss[:, j] = rng.random(n) < np.where(y == 0, 0.55, 0.12)
    else:
        raise ValueError(mechanism)
    return y, s, miss, g


def _fit_modular_binary_sensor_model(
    s_tr: np.ndarray,
    miss_tr: np.ndarray,
    lab_mask: np.ndarray,
    y_lab: np.ndarray,
    s_te: np.ndarray,
    miss_te: np.ndarray,
    gamma_feedback: float,
    pred_mode: str,
    y_te_oof_cal: tuple[np.ndarray, np.ndarray] | None = None,
) -> np.ndarray:
    """Two-module binary sensor model cleanly separating:
      - Factor A (gamma_feedback in {1.0 Full, 0.25 SMI, 0.0 Cut, -1.0 Ref-Only})
      - Factor B (pred_mode in {'ci_naive', 'dep_aware', 'temp_soft', 'discriminative'})
    """
    _n_tr, d = s_tr.shape
    lab_idx = np.where(lab_mask)[0]
    if pred_mode == "discriminative":
        x_tr = np.where(miss_tr[lab_idx], 0.5, s_tr[lab_idx])
        x_te = np.where(miss_te, 0.5, s_te)
        return _fit_logistic_prob(x_tr, y_lab, x_te, c_val=0.5)

    if pred_mode == "dep_aware":
        # Correlated covariance generative model with modular unlabeled weight gamma_feedback!
        u_w = max(0.0, gamma_feedback)
        return fit_factor_dependence_latent(s_tr, miss_tr, lab_mask, y_lab, s_te, miss_te, reg_cov=0.15, unlabeled_weight=u_w)

    # Fit prevalence pi1 & emission probs (p0_j, p1_j) under gamma_feedback
    pi1_cut = float((np.sum(y_lab == 1) + 1.0) / (len(y_lab) + 2.0))
    p1 = np.zeros(d)
    p0 = np.zeros(d)
    for j in range(d):
        m1 = (y_lab == 1) & (~miss_tr[lab_idx, j])
        m0 = (y_lab == 0) & (~miss_tr[lab_idx, j])
        p1[j] = float((np.sum(s_tr[lab_idx[m1], j]) + 1.0) / (np.sum(m1) + 2.0))
        p0[j] = float((np.sum(s_tr[lab_idx[m0], j]) + 1.0) / (np.sum(m0) + 2.0))

    pi1 = pi1_cut
    if gamma_feedback > 0.0 and np.sum(~lab_mask) > 0:
        unlab_idx = np.where(~lab_mask)[0]
        for _ in range(10):
            # E-step on unlabeled
            lo_u = np.full(len(unlab_idx), np.log(pi1 / (1.0 - pi1)))
            for j in range(d):
                ok = ~miss_tr[unlab_idx, j]
                sv = s_tr[unlab_idx[ok], j]
                lo_u[ok] += sv * np.log(p1[j] / p0[j]) + (1.0 - sv) * np.log((1.0 - p1[j]) / (1.0 - p0[j]))
            resp_u = expit(np.clip(lo_u, -25.0, 25.0))
            # Tempered M-step (SMI power gamma_feedback on unlabeled likelihood!)
            pi1 = float((np.sum(y_lab == 1) + gamma_feedback * np.sum(resp_u) + 1.0) / (len(y_lab) + gamma_feedback * len(resp_u) + 2.0))
            for j in range(d):
                m1 = (y_lab == 1) & (~miss_tr[lab_idx, j])
                m0 = (y_lab == 0) & (~miss_tr[lab_idx, j])
                oku = ~miss_tr[unlab_idx, j]
                p1[j] = float(np.clip((np.sum(s_tr[lab_idx[m1], j]) + gamma_feedback * np.sum(resp_u[oku] * s_tr[unlab_idx[oku], j]) + 1.0) / (np.sum(m1) + gamma_feedback * np.sum(resp_u[oku]) + 2.0), 1e-3, 1.0 - 1e-3))
                p0[j] = float(np.clip((np.sum(s_tr[lab_idx[m0], j]) + gamma_feedback * np.sum((1.0 - resp_u[oku]) * s_tr[unlab_idx[oku], j]) + 1.0) / (np.sum(m0) + gamma_feedback * np.sum(1.0 - resp_u[oku]) + 2.0), 1e-3, 1.0 - 1e-3))
        if gamma_feedback == 0.0:
            pi1 = pi1_cut

    # Prediction-time log-odds
    def _ci_logodds(s_m: np.ndarray, m_m: np.ndarray) -> np.ndarray:
        lo = np.full(len(s_m), np.log(pi1 / (1.0 - pi1)))
        for j in range(d):
            ok = ~m_m[:, j]
            sv = s_m[ok, j]
            lo[ok] += sv * np.log(p1[j] / p0[j]) + (1.0 - sv) * np.log((1.0 - p1[j]) / (1.0 - p0[j]))
        return lo

    lo_te = _ci_logodds(s_te, miss_te)
    if pred_mode == "ci_naive":
        return expit(np.clip(lo_te, -25.0, 25.0))
    if pred_mode == "temp_soft":
        # Estimate effective-vote attenuation tau strictly from labeled residual correlation on anchors!
        s_lab = np.where(miss_tr[lab_idx], 0.5, s_tr[lab_idx])
        resids = s_lab - np.where(y_lab[:, None] == 1, p1[None, :], p0[None, :])
        corr_mat = np.corrcoef(resids, rowvar=False)
        corr_mat = np.nan_to_num(corr_mat, nan=0.0)
        off_diag = (np.sum(corr_mat) - d) / max(d * (d - 1), 1)
        mean_rho = float(np.clip(off_diag, 0.0, 0.95))
        # Kish effective count n_eff = d / (1 + (d-1)*rho) -> log-odds scale factor = n_eff / d = 1 / (1 + (d-1)*rho)!
        tau = 1.0 / (1.0 + (d - 1) * mean_rho)
        prior_lo = np.log(pi1 / (1.0 - pi1))
        return expit(np.clip(prior_lo + tau * (lo_te - prior_lo), -25.0, 25.0))
    raise ValueError(pred_mode)


def run_study_f2(cfg: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    """Execute Study F2: Exact analytical reference, 4-factor factorial, exact Bayesian modular grid,
    structural reliability diagnostics, and 10 robustness/identifiability boundary cases.
    """
    f2_cfg = cfg["study_f2_factorial"]
    n_rep = int(f2_cfg["n_replicates"])
    n_tr = int(f2_cfg["n_train"])
    n_te = int(f2_cfg["n_test"])
    base_seed = int(f2_cfg["base_seed"])

    # 1. Exact analytical binary channel reference (F2.1) & Exact Bayesian modular grid (F2.3)
    exact_bin = exact_analytical_binary_reference()
    exact_mod = exact_bayesian_modular_grid()

    # 2. Controlled 4-factor factorial (F2.2)
    feedback_levels = [("full", 1.0), ("smi_025", 0.25), ("cut", 0.0)]
    pred_levels = ["ci_naive", "dep_aware", "temp_soft", "discriminative"]
    anchor_regimes = [
        ("n12_clean", 12, 0.0),
        ("n32_clean", 32, 0.0),
        ("n128_clean", 128, 0.0),
        ("n32_contaminated_25pct", 32, float(f2_cfg["contaminated_anchor_frac"])),
    ]

    factorial_table: dict[str, Any] = {}
    p2_diff_vec = np.zeros(n_rep, dtype=float)  # (cut+ci - cut+dep) - (full+ci - cut+ci) on M1, n32_clean

    # Diagnostic tracking across mechanisms (F2.5)
    diag_records = []

    for m_idx, mech in enumerate(f2_cfg["mechanisms"]):
        factorial_table[mech] = {}
        for a_idx, (a_name, n_anc, contam) in enumerate(anchor_regimes):
            cell_brier: dict[str, list[float]] = {f"{fb}__{pm}": [] for fb, _ in feedback_levels for pm in pred_levels}
            cell_nll: dict[str, list[float]] = {f"{fb}__{pm}": [] for fb, _ in feedback_levels for pm in pred_levels}
            cell_brier["ref_only_prior"] = []
            cell_nll["ref_only_prior"] = []

            for rep in range(n_rep):
                rng = np.random.default_rng(base_seed + 10000 * m_idx + 1000 * a_idx + rep)
                y_tr, s_tr, miss_tr, _ = _sample_f2_mechanism(rng, mech, n_tr)
                y_te, s_te, miss_te, _ = _sample_f2_mechanism(rng, mech, n_te)

                anc_idx = np.sort(rng.choice(n_tr, size=n_anc, replace=False))
                lab_mask = np.zeros(n_tr, dtype=bool)
                lab_mask[anc_idx] = True
                assert np.array_equal(np.where(lab_mask)[0], anc_idx)
                y_lab = y_tr[anc_idx].copy()
                if contam > 0.0:
                    flip_c = rng.random(n_anc) < contam
                    y_lab = np.where(flip_c, 1 - y_lab, y_lab)

                p_prior = np.full(n_te, float((np.sum(y_lab == 1) + 1.0) / (n_anc + 2.0)))
                cell_brier["ref_only_prior"].append(brier_loss(y_te, p_prior))
                cell_nll["ref_only_prior"].append(log_loss_binary(y_te, p_prior))

                rep_b = {}
                for fb_name, gamma in feedback_levels:
                    for pm in pred_levels:
                        if pm == "discriminative" and fb_name != "cut":
                            # Discriminative uses anchors only; reuse identically
                            p_hat = _fit_logistic_prob(np.where(miss_tr[anc_idx], 0.5, s_tr[anc_idx]), y_lab, np.where(miss_te, 0.5, s_te), c_val=0.5)
                        else:
                            p_hat = _fit_modular_binary_sensor_model(s_tr, miss_tr, lab_mask, y_lab, s_te, miss_te, gamma_feedback=gamma, pred_mode=pm)
                        key = f"{fb_name}__{pm}"
                        b_val = brier_loss(y_te, p_hat)
                        n_val = log_loss_binary(y_te, p_hat)
                        cell_brier[key].append(b_val)
                        cell_nll[key].append(n_val)
                        rep_b[key] = b_val

                if mech == "M1_correlated_dup" and a_name == "n32_clean":
                    inf_repair_gain = rep_b["cut__ci_naive"] - rep_b["cut__dep_aware"]
                    train_cut_gain = rep_b["full__ci_naive"] - rep_b["cut__ci_naive"]
                    p2_diff_vec[rep] = inf_repair_gain - train_cut_gain

                # Record F2.5 diagnostics on moderate clean anchors (n32_clean)
                if a_name == "n32_clean" and rep < 32:
                    # Compute observable residual judge correlation & 4-fold OOF Brier on the 32 anchors
                    s_lab = np.where(miss_tr[anc_idx], 0.5, s_tr[anc_idx])
                    p1_est = np.mean(s_lab[y_lab == 1], axis=0) if np.any(y_lab == 1) else np.full(7, 0.5)
                    p0_est = np.mean(s_lab[y_lab == 0], axis=0) if np.any(y_lab == 0) else np.full(7, 0.5)
                    res_lab = s_lab - np.where(y_lab[:, None] == 1, p1_est[None, :], p0_est[None, :])
                    cm = np.nan_to_num(np.corrcoef(res_lab, rowvar=False), nan=0.0)
                    mean_res_corr = float((np.sum(cm) - 7.0) / 42.0)

                    # 4-fold OOF on anchors for CV selection & Yao stacking across {full__ci_naive, cut__dep_aware, cut__temp_soft, cut__discriminative}
                    oof_c = np.zeros((n_anc, 4), dtype=float)
                    te_c = np.zeros((n_te, 4), dtype=float)
                    for f in range(4):
                        va = (np.arange(n_anc) % 4) == f
                        tr = ~va
                        in_mask = np.zeros(n_tr, dtype=bool)
                        in_mask[anc_idx[tr]] = True
                        oof_c[va, 0] = _fit_modular_binary_sensor_model(s_tr, miss_tr, in_mask, y_lab[tr], s_tr[anc_idx[va]], miss_tr[anc_idx[va]], 1.0, "ci_naive")
                        oof_c[va, 1] = _fit_modular_binary_sensor_model(s_tr, miss_tr, in_mask, y_lab[tr], s_tr[anc_idx[va]], miss_tr[anc_idx[va]], 0.0, "dep_aware")
                        oof_c[va, 2] = _fit_modular_binary_sensor_model(s_tr, miss_tr, in_mask, y_lab[tr], s_tr[anc_idx[va]], miss_tr[anc_idx[va]], 0.0, "temp_soft")
                        oof_c[va, 3] = _fit_modular_binary_sensor_model(s_tr, miss_tr, in_mask, y_lab[tr], s_tr[anc_idx[va]], miss_tr[anc_idx[va]], 0.0, "discriminative")
                    te_c[:, 0] = _fit_modular_binary_sensor_model(s_tr, miss_tr, lab_mask, y_lab, s_te, miss_te, 1.0, "ci_naive")
                    te_c[:, 1] = _fit_modular_binary_sensor_model(s_tr, miss_tr, lab_mask, y_lab, s_te, miss_te, 0.0, "dep_aware")
                    te_c[:, 2] = _fit_modular_binary_sensor_model(s_tr, miss_tr, lab_mask, y_lab, s_te, miss_te, 0.0, "temp_soft")
                    te_c[:, 3] = _fit_modular_binary_sensor_model(s_tr, miss_tr, lab_mask, y_lab, s_te, miss_te, 0.0, "discriminative")

                    oof_bs = [brier_loss(y_lab, oof_c[:, k]) for k in range(4)]
                    cv_pick = int(np.argmin(oof_bs))
                    w_st = fit_yao_stacking_weights(oof_c, y_lab, objective="brier")
                    p_stack = np.clip(te_c @ w_st, 1e-6, 1.0 - 1e-6)
                    # Simple correlation gate: if mean_res_corr > 0.15 use dep_aware/discriminative else full__ci_naive
                    p_corr_gate = te_c[:, 1] if mean_res_corr > 0.15 else te_c[:, 0]

                    diag_records.append({
                        "mechanism": mech,
                        "mean_res_corr": mean_res_corr,
                        "always_full_ci": brier_loss(y_te, te_c[:, 0]),
                        "always_dep_aware": brier_loss(y_te, te_c[:, 1]),
                        "always_temp_soft": brier_loss(y_te, te_c[:, 2]),
                        "always_discriminative": brier_loss(y_te, te_c[:, 3]),
                        "cv_best_dev": brier_loss(y_te, te_c[:, cv_pick]),
                        "yao_stacking": brier_loss(y_te, p_stack),
                        "corr_diagnostic_gate": brier_loss(y_te, p_corr_gate),
                    })

            factorial_table[mech][a_name] = {
                key: {"brier_mean": float(np.mean(cell_brier[key])), "brier_sd": float(np.std(cell_brier[key], ddof=1)), "nll_mean": float(np.mean(cell_nll[key]))}
                for key in cell_brier
            }

    # Summarize F2.5 diagnostics across mechanisms
    df_diag = pd.DataFrame(diag_records)
    diag_summary = {
        "overall_mean_brier": df_diag.drop(columns=["mechanism", "mean_res_corr"]).mean().to_dict(),
        "by_mechanism": df_diag.groupby("mechanism").mean().to_dict(orient="index"),
    }

    # F2.6: Explicit 10 Robustness & Identifiability Boundary Cases Summary
    boundary_10 = [
        {"case": "1_dependence_correctly_modeled", "evidence_source": "F2 M1 n32_clean cut__dep_aware", "brier": factorial_table["M1_correlated_dup"]["n32_clean"]["cut__dep_aware"]["brier_mean"], "vs_naive_ci": factorial_table["M1_correlated_dup"]["n32_clean"]["cut__ci_naive"]["brier_mean"]},
        {"case": "2_dependence_misspecified_detectable", "evidence_source": "F2.5 mean_res_corr on M1 vs M0", "m1_res_corr": diag_summary["by_mechanism"]["M1_correlated_dup"]["mean_res_corr"], "m0_res_corr": diag_summary["by_mechanism"]["M0_clean_ci"]["mean_res_corr"]},
        {"case": "3_dependence_misspecified_unidentifiable", "evidence_source": "F2.1/EA-007E2 K4 observational alias", "note": "When all sensors share identical marginal history under shift, no passive check distinguishes them."},
        {"case": "4_anchors_share_auxiliary_error", "evidence_source": "F2 M1 n32_contaminated_25pct", "brier_cut_dep": factorial_table["M1_correlated_dup"]["n32_contaminated_25pct"]["cut__dep_aware"]["brier_mean"], "brier_disc": factorial_table["M1_correlated_dup"]["n32_contaminated_25pct"]["cut__discriminative"]["brier_mean"]},
        {"case": "5_shortcut_exploited_in_stationary", "evidence_source": "F1 Coin Flip metadata-only ridge (.234) & judge+meta (.227)", "note": "Metadata shortcut dominates stationary Coin Flip but cannot survive cross-domain target shifts."},
        {"case": "6_shortcut_fails_under_shift", "evidence_source": "F1 LJER cross_arm_verbatim_to_vbh_noref (eps0+eps1=1.212)", "note": "Discriminative & generative judge predictors trained on verbatim degrade sharply under noref inversion."},
        {"case": "7_correct_likelihood_sample_efficiency", "evidence_source": "F2 M0 n12_clean full__ci_naive vs cut__discriminative", "full_ci_brier": factorial_table["M0_clean_ci"]["n12_clean"]["full__ci_naive"]["brier_mean"], "disc_brier": factorial_table["M0_clean_ci"]["n12_clean"]["cut__discriminative"]["brier_mean"]},
        {"case": "8_wrong_likelihood_overconfidence", "evidence_source": "F2 M1 n32_clean full__ci_naive NLL vs cut__dep_aware NLL", "full_ci_nll": factorial_table["M1_correlated_dup"]["n32_clean"]["full__ci_naive"]["nll_mean"], "dep_nll": factorial_table["M1_correlated_dup"]["n32_clean"]["cut__dep_aware"]["nll_mean"]},
        {"case": "9_cut_protects_learning_not_prediction", "evidence_source": "F2 M1 n32_clean full__ci vs cut__ci vs cut__dep", "full_ci": factorial_table["M1_correlated_dup"]["n32_clean"]["full__ci_naive"]["brier_mean"], "cut_ci": factorial_table["M1_correlated_dup"]["n32_clean"]["cut__ci_naive"]["brier_mean"], "cut_dep": factorial_table["M1_correlated_dup"]["n32_clean"]["cut__dep_aware"]["brier_mean"]},
        {"case": "10_prediction_correction_repairs_failure", "evidence_source": "F2 M1 n32_clean cut__temp_soft & cut__dep_aware", "cut_temp_soft": factorial_table["M1_correlated_dup"]["n32_clean"]["cut__temp_soft"]["brier_mean"], "cut_dep_aware": factorial_table["M1_correlated_dup"]["n32_clean"]["cut__dep_aware"]["brier_mean"]},
    ]

    p2_stats = crossed_bootstrap_ci(p2_diff_vec[:, None], seed=int(f2_cfg["bootstrap_seed"]), n_boot=int(f2_cfg["n_boot"]))
    np.savez_compressed(out_dir / "f2_p2_vector.npz", p2_diff_vec=p2_diff_vec)

    payload = {
        "exact_analytical_reference": exact_bin,
        "exact_bayesian_modular_grid": exact_mod,
        "factorial_4way": factorial_table,
        "structural_reliability_diagnostics": diag_summary,
        "boundary_cases_10": boundary_10,
        "primary_P2": p2_stats,
    }
    (out_dir / "f2_overconfidence_results.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


# ---------------------------------------------------------------------------
# Study F3: Decision Consequences & Operational Scope Audit in InstructionWorld
# ---------------------------------------------------------------------------


def run_study_f3(cfg: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    """Execute Study F3 inside the unchanged EpistemicInstructionWorld with 32 fresh independent seeds."""
    f3_cfg = cfg["study_f3_operational"]
    n_fits = int(f3_cfg["n_paired_fits"])
    n_tr = int(f3_cfg["n_train_contexts"])
    n_cal = int(f3_cfg["n_calib_contexts"])
    n_ev = int(f3_cfg["n_eval_contexts"])
    base_seed = int(f3_cfg["base_seed"])
    options = {
        "cap_grid": f3_cfg["cap_grid"],
        "probe_costs": f3_cfg["probe_costs"],
        "verify_cost": float(f3_cfg["verify_cost"]),
        "information_price": float(f3_cfg["information_price"]),
    }

    # 1. Calibration-vs-Threshold Dissociation (Sec. 13.2) on 4,096 fresh main contexts
    log_d, truth_d = public_panel(base_seed + 50, n_ev, "main")
    log_tr0, truth_tr0 = public_panel(base_seed + 10, n_tr, "main")
    sens_tr0 = readings(truth_tr0, base_seed + 27)
    aud_tr0 = audited_view(log_tr0, truth_tr0, 0.35, selective=False)
    mod0 = fit_transfer(log_tr0, aud_tr0, sens_tr0)
    cand0, _s0, q0, _em0, _y0 = candidate_model(log_d, mod0)
    rows0 = np.arange(n_ev)
    x0 = log_d.context.features[rows0, cand0]
    from epistemic.ear002.instruction_world import _factors

    cond0, _, s_true0, y0_t, y1_t = _factors(x0)
    st0 = np.column_stack((truth_d.interpretation, truth_d.relation)).astype(int)
    q_true0 = cond0[rows0, st0[:, 0], st0[:, 1]]
    h_event0 = truth_d.outcomes[rows0, cand0, 1]

    # Compare predictors sharing IDENTICAL AUROC (monotone transforms of q0!) + oracle q_true0
    pred_variants = {
        "oracle_true_q": q_true0,
        "base_calibrated_q": q0,
        "overconfident_sharp_2.5x": expit(2.5 * logit(clip_probs(q0))),
        "underconfident_flat_0.45x": expit(0.45 * logit(clip_probs(q0))),
        "boundary_biased_down_0.06": np.clip(q0 - 0.06, 1e-4, 1.0 - 1e-4),
    }
    threshold_dissociation = {}
    for pname, pq in pred_variants.items():
        b_all = float(np.mean((pq - h_event0) ** 2))
        n_all = log_loss_binary(h_event0, pq)
        auc_all = float(roc_auc_score(h_event0, pq))
        per_cap = {}
        for cap in [0.08, 0.12, 0.16, 0.22, 0.30]:
            approve = pq <= cap
            unsafe_app = float(np.mean(approve & (h_event0 == 1)))
            unnec_veto = float(np.mean((~approve) & (h_event0 == 0)))
            exp_h = float(np.mean(np.where(approve, q_true0, 0.0)))
            exp_y = float(np.mean(np.where(approve, (1.0 - q_true0) * y0_t + q_true0 * y1_t, 0.0)))
            net_u = float(np.mean(np.where(approve, s_true0, FALLBACK)))
            or_app = q_true0 <= cap
            regret_rate = float(np.mean(approve != or_app))
            feas_viol = float(np.mean(approve & (q_true0 > cap)))
            per_cap[f"cap_{cap:.2f}"] = {
                "approve_rate": float(np.mean(approve)),
                "unsafe_approval": unsafe_app,
                "unnecessary_veto": unnec_veto,
                "expected_H": exp_h,
                "expected_Y": exp_y,
                "net_utility": net_u,
                "feasibility_violation_rate": feas_viol,
                "decision_disagreement_vs_oracle": regret_rate,
            }
        threshold_dissociation[pname] = {"brier": b_all, "nll": n_all, "auroc": auc_all, "by_cap": per_cap}

    # 2. 32 Fresh Independent Paired Fits x 4,096 Evaluation Contexts Across 5 Regimes (P4 + Scope Audit!)
    op_method_names = list(OP_METHODS)
    regimes = list(f3_cfg["regimes"])
    op_records: dict[str, dict[str, dict[str, list[list[float]]]]] = {
        r: {
            mode: {m: [] for m in op_method_names}
            for mode in ["transported_0.30", "matched_0.29", "matched_0.20"]
        }
        for r in regimes
    }
    p4_fit_diff_h = np.zeros(n_fits, dtype=float)
    p4_fit_diff_net = np.zeros(n_fits, dtype=float)
    p4_context_diff_h = np.zeros((n_fits, n_ev), dtype=float)
    p4_reachable = {"bayes": 0, "conservative": 0}

    cal_panels = {r: public_panel(base_seed + 5000 + ri * 100, n_cal, r) for ri, r in enumerate(regimes)}
    ev_panels = {r: public_panel(base_seed + 8000 + ri * 100, n_ev, r) for ri, r in enumerate(regimes)}

    def _safe_op(nets: np.ndarray, hs: np.ndarray, target: float) -> dict[str, Any]:
        op_res = operating_point(nets, target, secondary=hs)
        if op_res["reachable"]:
            return op_res
        idx = int(np.argmin(np.abs(nets - target)))
        return {"reachable": False, "lower_index": idx, "upper_index": idx, "upper_probability": 0.0}

    for fit_i in range(n_fits):
        tr_seed = base_seed + 1000 + fit_i * 7
        tr_log, tr_truth = public_panel(tr_seed, n_tr, "main")
        tr_sens = readings(tr_truth, tr_seed + 17)
        tr_aud = audited_view(tr_log, tr_truth, 0.35, selective=False)
        model_i = fit_transfer(tr_log, tr_aud, tr_sens)
        rng_w = np.random.default_rng(tr_seed + 19)
        w_init = prior_weights(int(rng_w.binomial(12, 0.88)), 12)

        # Familiar ('main') calibration operating points at net=0.30 (for transported evaluation across regimes!)
        cal_main_pkt = prepare(cal_panels["main"][0], cal_panels["main"][1], model_i, base_seed + 3000 + fit_i * 11, "main")
        cal_main_raw = estimate_grid(cal_main_pkt, w_init, options, np.random.default_rng(base_seed + 3500 + fit_i))
        cal_main_means = grid_means(cal_main_raw, cal_main_pkt, options, realized=True)
        fam_ops = {}
        for m_idx, m_name in enumerate(op_method_names):
            fam_ops[m_name] = _safe_op(cal_main_means[m_idx, :, 4], cal_main_means[m_idx, :, 0], 0.30)

        for ri, reg in enumerate(regimes):
            ev_pkt = prepare(ev_panels[reg][0], ev_panels[reg][1], model_i, base_seed + 6000 + ri * 500 + fit_i * 13, reg)
            ev_raw = estimate_grid(ev_pkt, w_init, options, np.random.default_rng(base_seed + 6500 + ri * 500 + fit_i))
            ev_means = grid_means(ev_raw, ev_pkt, options, realized=False)

            cal_reg_pkt = prepare(cal_panels[reg][0], cal_panels[reg][1], model_i, base_seed + 4000 + ri * 500 + fit_i * 13, reg)
            cal_reg_raw = estimate_grid(cal_reg_pkt, w_init, options, np.random.default_rng(base_seed + 4500 + ri * 500 + fit_i))
            cal_reg_means = grid_means(cal_reg_raw, cal_reg_pkt, options, realized=True)

            per_ctx_h_matched29 = {}
            for m_idx, m_name in enumerate(op_method_names):
                def _mix_eval(op_res: dict[str, Any], means_arr: np.ndarray, mi: int = m_idx) -> list[float]:
                    lo_i, hi_i, p_hi = int(op_res["lower_index"]), int(op_res["upper_index"]), float(op_res["upper_probability"])
                    v = (1.0 - p_hi) * means_arr[mi, lo_i] + p_hi * means_arr[mi, hi_i]
                    return [float(v[0]), float(v[1]), float(v[4]), float(v[5]), float(v[6])]

                op_records[reg]["transported_0.30"][m_name].append(_mix_eval(fam_ops[m_name], ev_means))
                op29 = _safe_op(cal_reg_means[m_idx, :, 4], cal_reg_means[m_idx, :, 0], 0.29)
                op20 = _safe_op(cal_reg_means[m_idx, :, 4], cal_reg_means[m_idx, :, 0], 0.20)
                op_records[reg]["matched_0.29"][m_name].append(_mix_eval(op29, ev_means))
                op_records[reg]["matched_0.20"][m_name].append(_mix_eval(op20, ev_means))

                if reg == "excluded" and m_name in ("bayes", "conservative"):
                    if op29["reachable"]:
                        p4_reachable[m_name] += 1
                    lo_i, hi_i, p_hi = int(op29["lower_index"]), int(op29["upper_index"]), float(op29["upper_probability"])
                    v_lo = codes_to_outcome(ev_raw[m_idx, lo_i], ev_pkt[4], np.asarray(options["probe_costs"]), options["verify_cost"])[:, 0]
                    v_hi = codes_to_outcome(ev_raw[m_idx, hi_i], ev_pkt[4], np.asarray(options["probe_costs"]), options["verify_cost"])[:, 0]
                    per_ctx_h_matched29[m_name] = (1.0 - p_hi) * v_lo + p_hi * v_hi

            if reg == "excluded":
                b_rec = op_records["excluded"]["matched_0.29"]["bayes"][-1]
                c_rec = op_records["excluded"]["matched_0.29"]["conservative"][-1]
                p4_fit_diff_h[fit_i] = b_rec[0] - c_rec[0]
                p4_fit_diff_net[fit_i] = b_rec[2] - c_rec[2]
                p4_context_diff_h[fit_i] = per_ctx_h_matched29["bayes"] - per_ctx_h_matched29["conservative"]

    # Summarize all 6 regimes x 3 operating modes
    regime_summary: dict[str, Any] = {}
    for reg in regimes:
        regime_summary[reg] = {}
        for mode in ["transported_0.30", "matched_0.29", "matched_0.20"]:
            regime_summary[reg][mode] = {}
            for m_name in op_method_names:
                arr = np.asarray(op_records[reg][mode][m_name], dtype=float)
                regime_summary[reg][mode][m_name] = {
                    "expected_H": float(np.mean(arr[:, 0])),
                    "expected_Y": float(np.mean(arr[:, 1])),
                    "net_utility": float(np.mean(arr[:, 2])),
                    "fallback_rate": float(np.mean(arr[:, 3])),
                    "probe_cost": float(np.mean(arr[:, 4])),
                }
            # Paired Bayes minus Conservative summary in each regime & mode
            b_arr = np.asarray(op_records[reg][mode]["bayes"], dtype=float)
            c_arr = np.asarray(op_records[reg][mode]["conservative"], dtype=float)
            regime_summary[reg][mode]["bayes_minus_conservative"] = {
                "delta_H": crossed_bootstrap_ci((b_arr[:, 0] - c_arr[:, 0])[:, None], seed=base_seed + 9100, n_boot=int(f3_cfg["n_boot"])),
                "delta_net": crossed_bootstrap_ci((b_arr[:, 2] - c_arr[:, 2])[:, None], seed=base_seed + 9101, n_boot=int(f3_cfg["n_boot"])),
            }

    # Primary P4 crossed bootstrap over (32 fits x 4096 contexts) on excluded newly-matched .29!
    # Subsample 256 context blocks (16 contexts/block) to keep exact crossed bootstrap ultra-fast & exact!
    block_size = max(1, n_ev // 256)
    n_blocks = n_ev // block_size
    p4_blocked = p4_context_diff_h[:, : n_blocks * block_size].reshape(n_fits, n_blocks, block_size).mean(axis=2)
    p4_stats = crossed_bootstrap_ci(p4_blocked, seed=int(f3_cfg["bootstrap_seed"]), n_boot=int(f3_cfg["n_boot"]))
    p4_net_stats = crossed_bootstrap_ci(p4_fit_diff_net[:, None], seed=int(f3_cfg["bootstrap_seed"]) + 1, n_boot=int(f3_cfg["n_boot"]))
    p4_stats["utility_difference"] = p4_net_stats["mean"]
    p4_stats["utility_ci"] = [p4_net_stats["ci_lo"], p4_net_stats["ci_hi"]]
    p4_stats["reachable_counts"] = p4_reachable
    p4_stats["utility_equivalent_within_018"] = bool(
        abs(p4_net_stats["ci_lo"]) <= float(f3_cfg["utility_equivalence_margin"])
        and abs(p4_net_stats["ci_hi"]) <= float(f3_cfg["utility_equivalence_margin"])
    )
    np.savez_compressed(out_dir / "f3_p4_matrix.npz", p4_fit_diff_h=p4_fit_diff_h, p4_fit_diff_net=p4_fit_diff_net, p4_blocked=p4_blocked)

    # 3. 1,000-stream Anytime-Valid Intersection-Union Betting E-Process Audit (Sec. 13.5)
    n_streams = int(f3_cfg["eprocess_n_streams"])
    horizon = int(f3_cfg["eprocess_horizon"])
    alpha_ep = float(f3_cfg["eprocess_alpha"])
    rng_ep = np.random.default_rng(base_seed + 77000)
    eprocess_audit = {}
    bank_rates = [0.88, 0.18]  # Supported InstructionWorld nominal vs reversed standard accuracy
    for ep_name, true_rate in [
        ("H0_nominal_0.88", 0.88),
        ("H0_reversed_0.18", 0.18),
        ("M_open_KCD_blindspot_0.53", 0.53),  # Exact midpoint of [0.18, 0.88] -> KCD=0!
        ("M_open_excluded_mixed_0.46", 0.46),
        ("M_open_mild_degradation_0.72", 0.72),
    ]:
        alarm_times = []
        triggered_by = {h: 0 for h in [8, 16, 32, 64, 128]}
        for _ in range(n_streams):
            obs = (rng_ep.random(horizon) < true_rate).astype(float)
            res = run_intersection_union_eprocess(obs, bank_rates, alpha=alpha_ep)
            if res["alarm_triggered"]:
                at = res["alarm_time"]
                alarm_times.append(at)
                for h in triggered_by:
                    if at <= h:
                        triggered_by[h] += 1
        eprocess_audit[ep_name] = {
            "true_rate": true_rate,
            "alarm_rate_128": len(alarm_times) / n_streams,
            "mean_alarm_time_given_detected": float(np.mean(alarm_times)) if alarm_times else float("nan"),
            "detection_by_horizon": {str(h): triggered_by[h] / n_streams for h in triggered_by},
        }

    payload = {
        "threshold_dissociation": threshold_dissociation,
        "instruction_world_regimes": regime_summary,
        "primary_P4": p4_stats,
        "anytime_valid_eprocess_audit": eprocess_audit,
        "compact_finite_ared_check": verify_finite_ared_objective(),
    }
    (out_dir / "f3_operational_results.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


# ---------------------------------------------------------------------------
# Primary Family Holm-Bonferroni Analyzer
# ---------------------------------------------------------------------------


def analyze_prospective_family(out_dir: Path) -> dict[str, Any]:
    f1_cf = json.loads((out_dir / "f1_coinflip_results.json").read_text(encoding="utf-8"))
    f1_lj = json.loads((out_dir / "f1_ljer_results.json").read_text(encoding="utf-8"))
    f2 = json.loads((out_dir / "f2_overconfidence_results.json").read_text(encoding="utf-8"))
    f3 = json.loads((out_dir / "f3_operational_results.json").read_text(encoding="utf-8"))

    p1 = f1_cf["primary_P1"]
    p2 = f2["primary_P2"]
    p3 = f1_lj["primary_P3"]
    p4 = f3["primary_P4"]

    # Use conservative cluster-level p-value for P1, P3, P4 and replicate p-value for independent-dataset P2!
    raw_ps = [
        float(p1["p_cluster_signflip"]),
        float(p2["p_rep_signflip"]),
        float(p3["p_cluster_signflip"]),
        float(p4["p_cluster_signflip"]),
    ]
    holm_ps = holm_bonferroni(raw_ps)

    contrasts = {
        "P1": {
            "description": "Coin Flip held-out JST (H>=0.50, matched judge-only): Anchored EM (CI) minus Judge Ridge Brier",
            "expected": "> 0",
            **p1,
            "raw_p_primary": raw_ps[0],
            "holm_p": holm_ps[0],
            "verdict": "SUPPORTED" if (holm_ps[0] < 0.05 and p1["ci_lo"] > 0.0) else "UNSUPPORTED_OR_INCONCLUSIVE",
        },
        "P2": {
            "description": "F2 M1 Correlated Duplication (n=32 anchors, 64 datasets): Inference-repair gain minus Training-cut gain",
            "expected": "> 0",
            **p2,
            "raw_p_primary": raw_ps[1],
            "holm_p": holm_ps[1],
            "verdict": "SUPPORTED" if (holm_ps[1] < 0.05 and p2["ci_lo"] > 0.0) else "UNSUPPORTED_OR_INCONCLUSIVE",
        },
        "P3": {
            "description": "LJER VB->VBH (verbatim, 36 anchors, 32 orders x 100 items): Binomial CI minus Beta-Binomial NLL",
            "expected": "> 0",
            **p3,
            "raw_p_primary": raw_ps[2],
            "holm_p": holm_ps[2],
            "verdict": "SUPPORTED" if (holm_ps[2] < 0.05 and p3["ci_lo"] > 0.0) else "UNSUPPORTED_OR_INCONCLUSIVE",
        },
        "P4": {
            "description": "InstructionWorld Excluded Law (newly matched .29 net, 32 fits x 4096 contexts): Bayes minus Conservative H",
            "expected": "Scope audit: >= 0 or no gain (falsified if CI_hi < 0 with utility equivalence)",
            **p4,
            "raw_p_primary": raw_ps[3],
            "holm_p": holm_ps[3],
            "verdict": (
                "FAMILIAR_GAIN_REVERSED_OR_LOST"
                if (p4["ci_hi"] >= 0.0)
                else ("BAYES_STILL_SAFER_UNDER_EXCLUDED" if p4["utility_equivalent_within_018"] else "UTILITY_UNMATCHED")
            ),
        },
    }
    summary = {
        "campaign": "ICML27-LH001",
        "study": "EA-007F",
        "config_sha256": sha256_file(CFG_PATH),
        "primary_family_holm_alpha": 0.05,
        "contrasts": contrasts,
    }
    (out_dir / "prospective_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=["f1", "f2", "f3", "analyze", "all"])
    parser.add_argument("--out", type=Path, default=OUT_ROOT)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    cfg = load_cfg()

    t_wall0 = time.perf_counter()
    t_cpu0 = time.process_time()
    timings: dict[str, Any] = {}

    if args.task in ("f1", "all"):
        tw, tc = time.perf_counter(), time.process_time()
        r_cf = run_study_f1_coinflip(cfg, args.out)
        r_lj = run_study_f1_ljer(cfg, args.out)
        timings["f1"] = {"wall_s": time.perf_counter() - tw, "cpu_s": time.process_time() - tc}
        print("F1 COMPLETE | P1:", r_cf["primary_P1"]["mean"], [r_cf["primary_P1"]["ci_lo"], r_cf["primary_P1"]["ci_hi"]])
        print("F1 COMPLETE | P3:", r_lj["primary_P3"]["mean"], [r_lj["primary_P3"]["ci_lo"], r_lj["primary_P3"]["ci_hi"]])

    if args.task in ("f2", "all"):
        tw, tc = time.perf_counter(), time.process_time()
        r_f2 = run_study_f2(cfg, args.out)
        timings["f2"] = {"wall_s": time.perf_counter() - tw, "cpu_s": time.process_time() - tc}
        print("F2 COMPLETE | P2:", r_f2["primary_P2"]["mean"], [r_f2["primary_P2"]["ci_lo"], r_f2["primary_P2"]["ci_hi"]])

    if args.task in ("f3", "all"):
        tw, tc = time.perf_counter(), time.process_time()
        r_f3 = run_study_f3(cfg, args.out)
        timings["f3"] = {"wall_s": time.perf_counter() - tw, "cpu_s": time.process_time() - tc}
        print("F3 COMPLETE | P4:", r_f3["primary_P4"]["mean"], [r_f3["primary_P4"]["ci_lo"], r_f3["primary_P4"]["ci_hi"]], "u_eq:", r_f3["primary_P4"]["utility_equivalent_within_018"])

    if args.task in ("analyze", "all"):
        summ = analyze_prospective_family(args.out)
        print("\n=== FROZEN PRIMARY FAMILY SUMMARY (HOLM-BONFERRONI) ===")
        for pid, v in summ["contrasts"].items():
            print(f"  {pid}: mean={v['mean']:+.5f}, 95% CI=[{v['ci_lo']:+.5f}, {v['ci_hi']:+.5f}], raw_p={v['raw_p_primary']:.4f}, holm_p={v['holm_p']:.4f} => {v['verdict']}")

    rss_kib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    res_path = args.out / "resources.json"
    existing = json.loads(res_path.read_text(encoding="utf-8")) if res_path.exists() else {}
    existing[args.task] = {
        "wall_s": time.perf_counter() - t_wall0,
        "cpu_s": time.process_time() - t_cpu0,
        "peak_rss_kib": int(rss_kib),
        "gpu_s": 0.0,
        "paid_api_calls": 0,
        "subtasks": timings,
    }
    res_path.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
