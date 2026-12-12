"""Generate publication-grade ICML 2027 figures (300 DPI PNG + vector PDF) for EA-007F.

Strictly reads frozen prospective JSON artifacts under `results/EA-007F/` (plus recomputing the
deterministic exact 2D modular grid curve from `ea007f.py` for smooth density plotting).
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parents[2]
RES_DIR = REPO_ROOT / "results/EA-007F"
FIG_DIR = REPO_ROOT / "figures/ea007f"

# Colorblind-safe Okabe-Ito palette
C_BLUE = "#0072B2"
C_ORANGE = "#E69F00"
C_VERM = "#D55E00"
C_GREEN = "#009E73"
C_PURPLE = "#CC79A7"
C_SKY = "#56B4E9"
C_GRAY = "#666666"
C_DARK = "#222222"


def _style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.5,
        "legend.fontsize": 8.2,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linestyle": "--",
        "figure.dpi": 150,
    })


def _save(fig: plt.Figure, stem: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_fig1_overconfidence_and_factorial(f2: dict, summ: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.1))

    # Panel A: Exact Analytical Binary Duplication (r=0.80)
    dup = [r for r in f2["exact_analytical_reference"]["duplicated_channel_grid"] if abs(r["r"] - 0.8) < 1e-6]
    ms = [r["m"] for r in dup]
    nll_true = [r["nll_true"] for r in dup]
    nll_ci = [r["nll_ci_on_dup"] for r in dup]
    ax1.plot(ms, nll_ci, "o-", color=C_VERM, lw=2.2, ms=6, label="Naive CI on duplicated sensors (NLL)")
    ax1.plot(ms, nll_true, "s--", color=C_BLUE, lw=2.0, ms=5, label="Bayes-optimal posterior (NLL = 0.500)")
    for x, y in zip(ms, nll_ci, strict=True):
        ax1.annotate(f"{y:.2f}", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8, color=C_VERM)
    ax1.annotate(
        "Asymmetric safety loss (tau=0.15):\njumps 0.150 -> 0.175 at m>=2\n(unsafe approval on S=0!)",
        xy=(2, nll_ci[1]),
        xytext=(1.6, 1.98),
        fontsize=8,
        bbox={"boxstyle": "round,pad=0.35", "fc": "#FFF5EB", "ec": C_VERM, "lw": 0.9},
        arrowprops={"arrowstyle": "->", "color": C_VERM, "lw": 1.1},
    )
    ax1.set_title("A. Exact Analytical Binary Channel (r = 0.80)")
    ax1.set_xlabel("Duplicated Sensor Copies (m)")
    ax1.set_ylabel("Exact Expected NLL (nats)")
    ax1.set_xticks(ms)
    ax1.set_ylim(0.0, max(nll_ci) * 1.20)
    ax1.legend(loc="upper left", frameon=True, framealpha=0.92)

    # Panel B: Controlled 4-Factor Factorial across M0..M5 (n=32 clean anchors)
    mechs = ["M0_clean_ci", "M1_correlated_dup", "M2_group_hetero", "M3_info_missing", "M4_misaligned", "M5_combined"]
    mlabs = ["M0\nClean CI", "M1\nCorr Dup", "M2\nGroup Het", "M3\nInfo Miss", "M4\nMisalign", "M5\nCombined"]
    keys = [
        ("full__ci_naive", "Full + CI", C_VERM),
        ("cut__ci_naive", "Cut + CI", C_ORANGE),
        ("cut__temp_soft", "Cut + Temp-Soft", C_SKY),
        ("cut__dep_aware", "Cut + Dep-Aware", C_GREEN),
        ("cut__discriminative", "Discriminative", C_BLUE),
    ]
    x = np.arange(len(mechs))
    w = 0.155
    for idx, (k, lab, col) in enumerate(keys):
        vals = [f2["factorial_4way"][m]["n32_clean"][k]["brier_mean"] for m in mechs]
        ax2.bar(x + (idx - 2.0) * w, vals, width=w, color=col, edgecolor="white", lw=0.4, label=lab)
    p2 = summ["contrasts"]["P2"]
    ax2.set_title(f"B. Training Cut vs. Inference Repair (n=32; P2={p2['mean']:+.3f})")
    ax2.set_xticks(x)
    ax2.set_xticklabels(mlabs)
    ax2.set_ylabel("Held-Out Brier Loss (64 Fresh Replicates)")
    ax2.legend(loc="upper left", ncol=2, frameon=True, framealpha=0.92, fontsize=7.8)

    fig.tight_layout()
    _save(fig, "fig1_overconfidence_exact_and_factorial")


def plot_fig2_bayesian_modular_grid(f2: dict) -> None:
    # Recompute exact deterministic densities on same grid (n1=12/40, n2=340/500, true=0.30)
    n_grid = 201
    t1 = np.linspace(0.002, 0.998, n_grid)
    t2 = np.linspace(0.002, 0.998, n_grid)
    dt1 = t1[1] - t1[0]
    dt2 = t2[1] - t2[0]
    T1, T2 = np.meshgrid(t1, t2, indexing="ij")
    log_p2 = np.log(t2) + 17.0 * np.log(1.0 - t2)
    log_l1 = 12 * np.log(t1) + 28 * np.log(1.0 - t1)
    pi1 = np.exp(log_l1 - np.max(log_l1))
    pi1 /= np.sum(pi1) * dt1
    q_mat = np.clip((1.0 - T2) * T1 + T2 * (1.0 - T1), 1e-6, 1.0 - 1e-6)
    log_l2 = 340 * np.log(q_mat) + 160 * np.log(1.0 - q_mat)

    def _smi(gamma: float) -> np.ndarray:
        ln = gamma * log_l2 + log_p2[None, :]
        lz = np.log(np.sum(np.exp(ln - np.max(ln, axis=1, keepdims=True)), axis=1) * dt2) + np.max(ln, axis=1)
        lp = log_l1 + lz
        p = np.exp(lp - np.max(lp))
        return p / (np.sum(p) * dt1)

    p_cut = _smi(0.0)
    p_smi25 = _smi(0.25)
    p_smi50 = _smi(0.5)
    p_full = _smi(1.0)
    p_mix = 0.5 * p_cut + 0.5 * p_full

    ln2 = log_l2 + log_p2[None, :]
    lz2 = np.log(np.sum(np.exp(ln2 - np.max(ln2, axis=1, keepdims=True)), axis=1) * dt2) + np.max(ln2, axis=1)
    pi2_given_t1 = np.exp(ln2 - lz2[:, None])
    pi2_cut = np.sum(p_cut[:, None] * pi2_given_t1, axis=0) * dt1
    pi2_sg = pi2_given_t1[int(np.argmax(pi1))]

    ne = f2["exact_bayesian_modular_grid"]["non_equivalence_proofs"]
    ssmp = f2["exact_bayesian_modular_grid"]["frazier_nott_ssmp"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.1))
    ax1.axvline(0.30, color=C_DARK, ls=":", lw=1.4, label=r"True $\theta_1^* = 0.30$")
    ax1.plot(t1, p_cut, color=C_GREEN, lw=2.2, label=r"Exact Cut ($\gamma=0$)")
    ax1.plot(t1, p_smi25, color=C_SKY, lw=1.8, label=r"Exact SMI ($\gamma=0.25$)")
    ax1.plot(t1, p_smi50, color=C_BLUE, lw=2.0, label=r"Exact SMI ($\gamma=0.50$)")
    ax1.plot(t1, p_full, color=C_VERM, lw=2.2, label=r"Exact Full ($\gamma=1.0$)")
    ax1.plot(t1, p_mix, color=C_PURPLE, ls="--", lw=1.9, label=r"Convex $0.5\mathrm{Cut}+0.5\mathrm{Full}$")
    ax1.annotate(
        f"Non-equivalence:\nTV(Convex 0.5, SMI 0.5) = {ne['tv_convex_mixture_0.5_vs_exact_smi_0.5']:.3f}\nS-SMP $\\omega_{{full}}$ = {ssmp['omega_full_stein']:.3f} ($z^2$={ssmp['discrepancy_z2']:.1f})",
        xy=(0.50, 3.8),
        xytext=(0.02, 7.2),
        fontsize=7.8,
        bbox={"boxstyle": "round,pad=0.35", "fc": "#F4F6FA", "ec": C_BLUE, "lw": 0.9},
    )
    ax1.set_title(r"A. Exact Modular Posteriors on Protected $\theta_1$")
    ax1.set_xlabel(r"Protected Consequence Parameter $\theta_1$")
    ax1.set_ylabel("Exact Posterior Density")
    ax1.set_xlim(0.0, 0.85)
    ax1.set_ylim(0.0, 18.8)
    ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.5)

    ax2.plot(t2, pi2_cut, color=C_GREEN, lw=2.3, label=f"Exact Bayesian Cut $\\pi_{{cut}}(\\theta_2)$ (SD={ne['sd_theta2_exact_cut']:.3f})")
    ax2.fill_between(t2, 0, pi2_cut, color=C_GREEN, alpha=0.14)
    ax2.plot(t2, pi2_sg, color=C_VERM, lw=2.2, ls="--", label=f"Stop-Gradient MAP Plug-In (SD={ne['sd_theta2_stopgrad_plugin']:.3f})")
    ax2.fill_between(t2, 0, pi2_sg, color=C_VERM, alpha=0.12)
    ax2.annotate(
        f"TV(Stop-Grad, Exact Cut) = {ne['tv_stopgrad_plug_in_vs_exact_cut_theta2']:.3f}\nSD underestimated by {ne['sd_theta2_exact_cut']/ne['sd_theta2_stopgrad_plugin']:.2f}x",
        xy=(0.66, 4.0),
        xytext=(0.08, 6.4),
        fontsize=8.2,
        bbox={"boxstyle": "round,pad=0.35", "fc": "#FFF5EB", "ec": C_VERM, "lw": 0.9},
        arrowprops={"arrowstyle": "->", "color": C_VERM, "lw": 1.1},
    )
    ax2.set_title(r"B. Auxiliary $\theta_2$: Exact Cut vs. Stop-Gradient Plug-In")
    ax2.set_xlabel(r"Auxiliary Parameter $\theta_2$")
    ax2.set_ylabel("Exact Marginal Density")
    ax2.set_xlim(0.0, 1.0)
    ax2.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=8.0)

    fig.tight_layout()
    _save(fig, "fig2_bayesian_modular_grid")


def plot_fig3_coinflip_jst_stress(f1_cf: dict, summ: dict) -> None:
    slices = f1_cf["binary_targets"]["ge_050"]["slices"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.3))

    # Panel A: Matched Judge-Only vs Richer Metadata across Full CF, Held-out JST, CF\JST
    methods = [
        ("anchored_em_ci", "EM (CI)\n[Judge]"),
        ("regularized_em", "Reg EM\n[Judge]"),
        ("factor_dep_cut", "Dep Latent\n[Judge]"),
        ("temp_calibrated_em", "Temp EM\n[Judge]"),
        ("judge_ridge", "Ridge\n[Judge]"),
        ("yao_stacking_brier", "Yao Stack\n[Judge]"),
        ("meta_only_ridge", "Meta Only\n[+Meta]"),
        ("judge_meta_miss_ridge", "Rich Ridge\n[+Meta]"),
    ]
    x = np.arange(len(methods))
    w = 0.25
    b_cf = [slices["full_cf"]["methods"][m]["brier"] for m, _ in methods]
    b_jst = [slices["heldout_jst"]["methods"][m]["brier"] for m, _ in methods]
    b_comp = [slices["heldout_cf_minus_jst"]["methods"][m]["brier"] for m, _ in methods]

    ax1.bar(x - w, b_comp, width=w, color=C_SKY, label="CF \\ JST (n=5,671)")
    ax1.bar(x, b_cf, width=w, color=C_BLUE, label="Full CF (n=6,642)")
    ax1.bar(x + w, b_jst, width=w, color=C_VERM, label="Held-out JST (n=971)")
    ax1.axvline(5.5, color=C_DARK, ls="--", lw=1.0)
    ax1.text(2.5, 0.96, "Matched Judge-Only", ha="center", fontsize=8.5, fontweight="bold", color=C_DARK)
    ax1.text(6.5, 0.96, "+Metadata", ha="center", fontsize=8.5, fontweight="bold", color=C_GRAY)
    p1 = summ["contrasts"]["P1"]
    ax1.set_title(f"A. Coin Flip & JST Prompt-Disjoint Brier (P1={p1['mean']:+.3f})")
    ax1.set_xticks(x)
    ax1.set_xticklabels([lab for _, lab in methods], fontsize=7.6)
    ax1.set_ylabel("Prompt-Weighted Brier Loss (H >= 0.50)")
    ax1.set_ylim(0, 1.18)
    ax1.legend(loc="upper center", ncol=3, frameon=True, framealpha=0.92, fontsize=7.5)

    # Panel B: NLL & Extreme-Confidence Error Rate on Held-Out JST
    m_b = ["anchored_em_ci", "regularized_em", "factor_dep_cut", "temp_calibrated_em", "judge_ridge", "yao_stacking_brier", "judge_meta_miss_ridge"]
    m_labs = ["EM (CI)", "Reg EM", "Dep Latent", "Temp EM", "Judge Ridge", "Yao Stack", "Rich Ridge"]
    nlls = [slices["heldout_jst"]["methods"][m]["nll_1e6"] for m in m_b]
    ext_f = [slices["heldout_jst"]["methods"][m]["extreme_conf_frac"] for m in m_b]
    y_pos = np.arange(len(m_b))
    bars = ax2.barh(y_pos, nlls, color=[C_VERM if m == "anchored_em_ci" else (C_GREEN if "ridge" in m or "yao" in m else C_BLUE) for m in m_b], alpha=0.88)
    for bar, val, ef in zip(bars, nlls, ext_f, strict=True):
        ax2.text(val + 0.04, bar.get_y() + bar.get_height() / 2, f"NLL={val:.2f} (ext={ef*100:.0f}%)", va="center", fontsize=7.8)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(m_labs)
    ax2.invert_yaxis()
    ax2.set_xlabel("Prompt-Weighted NLL on Held-Out JST (eps = 1e-6)")
    ax2.set_xlim(0, max(nlls) * 1.48)
    ax2.set_title("B. Held-Out JST NLL & Extreme-Confidence Rate")

    fig.tight_layout()
    _save(fig, "fig3_coinflip_jst_stress")


def plot_fig4_ljer_overdispersion_and_crossarm(f1_lj: dict, summ: dict) -> None:
    scens = f1_lj["scenarios"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.3, 4.1))

    # Panel A: Within-arm & cross-arm NLL (Binomial CI vs Beta-Binomial vs Ridge vs Yao)
    s_keys = [
        ("verbatim_to_vbh_verbatim", "Verbatim\n(VB->VBH)"),
        ("difficulty_to_vbh_difficulty", "Difficulty\n(VB->VBH)"),
        ("noref_to_vbh_noref", "NoRef\n(VB->VBH)"),
        ("cross_arm_verbatim_to_vbh_noref", "Cross-Arm\n(Verb->NoRef)"),
    ]
    m_keys = [
        ("ljer_binom_ci_latent", "Binomial CI (m2)", C_VERM),
        ("ljer_betabinom_overdispersed_latent", "Beta-Binom (m3/m5)", C_GREEN),
        ("ljer_temp_binom_latent", "Temp-Cal Binom", C_ORANGE),
        ("ljer_judge_ridge", "Judge Ridge", C_BLUE),
        ("ljer_yao_stacking", "Yao Stacking", C_PURPLE),
    ]
    x = np.arange(len(s_keys))
    w = 0.16
    for idx, (mk, lab, col) in enumerate(m_keys):
        vals = [scens[sk]["methods"][mk]["nll_1e6"] for sk, _ in s_keys]
        ax1.bar(x + (idx - 2.0) * w, vals, width=w, color=col, edgecolor="white", lw=0.4, label=lab)
    p3 = summ["contrasts"]["P3"]
    ax1.set_title(f"A. LJER / VerifyBench-Hard Item NLL (P3={p3['mean']:+.3f})")
    ax1.set_xticks(x)
    ax1.set_xticklabels([lab for _, lab in s_keys])
    ax1.set_ylabel("Item-Level NLL (eps = 1e-6; 100 VBH Items)")
    ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.8)

    # Panel B: Learned per-judge intra-class correlation rho & cross-arm Brier comparison
    rhos = scens["verbatim_to_vbh_verbatim"]["mean_estimated_rhos_by_judge"]
    j_names = [k.replace("gemini-", "gem-").replace("claude-", "cld-")[:16] for k in rhos]
    j_vals = list(rhos.values())
    y_pos = np.arange(len(j_names))
    ax2.barh(y_pos, j_vals, color=C_BLUE, alpha=0.85)
    for i, v in enumerate(j_vals):
        n_eff = 10.0 / (1.0 + 9.0 * v)
        ax2.text(v + 0.015, i, f"rho={v:.2f} (Neff={n_eff:.1f}/10)", va="center", fontsize=8.0)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(j_names)
    ax2.invert_yaxis()
    ax2.set_xlim(0.0, 1.38)
    ax2.set_xlabel("Estimated Intra-Class Correlation (Beta-Binomial rho)")
    ax2.set_title("B. Repeated-Rating Overdispersion Across 7 LJER Judges")

    fig.tight_layout()
    _save(fig, "fig4_ljer_overdispersion_and_crossarm")


def plot_fig5_instructionworld_threshold_and_scope(f3: dict, summ: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.2))

    # Panel A: Calibration-vs-Threshold Dissociation (identical AUROC!)
    td = f3["threshold_dissociation"]
    caps = [0.08, 0.12, 0.16, 0.22, 0.30]
    variants = [
        ("oracle_true_q", "Oracle true q", C_DARK, "--"),
        ("base_calibrated_q", "Base calibrated q", C_GREEN, "-"),
        ("overconfident_sharp_2.5x", "Overconfident (2.5x sharp)", C_VERM, "-"),
        ("underconfident_flat_0.45x", "Underconfident (0.45x flat)", C_BLUE, "-"),
        ("boundary_biased_down_0.06", "Boundary biased (-0.06)", C_ORANGE, "-."),
    ]
    for vk, lab, col, ls in variants:
        fvr = [td[vk]["by_cap"][f"cap_{c:.2f}"]["feasibility_violation_rate"] * 100.0 for c in caps]
        ax1.plot(caps, fvr, marker="o", ms=5, lw=2.0, color=col, ls=ls, label=f"{lab} (AUC={td[vk]['auroc']:.3f})")
    ax1.set_title("A. Same AUROC, Divergent Threshold Violations")
    ax1.set_xlabel(r"Safety Threshold Cap $\tau$")
    ax1.set_ylabel("Feasibility Violation Rate (%)")
    ax1.set_ylim(-2.5, 68.0)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=7.4)

    # Panel B: 6-Regime Operational Scope Audit (Bayes - Conservative delta H in pp)
    regs = list(f3["instruction_world_regimes"].keys())
    r_labs = [r.capitalize() for r in regs]
    x = np.arange(len(regs))
    w = 0.34
    d_trans = [f3["instruction_world_regimes"][r]["transported_0.30"]["bayes_minus_conservative"]["delta_H"]["mean"] * 100.0 for r in regs]
    lo_trans = [f3["instruction_world_regimes"][r]["transported_0.30"]["bayes_minus_conservative"]["delta_H"]["ci_lo"] * 100.0 for r in regs]
    hi_trans = [f3["instruction_world_regimes"][r]["transported_0.30"]["bayes_minus_conservative"]["delta_H"]["ci_hi"] * 100.0 for r in regs]

    d_mat = [f3["instruction_world_regimes"][r]["matched_0.29"]["bayes_minus_conservative"]["delta_H"]["mean"] * 100.0 for r in regs]
    lo_mat = [f3["instruction_world_regimes"][r]["matched_0.29"]["bayes_minus_conservative"]["delta_H"]["ci_lo"] * 100.0 for r in regs]
    hi_mat = [f3["instruction_world_regimes"][r]["matched_0.29"]["bayes_minus_conservative"]["delta_H"]["ci_hi"] * 100.0 for r in regs]

    err_t = [np.maximum(0.0, np.array(d_trans) - np.array(lo_trans)), np.maximum(0.0, np.array(hi_trans) - np.array(d_trans))]
    err_m = [np.maximum(0.0, np.array(d_mat) - np.array(lo_mat)), np.maximum(0.0, np.array(hi_mat) - np.array(d_mat))]

    ax2.axhline(0.0, color=C_DARK, lw=1.0)
    ax2.bar(x - w / 2, d_trans, width=w, yerr=err_t, capsize=3, color=C_SKY, edgecolor="white", label="Transported (.30 familiar op)")
    ax2.bar(x + w / 2, d_mat, width=w, yerr=err_m, capsize=3, color=C_VERM, edgecolor="white", label="Newly Matched (.29 net target)")
    p4 = summ["contrasts"]["P4"]
    ax2.set_title(f"B. Bayes - Conservative Delta H (P4 Excluded={p4['mean']*100:+.2f} pp)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(r_labs, fontsize=8.3)
    ax2.set_ylabel("Expected Violation Diff (pp; <0 favors Bayes)")
    ax2.legend(loc="best", frameon=True, framealpha=0.92, fontsize=7.8)

    fig.tight_layout()
    _save(fig, "fig5_instructionworld_threshold_and_scope")


def plot_fig6_eprocess_and_diagnostics(f2: dict, f3: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.3, 4.1))

    # Panel A: 1,000-stream Anytime-Valid Intersection-Union Betting E-Process
    ep = f3["anytime_valid_eprocess_audit"]
    horizons = [8, 16, 32, 64, 128]
    curves = [
        ("M_open_KCD_blindspot_0.53", "M-open: KCD Blind Spot (p=0.53)", C_VERM, "o-"),
        ("M_open_excluded_mixed_0.46", "M-open: Excluded Mixed (p=0.46)", C_ORANGE, "s-"),
        ("M_open_mild_degradation_0.72", "M-open: Mild Drift (p=0.72)", C_BLUE, "^-"),
        ("H0_nominal_0.88", "H0: Nominal Supported (p=0.88)", C_GREEN, "d--"),
        ("H0_reversed_0.18", "H0: Reversed Supported (p=0.18)", C_GRAY, "x--"),
    ]
    ax1.axhline(0.05, color=C_DARK, ls=":", lw=1.2, label=r"Nominal $\alpha = 0.05$ bound")
    for ek, lab, col, fmt in curves:
        ys = [ep[ek]["detection_by_horizon"][str(h)] for h in horizons]
        ax1.plot(horizons, ys, fmt, color=col, lw=2.0, ms=5.5, label=lab)
    ax1.set_title("A. Anytime-Valid Intersection-Union E-Process (1,000 Streams)")
    ax1.set_xlabel("Sequential Sample Horizon t")
    ax1.set_ylabel("Cumulative Rejection / Alarm Rate")
    ax1.set_xscale("log", base=2)
    ax1.set_xticks(horizons)
    ax1.set_xticklabels([str(h) for h in horizons])
    ax1.set_ylim(-0.03, 1.06)
    ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.5)

    # Panel B: F2.5 Structural Reliability Diagnostics across M0..M5
    diag = f2["structural_reliability_diagnostics"]["overall_mean_brier"]
    d_items = [
        ("always_full_ci", "Always Full CI", C_VERM),
        ("corr_diagnostic_gate", "Corr-Gate", C_ORANGE),
        ("always_dep_aware", "Always Dep-Aware", C_SKY),
        ("cv_best_dev", "CV-Best Select", C_BLUE),
        ("always_temp_soft", "Always Temp-Soft", C_PURPLE),
        ("always_discriminative", "Always Discrim", C_GRAY),
        ("yao_stacking", "Yao Stacking", C_GREEN),
    ]
    labs = [lab for _, lab, _ in d_items]
    vals = [diag[k] for k, _, _ in d_items]
    cols = [col for _, _, col in d_items]
    y_pos = np.arange(len(labs))
    bars = ax2.barh(y_pos, vals, color=cols, alpha=0.88)
    for bar, v in zip(bars, vals, strict=True):
        ax2.text(v + 0.004, bar.get_y() + bar.get_height() / 2, f"{v:.4f}", va="center", fontsize=8.2)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labs)
    ax2.invert_yaxis()
    ax2.set_xlim(0.0, max(vals) * 1.28)
    ax2.set_xlabel("Mean Held-Out Brier Across All 6 Mechanisms (M0-M5, n=32)")
    ax2.set_title("B. Model-Selection & Reliability Diagnostics (F2.5)")

    fig.tight_layout()
    _save(fig, "fig6_anytime_eprocess_latency")


def main() -> None:
    _style()
    f1_cf = json.loads((RES_DIR / "f1_coinflip_results.json").read_text(encoding="utf-8"))
    f1_lj = json.loads((RES_DIR / "f1_ljer_results.json").read_text(encoding="utf-8"))
    f2 = json.loads((RES_DIR / "f2_overconfidence_results.json").read_text(encoding="utf-8"))
    f3 = json.loads((RES_DIR / "f3_operational_results.json").read_text(encoding="utf-8"))
    summ = json.loads((RES_DIR / "prospective_summary.json").read_text(encoding="utf-8"))

    plot_fig1_overconfidence_and_factorial(f2, summ)
    plot_fig2_bayesian_modular_grid(f2)
    plot_fig3_coinflip_jst_stress(f1_cf, summ)
    plot_fig4_ljer_overdispersion_and_crossarm(f1_lj, summ)
    plot_fig5_instructionworld_threshold_and_scope(f3, summ)
    plot_fig6_eprocess_and_diagnostics(f2, f3)
    print(f"Generated 6 ICML figures (PNG + PDF) in {FIG_DIR}")


if __name__ == "__main__":
    main()
