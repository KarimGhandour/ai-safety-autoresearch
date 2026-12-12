"""Independent Clean Computational Reconstruction Audit for EA-007F (ICML27-LH001, Section 18.2).

NOTE ON SCIENTIFIC CLASSIFICATION:
This script verifies *clean deterministic computational reproducibility* from the frozen config
(`configs/ear002_ea007f.yaml`) into a clean temporary directory (`/tmp/ea007f_reconstruction`).
It does NOT constitute independent external replication on new human data.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np

from epistemic.ear002.ea007f import (
    exact_analytical_binary_reference,
    exact_bayesian_modular_grid,
    run_intersection_union_eprocess,
    verify_finite_ared_objective,
)
from experiments.ear002.run_ea007f import (
    CFG_PATH,
    OUT_ROOT,
    analyze_prospective_family,
    load_cfg,
    sha256_file,
)

TOL = 1e-10


def _compare_scalar(name: str, orig: float, recon: float, tol: float = TOL) -> dict[str, Any]:
    diff = abs(float(orig) - float(recon))
    return {"metric": name, "original": float(orig), "reconstructed": float(recon), "abs_diff": diff, "passed": bool(diff <= tol)}


def main() -> None:
    cfg = load_cfg()
    cfg_sha = sha256_file(CFG_PATH)
    orig_summary = json.loads((OUT_ROOT / "prospective_summary.json").read_text(encoding="utf-8"))
    orig_f2 = json.loads((OUT_ROOT / "f2_overconfidence_results.json").read_text(encoding="utf-8"))
    orig_f3 = json.loads((OUT_ROOT / "f3_operational_results.json").read_text(encoding="utf-8"))

    recon_dir = Path("/tmp/ea007f_clean_reconstruction")
    if recon_dir.exists():
        shutil.rmtree(recon_dir)
    recon_dir.mkdir(parents=True)

    # 1. Re-run exact deterministic analytical references directly
    checks: list[dict[str, Any]] = []
    ref_bin = exact_analytical_binary_reference()
    orig_bin = orig_f2["exact_analytical_reference"]["duplicated_channel_grid"]
    for r0, r1 in zip(orig_bin, ref_bin["duplicated_channel_grid"], strict=True):
        checks.append(_compare_scalar(f"F2.1_dup_r{r0['r']}_m{r0['m']}_nll", r0["nll_ci_on_dup"], r1["nll_ci_on_dup"]))

    ref_mod = exact_bayesian_modular_grid()
    orig_mod = orig_f2["exact_bayesian_modular_grid"]
    checks.append(_compare_scalar("F2.3_tv_mix_vs_smi05", orig_mod["non_equivalence_proofs"]["tv_convex_mixture_0.5_vs_exact_smi_0.5"], ref_mod["non_equivalence_proofs"]["tv_convex_mixture_0.5_vs_exact_smi_0.5"]))
    checks.append(_compare_scalar("F2.3_tv_stopgrad_vs_cut", orig_mod["non_equivalence_proofs"]["tv_stopgrad_plug_in_vs_exact_cut_theta2"], ref_mod["non_equivalence_proofs"]["tv_stopgrad_plug_in_vs_exact_cut_theta2"]))

    ref_ared = verify_finite_ared_objective()
    checks.append(_compare_scalar("F3_ared_mc_bias_beta5", orig_f3["compact_finite_ared_check"]["nominal_observe_only"]["mc_m2_downward_bias_beta5"], ref_ared["nominal_observe_only"]["mc_m2_downward_bias_beta5"]))

    # 2. Re-run f1, f2, f3 in parallel isolated subprocesses with OMP_NUM_THREADS=1 for fast deterministic replay
    env = os.environ.copy()
    env.update({"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"})
    procs = {}
    for stage in ("f1", "f2", "f3"):
        sdir = recon_dir / f"stage_{stage}"
        sdir.mkdir(parents=True, exist_ok=True)
        procs[stage] = subprocess.Popen(
            [sys.executable, "-W", "ignore", "-m", "experiments.ear002.run_ea007f", stage, "--out", str(sdir)],
            env=env,
        )
    for stage, proc in procs.items():
        if proc.wait() != 0:
            raise RuntimeError(f"Reconstruction stage {stage} failed with exit code {proc.returncode}")
        for p in (recon_dir / f"stage_{stage}").iterdir():
            if p.name != "resources.json":
                shutil.move(str(p), str(recon_dir / p.name))

    recon_summary = analyze_prospective_family(recon_dir)

    for pid in ("P1", "P2", "P3", "P4"):
        o = orig_summary["contrasts"][pid]
        r = recon_summary["contrasts"][pid]
        checks.append(_compare_scalar(f"{pid}_mean", o["mean"], r["mean"]))
        checks.append(_compare_scalar(f"{pid}_ci_lo", o["ci_lo"], r["ci_lo"]))
        checks.append(_compare_scalar(f"{pid}_ci_hi", o["ci_hi"], r["ci_hi"]))
        checks.append(_compare_scalar(f"{pid}_holm_p", o["holm_p"], r["holm_p"]))

    for fname, key in [
        ("f1_coinflip_p1_matrix.npz", "p1_diff_matrix"),
        ("f2_p2_vector.npz", "p2_diff_vec"),
        ("f1_ljer_p3_matrix.npz", "p3_nll_diff_matrix"),
        ("f3_p4_matrix.npz", "p4_fit_diff_h"),
        ("f3_p4_matrix.npz", "p4_fit_diff_net"),
    ]:
        a = np.load(OUT_ROOT / fname)[key]
        b = np.load(recon_dir / fname)[key]
        checks.append(_compare_scalar(f"npz_{fname}_{key}_max_diff", 0.0, float(np.max(np.abs(a - b)))))

    # 3. Verify e-process audit deterministic match on KCD blindspot
    rng_ep = np.random.default_rng(int(cfg["study_f3_operational"]["base_seed"]) + 77000)
    rates = [("H0_nominal_0.88", 0.88), ("H0_reversed_0.18", 0.18), ("M_open_KCD_blindspot_0.53", 0.53)]
    for ep_name, rate in rates:
        n_s = int(cfg["study_f3_operational"]["eprocess_n_streams"])
        h = int(cfg["study_f3_operational"]["eprocess_horizon"])
        hits = sum(run_intersection_union_eprocess((rng_ep.random(h) < rate).astype(float), [0.88, 0.18], 0.05)["alarm_triggered"] for _ in range(n_s))
        checks.append(_compare_scalar(f"eprocess_{ep_name}_alarm_rate", orig_f3["anytime_valid_eprocess_audit"][ep_name]["alarm_rate_128"], hits / n_s))

    shutil.rmtree(recon_dir)
    all_passed = all(c["passed"] for c in checks)
    audit = {
        "classification": "clean_deterministic_computational_reproducibility_not_external_replication",
        "config_sha256": cfg_sha,
        "tolerance": TOL,
        "total_checks": len(checks),
        "passed_checks": sum(c["passed"] for c in checks),
        "all_passed": all_passed,
        "max_abs_diff": max(c["abs_diff"] for c in checks),
        "checks": checks,
    }
    (OUT_ROOT / "reconstruction_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(f"RECONSTRUCTION AUDIT: {audit['passed_checks']}/{audit['total_checks']} passed (max_abs_diff={audit['max_abs_diff']:.2e})")
    if not all_passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
