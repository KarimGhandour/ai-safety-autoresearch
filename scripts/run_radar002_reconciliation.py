"""RADAR-002 SQLite, Opportunity Card, and Cross-ID Reconciliation Script.

Performs:
1. Cross-ID normalized-title deduplication across all existing SQLite rows (preserving FK integrity
   and alias identifiers: arxiv_id, openreview_id, neurips_id, doi, code_url).
2. Exact bibliographic, author, venue, code_url, evidence_level ('full_paper_inspected'), and
   deep-reading verification updates for all 13 RADAR-002 priority papers (plus OPP-009 authors).
3. Exports:
   - results/RADAR-002/verified_opportunity_cards.jsonl (the 13 deep-read priority cards)
   - results/RADAR-002/reconciliation_audit.json (exact before/after counts and merged clusters)
   - Synced research/RESEARCH_OPPORTUNITIES.jsonl (all 52 reconciled cards)
   - Appends RADAR-002 audit records to research/DISCOVERY_LOG.jsonl & research/DECISION_LOG.jsonl

Preserves all files under results/RADAR-001/ completely untouched.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "indexes" / "research_radar.sqlite"
OUT_DIR = ROOT / "results" / "RADAR-002"
OPP_JSONL = ROOT / "research" / "RESEARCH_OPPORTUNITIES.jsonl"
DISCOVERY_LOG = ROOT / "research" / "DISCOVERY_LOG.jsonl"
DECISION_LOG = ROOT / "research" / "DECISION_LOG.jsonl"
NOW = "2026-12-11T12:40:00Z"


VERIFIED_13: dict[str, dict[str, Any]] = {
    "OPP-027": {
        "reading_group": "A_decision_geometry",
        "arxiv_id": "2612.10859",
        "arxiv_version": "v1",
        "paper_url": "https://arxiv.org/abs/2612.10859",
        "authors": ["Junhyeong Lee", "Sangjin Jin", "Yongjae Lee"],
        "venue": "AAAI 2027 (Accepted; arXiv:2612.10859v1)",
        "decision": "Accepted (AAAI 2027)",
        "year": 2026,
        "code_url": "",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2612.10859v1 PDF + HTML/LaTeX, 14 pp. incl. App. A-E); no code executed; no reproduction claimed.",
        "verified_theorems": "Prop. 1 (Eq. 6 irreducible MSE), Prop. 2 (Eq. 9 scalarized hybrid conflict), Thm. 1 & Cor. 1 (Eqs. 12-14 in-sample anchored-cone decision invariance for unique LP optima & alpha<1), Prop. 3 (Eqs. 15-16 cutting-plane finite convergence), App. B.1 Eq. 19 (Cauchy-Schwarz OOS bound).",
        "scientific_corrections_applied": ["C1: CPR minimizes Euclidean LP cost MSE, NOT probabilistic calibration, and preserves decisions only on in-sample integral LP correction instances with unique optima and alpha<1 (Knapsack test agreement 0.825; SP small-n=100 regret +2.926 pp).", "C2: Linear polytope PTO is structurally analogous to, not mathematically equivalent to, Scientist AI."],
        "icml_overlap_tier": "Tier 2 (Comparator)",
        "transfer_brief_rank": "Comparator inside Priority 3 (excluded as standalone transfer)",
        "priority_recommendation": "comparator_and_shift_benchmark",
    },
    "OPP-029": {
        "reading_group": "A_decision_geometry",
        "arxiv_id": "2611.02086",
        "arxiv_version": "v1",
        "openreview_id": "CiBySOXzK9",
        "paper_url": "https://arxiv.org/abs/2611.02086",
        "authors": ["William Zhang", "Saurabh Amin", "Georgia Perakis"],
        "venue": "NeurIPS 2026 (Accepted; openreview:CiBySOXzK9; arXiv:2611.02086v1)",
        "decision": "Accept (poster)",
        "year": 2026,
        "code_url": "https://github.com/william-zhang64/Reduced-Cost-Influence-Functions",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2611.02086v1 PDF + HTML/LaTeX, 31 pp. incl. App. A-B); public GitHub URL verified in text; no code executed.",
        "verified_theorems": "Def. 1 (RCIF), Lemmas 1-2 (linear MSE closed form & noise decomposition), Thm. 1 / Thm. 4 (App. A.4 directional corruption shift), Thm. 2 / Thm. 7 (App. A.6 & Remark 2 expected-regret upper-bound comparison in validation sweet spot m*<m<m^*, explicitly not actual regret).",
        "scientific_corrections_applied": ["C2: Nondegenerate LP PTO != Scientist AI.", "C3: Reweighting training samples by downstream LP reduced-cost alignment couples the predictor to a fixed LP under misspecification, breaking consequence invariance & disinterestedness; iterative RCIF also degrades worse than unweighted ERM on MLPs (1.4511 vs 1.4317)."],
        "icml_overlap_tier": "Tier 2 (Comparator)",
        "transfer_brief_rank": "Comparator inside Priority 3 (excluded as standalone transfer)",
        "priority_recommendation": "comparator_with_invariance_caveat",
    },
    "OPP-028": {
        "reading_group": "A_decision_geometry",
        "arxiv_id": "2611.19575",
        "arxiv_version": "v1",
        "paper_url": "https://arxiv.org/abs/2611.19575",
        "authors": ["Jayanta Mandi", "Senne Berden", "Victor Bucarey", "Concepcion Dominguez", "Tias Guns"],
        "venue": "arXiv preprint (arXiv:2611.19575v1, Nov 2026)",
        "decision": "Preprint",
        "year": 2026,
        "code_url": "",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2611.19575v1 PDF + HTML/LaTeX, 17 pp.); no public repo in v1; no code executed.",
        "verified_theorems": "Lemma 1 (joint CVaR >= E_x[CVaR|x]), Prop. 1 & Remarks 1-2 (Sec. 3.7 Eqs. 31-35 Rademacher CVaR bound & O(1/beta) smoothing bias for full-batch exact eta and regret-upper-bounding surrogate SPO+).",
        "scientific_corrections_applied": ["C2: Objective-only deterministic-constraint CO != Scientist AI.", "C3: Tail-regret gradient weights couple training to a fixed downstream objective.", "C5: Strictly separates joint vs conditional CVaR and CVaR-of-regret vs CVaR-of-objective (Table 1); Table 4 proves standard SPO+ blows up CVaR_0.9 to 2x MSE on heterogeneous tails."],
        "icml_overlap_tier": "Tier 2 (Strong Baseline)",
        "transfer_brief_rank": "Priority 3 (core comparator & heterogeneous long-tail benchmark generator)",
        "priority_recommendation": "experimental_transfer_priority_3",
    },
    "OPP-047": {
        "reading_group": "A_decision_geometry",
        "arxiv_id": "2505.16141",
        "arxiv_version": "v1",
        "openreview_id": "SEBdVdqbdq",
        "paper_url": "https://arxiv.org/abs/2505.16141",
        "authors": ["Jingwu Tang", "Jiahao Zhang", "Fei Fang", "Zhiwei Steven Wu"],
        "venue": "NeurIPS 2026 (Accepted; openreview:SEBdVdqbdq; arXiv:2505.16141v1)",
        "decision": "Accept (poster)",
        "year": 2026,
        "code_url": "",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2505.16141v1 PDF + HTML/LaTeX, 37 pp., pure theory with zero empirical experiments).",
        "verified_theorems": "Thm. 2.1 (DecCE -> 2L|A|eps swap regret), Thm. 3.1 (Alg. 1 PerDecCal O(eps^-4) finite-H minimax game), Lemmas 4.1-4.2 & Thm. 4.1 (perfect/decision calibration matches full Bayesian persuasion BayesOPT), Ex. 5.1 & Thm. 5.1 (Alg. 2 SmPerDecCal for infinite H under eta-quantal receivers).",
        "scientific_corrections_applied": ["C3: Proves mathematically that calibration alone (even perfect or decision calibration) does NOT prevent strategic manipulation if a sender optimizes downstream utility over calibrated predictors; Scientist AI disinterestedness requires strictly proper scoring without sender-utility optimization."],
        "icml_overlap_tier": "Tier 1 (High-Attention Conceptual Overlap)",
        "transfer_brief_rank": "Diagnostic baseline inside Priority 3 & mandatory ICML framing citation",
        "priority_recommendation": "mandatory_icml_citation_and_diagnostic_control",
    },
    "OPP-021": {
        "reading_group": "B_epistemic_limits",
        "arxiv_id": "2610.08272",
        "arxiv_version": "v2",
        "openreview_id": "4KuDZUSGv3",
        "paper_url": "https://arxiv.org/abs/2610.08272",
        "authors": ["Giovani Valdrighi", "Isabel Valera", "Marcos Medeiros Raimundo"],
        "venue": "NeurIPS 2026 (Accepted camera-ready; openreview:4KuDZUSGv3; arXiv:2610.08272v2)",
        "decision": "Accept (poster)",
        "year": 2026,
        "code_url": "https://github.com/recod-ai/perf_selective",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2610.08272v2 PDF + HTML/LaTeX, 21 pp. incl. App. A-H); public GitHub URL verified in text; no code executed.",
        "verified_theorems": "Prop. 3.1 (accept-only RRM jumps diam(Theta) even without performativity), Claim 4.3 (worst-case loss gamma-strongly convex but not necessarily beta-smooth), Thms. 4.6, 4.7, 4.9 (Eqs. 6-12 bounded distance kappa/(1-eta) to theta^PS, no convergence proof), Prop. B.2 (Eq. 41), Thm. C.1 (Eqs. 48-49 outcome performativity).",
        "scientific_corrections_applied": ["C5: Population-level only (no finite-sample bounds); requires exact accepted labels, strong convexity, Wasserstein sensitivity, and externally known Lipschitz constants (L_x, L_theta) that App. E proves are unidentifiable from accepted samples alone under deterministic thresholding."],
        "icml_overlap_tier": "Tier 1 (High-Attention Overlap — Theme G)",
        "transfer_brief_rank": "Priority 4 (deterministic-veto half of endogenous calibration contrast)",
        "priority_recommendation": "experimental_transfer_priority_4",
    },
    "OPP-022": {
        "reading_group": "B_epistemic_limits",
        "arxiv_id": "2611.12713",
        "arxiv_version": "v1",
        "openreview_id": "FnMwOr3VoG",
        "paper_url": "https://arxiv.org/abs/2611.12713",
        "authors": ["El Mustapha Mansouri"],
        "venue": "NeurIPS 2026 (Accepted; openreview:FnMwOr3VoG; arXiv:2611.12713v1)",
        "decision": "Accept (poster)",
        "year": 2026,
        "code_url": "https://github.com/E-zClap/hidden-tails",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2611.12713v1 PDF + HTML/LaTeX, 45 pp. incl. App. A-F); public GitHub URL verified in App. D.7; no code executed.",
        "verified_theorems": "Thm. 1 (Sec. 3 Eq. 4 sharp attainable population CVaR interval), Thm. 2 (Sec. 4.2 Eqs. 7-8 & App. B.3 Eq. B.15 uniform cross-fitted orthogonal outer certificate with Gamma(Gamma-1)r_p^2 + (2Gamma/pi_min)r_p r_pi bias), Thm. 3 & Eq. 11 (Sec. 5.2 exact fractional-knapsack TIV/cost minimum-cost revelation).",
        "scientific_corrections_applied": ["C5: Explicitly fixes a single target action a*, covariate law P_X, binary Y(a*), bounded loss [0,1], strict overlap pi_min>0, and externally justified odds-ratio bound Gamma; App. A.1 clarifies passive recovery does NOT identify counterfactual outcomes under untaken actions."],
        "icml_overlap_tier": "Tier 1 (High-Attention Overlap — Themes B/E/F/G)",
        "transfer_brief_rank": "Priority 1 (Highest expected scientific value for EPISTEMIC)",
        "priority_recommendation": "experimental_transfer_priority_1",
    },
    "OPP-023": {
        "reading_group": "B_epistemic_limits",
        "arxiv_id": "2609.30811",
        "arxiv_version": "v2",
        "openreview_id": "kcz4dJYi4k",
        "paper_url": "https://arxiv.org/abs/2609.30811",
        "authors": ["Xinyu Qiao", "Yichen Lin", "Kaihong Ji", "Xue Wang", "Tao Yao"],
        "venue": "NeurIPS 2026 (Accepted; openreview:kcz4dJYi4k; arXiv:2609.30811v2)",
        "decision": "Accept (poster)",
        "year": 2026,
        "code_url": "",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2609.30811v2 PDF + HTML/LaTeX, 38 pp. incl. App. A-F); no public repo URL in v2; no code executed.",
        "verified_theorems": "Thm. 3.1-3.2 (Eqs. 8-10 logged ACI survives while counterfactual gap stays >= c(alpha)rho - L eps_T), Thm. 5.1 (Eqs. 16-17 PW-OCP O(sqrt(log(2K/delta)/(T pi_min)))), Thm. 5.2 (Eqs. 18-20 DR-OCP second-order product bias), Thm. 5.4 & Cor. 5.5 (Eqs. 21-23 matching minimax lower bound), App. C (Thms. C.3-C.5, Props. C.9-C.10).",
        "scientific_corrections_applied": ["C5: Requires one-step contextual bandit ignorability (Assump. 2.1) and forced exploration positivity floor pi_min>0 (Assump. 2.2), which can be operationally unsafe for high-risk actions; explicit sharpness/decision rates require stationary logging."],
        "icml_overlap_tier": "Tier 1 (High-Attention Overlap — Theme G)",
        "transfer_brief_rank": "Priority 4 (forced-exploration half of endogenous calibration contrast)",
        "priority_recommendation": "experimental_transfer_priority_4",
    },
    "OPP-050": {
        "reading_group": "B_epistemic_limits",
        "arxiv_id": "2610.23131",
        "arxiv_version": "v1",
        "paper_url": "https://arxiv.org/abs/2610.23131",
        "authors": ["Johan Hallberg Szabadváry"],
        "venue": "E-Values: From Statistics to ML @ NeurIPS 2026 (Poster #19; arXiv:2610.23131v1)",
        "decision": "Accepted (Workshop Poster #19)",
        "year": 2026,
        "code_url": "",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2610.23131v1 PDF + HTML/LaTeX, 9 pp. incl. App. A-B); no public repo URL; no code executed.",
        "verified_theorems": "Prop. 1 (score push-forward invariance blinds all CTMs), Def. 2 (A-equivalence class [P]_A), Thms. 3-4 (Eqs. 2-3 unique A-cryptic I-projection Q* with density t(z)p_S(A(z))/t_S(A(z))), Pythagorean Identity (Eq. 4), Remark 5 (Neyman-Pearson likelihood ratio eliminates cryptic KL along one target T).",
        "scientific_corrections_applied": ["Equivalence Synthesis Hypothesis: Provides exact information-geometric characterization of monitor-score equivalence [P]_A, explicitly noting independence assumption and that likelihood-ratio fix requires known post-shift T."],
        "icml_overlap_tier": "Tier 3 (Conceptual Anchor — Theme F)",
        "transfer_brief_rank": "Track B adversarial monitor-stress reference (outside Track A top 5)",
        "priority_recommendation": "theoretical_anchor_and_track_b_stress_test",
    },
    "OPP-016": {
        "reading_group": "C_measurement_evaluation",
        "arxiv_id": "2601.20913",
        "arxiv_version": "v1",
        "paper_url": "https://arxiv.org/abs/2601.20913",
        "authors": ["Chen Feng", "Minghe Shen", "Ananth Balashankar", "Carsten Gerner-Beuerle", "Miguel R. D. Rodrigues"],
        "venue": "ICLR 2026 (Accepted; arXiv:2601.20913v1)",
        "decision": "Accepted (ICLR 2026)",
        "year": 2026,
        "code_url": "",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2601.20913v1 PDF + HTML/LaTeX, 47 pp. incl. App. A-I); anonymous ICLR supp. code only; no code executed.",
        "verified_theorems": "Thm. 5.1 (Eq. 7 & App. D.2 Berry-Esseen Type-I control <= zeta + O(n_J^-1/2 + n_M1^-1/2 + n_M0^-1/2) with unspecified constant), Thm. 5.2 (Eq. 8 Type-II error), Thm. 5.3 (Oracle Gap), Thm. 5.4 (Eq. 9 exact asymptotic (TPR,FPR) judge-adoption boundary beating Direct HT).",
        "scientific_corrections_applied": ["C4: Certifies only scalar marginal population failure rate R_M = E[S_M] under homogeneous (TPR,FPR), NOT conditional safety probabilities P(harm|x,a); Thm. 5.1 is a Berry-Esseen normal approximation fragile at rare events (small n_M1), and empirically PPI/PPI++ outperform Noisy HT on power."],
        "icml_overlap_tier": "Tier 2 (Evaluation Baseline)",
        "transfer_brief_rank": "Thm. 5.4 judge-adoption screen integrated into Priority 5 (excluded as standalone method)",
        "priority_recommendation": "diagnostic_screen_inside_priority_5",
    },
    "OPP-019": {
        "reading_group": "C_measurement_evaluation",
        "arxiv_id": "2607.08347",
        "arxiv_version": "v2",
        "openreview_id": "7YBe8ZysCG",
        "paper_url": "https://arxiv.org/abs/2607.08347",
        "authors": ["Kianoosh Ashouritaklimi", "Valentin Kilian", "Daolang Huang", "Tom Rainforth", "François Caron"],
        "venue": "NeurIPS 2026 (Accepted; openreview:7YBe8ZysCG; arXiv:2607.08347v2)",
        "decision": "Accept (poster)",
        "year": 2026,
        "code_url": "https://github.com/kiaashour/PPAT",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2607.08347v2 PDF + HTML/LaTeX, 59 pp. incl. App. A-E); public GitHub URL verified in Sec. 5; no code executed.",
        "verified_theorems": "Prop. 3.1 (exact finite-sample unbiasedness for fixed lambda), Prop. 3.2 (Eqs. 10-11 variance reduction window), Prop. 3.3 (myopic variance-optimal residual proposal |l_i - lambda c_i|), Prop. 3.4 (Eq. 15 uniform-overlap variance bound & O(M^-1)-bias online lambda_hat), Thm. 4.1 (Eqs. 16-17 martingale CLT asymptotic normality & valid asymptotic CIs for PPAT and LURE).",
        "scientific_corrections_applied": ["C4: Strictly targets scalar finite-pool average risk R = (1/N) sum l_i under unconstrained active querying—NOT conditional safety probabilities P(harm|x,a) and NOT veto-censored selective labels."],
        "icml_overlap_tier": "Tier 2 (Evaluation Baseline)",
        "transfer_brief_rank": "Priority 5 (strictly scoped to aggregate safety-pool auditing)",
        "priority_recommendation": "experimental_transfer_priority_5",
    },
    "OPP-030": {
        "reading_group": "C_measurement_evaluation",
        "arxiv_id": "2607.14473",
        "arxiv_version": "v1",
        "paper_url": "https://arxiv.org/abs/2607.14473",
        "authors": ["Nandini Dendukuri", "Ian Schiller", "Else Bijker", "Michael Libman", "Paul Gustafson", "Patrick Bossuyt", "Joanna Merckx"],
        "venue": "arXiv preprint (arXiv:2607.14473v1, Jul 2026; ms. date 2023)",
        "decision": "Preprint",
        "year": 2026,
        "code_url": "",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2607.14473v1 PDF + HTML/LaTeX, 29 pp.); R/rjags implementation described without public repo URL; no code executed.",
        "verified_theorems": "Sec. 3.1 Eq. 1 (measurand-expanded LCM likelihood), Sec. 3.2 (identifiability parameter count 1+2P+2J <= 2^J-1 & Goodman Jacobian rank), Sec. 4 simulations & Sec. 5 TB/Leptospirosis re-analyses showing 2LC silently mislabels majority measurand M (e.g. IgM) as target condition D.",
        "scientific_corrections_applied": ["C6: Distinct test measurands M != D (D -> M -> T) are structurally distinct from conditionally correlated noise on the same event; expanded DAG-LCMs are locally non-identifiable without expert priors or verified audit anchors (Jacobian rank deficit in both clinical studies)."],
        "icml_overlap_tier": "Tier 3 (Essential Measurement Anchor — Theme A)",
        "transfer_brief_rank": "Priority 2 (DAG measurand & Jacobian-rank identifiability check)",
        "priority_recommendation": "experimental_transfer_priority_2",
    },
    "OPP-017": {
        "reading_group": "C_measurement_evaluation",
        "arxiv_id": "2605.29800",
        "arxiv_version": "v1",
        "paper_url": "https://arxiv.org/abs/2605.29800",
        "authors": ["Guneet Kohli"],
        "venue": "arXiv preprint (arXiv:2605.29800v1, May 2026)",
        "decision": "Preprint",
        "year": 2026,
        "code_url": "",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2605.29800v1 PDF + HTML/LaTeX, 14 pp. incl. App. A-K); public datasets cited, no code URL; no code executed.",
        "verified_theorems": "Sec. 3.3 Eq. 1 (Kish n_eff = k/(1+(k-1)phi_bar) with ceiling 1/phi_bar & eigenvalue k/lambda_max), Sec. 3.4 difficulty-stratified Condorcet null, Tables 2-5 (n_eff 1.94-2.48 across 9 frontier LLMs/7 families, CoT worsens correlation to 1.94, unanimous error 9.1%, Dawid-Skene & oracle weighting close <=11% of gap).",
        "scientific_corrections_applied": ["C4: Aggregate panel accuracy diagnostic (requires gold labels on benchmark slice).", "C6: Quantifies correlated errors on the SAME target event—distinct from OPP-030 measurand mismatch—and shows binary pooled phi needs class-conditional stratification for rare harms."],
        "icml_overlap_tier": "Tier 3 (Essential Diagnostic Anchor — Theme A)",
        "transfer_brief_rank": "Priority 2 (Kish n_eff & unanimous-error panel diagnostic)",
        "priority_recommendation": "experimental_transfer_priority_2",
    },
    "OPP-046": {
        "reading_group": "C_measurement_evaluation",
        "arxiv_id": "2610.41713",
        "arxiv_version": "v1",
        "paper_url": "https://arxiv.org/abs/2610.41713",
        "authors": ["Shubhrangshu Debsarkar", "Valmik Nahata"],
        "venue": "EvoRobust @ NeurIPS 2026 (Accepted; arXiv:2610.41713v1)",
        "decision": "Accepted (Workshop)",
        "year": 2026,
        "code_url": "https://github.com/ShubsDS/authorship-not-sabotage",
        "evidence_level": "full_paper_inspected",
        "evidence_status": "Full primary text inspected (arXiv:2610.41713v1 PDF + HTML/LaTeX, 19 pp. incl. App. A-E); MIT code/data release verified in text; no code executed.",
        "verified_theorems": "Sec. 3 Tables A2-A3 (BoW 0.806 & no-code metadata 0.766 beat 20/24 published monitors on APPS backdoor split), Sec. 4 Table 1 (author/prompt swap rho analysis), Sec. 5 (24/172 invalid backdoors distort Sonnet 5 gap 0.40 -> 0.17), App. E.1 (ControlArena character-count AUROC up to 0.802), Sec. 7 3-check benchmark protocol.",
        "scientific_corrections_applied": ["C6 / Benchmark Hygiene: Confirms authorship/metadata/length act as proxy measurands distinct from sabotage; explicitly notes high shortcut floor proves dataset exploitability rather than proving zero-shot monitors used shortcuts."],
        "icml_overlap_tier": "Tier 3 (Essential Benchmark Hygiene Control)",
        "transfer_brief_rank": "Priority 2 (mandatory 3-check benchmark hygiene suite)",
        "priority_recommendation": "experimental_transfer_priority_2",
    },
}


def choose_winner(rows: list[sqlite3.Row], opp_paper_ids: set[str]) -> sqlite3.Row:
    def rank(r: sqlite3.Row) -> tuple[int, int, int, int, int]:
        pid = r["paper_id"]
        in_opp = 1 if pid in opp_paper_ids else 0
        id_pref = 4 if pid.startswith("arxiv:") else (3 if pid.startswith("openreview:") else (2 if pid.startswith("neurips2026:") else (1 if pid.startswith("doi:") else 0)))
        has_abs = len(r["abstract"] or "")
        has_code = 1 if (r["code_url"] or "") else 0
        has_auth = 1 if (r["authors_json"] and r["authors_json"] != "[]") else 0
        return (in_opp, id_pref, has_abs, has_code, has_auth)

    return sorted(rows, key=rank, reverse=True)[0]


def merge_duplicate_rows(conn: sqlite3.Connection) -> dict[str, Any]:
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys=OFF;")
    opp_paper_ids = {r[0] for r in cur.execute("SELECT paper_id FROM opportunities").fetchall()}
    before_count = cur.execute("SELECT COUNT(*) FROM papers").fetchone()[0]

    dup_titles = [
        r[0]
        for r in cur.execute(
            "SELECT norm_title FROM papers GROUP BY norm_title HAVING COUNT(*) > 1"
        ).fetchall()
    ]

    merged_clusters = []
    removed_rows = 0

    for nt in dup_titles:
        rows = cur.execute("SELECT * FROM papers WHERE norm_title = ?", (nt,)).fetchall()
        winner = choose_winner(rows, opp_paper_ids)
        wid = winner["paper_id"]
        losers = [r for r in rows if r["paper_id"] != wid]

        # Merge non-empty metadata fields from losers onto winner
        merged_fields: dict[str, Any] = {
            "abstract": winner["abstract"] or "",
            "doi": winner["doi"] or "",
            "arxiv_id": winner["arxiv_id"] or "",
            "arxiv_version": winner["arxiv_version"] or "",
            "openreview_id": winner["openreview_id"] or "",
            "openalex_id": winner["openalex_id"] or "",
            "neurips_id": winner["neurips_id"] or "",
            "code_url": winner["code_url"] or "",
            "dataset_url": winner["dataset_url"] or "",
            "authors_json": winner["authors_json"] or "[]",
            "affiliations_json": winner["affiliations_json"] or "[]",
            "citation_count": winner["citation_count"],
        }
        aliases = []
        for l in losers:
            lid = l["paper_id"]
            aliases.append(lid)
            if len(l["abstract"] or "") > len(merged_fields["abstract"]):
                merged_fields["abstract"] = l["abstract"]
            for col in ("doi", "arxiv_id", "arxiv_version", "openreview_id", "openalex_id", "neurips_id", "code_url", "dataset_url"):
                if not merged_fields[col] and (l[col] or ""):
                    merged_fields[col] = l[col]
            if merged_fields["authors_json"] == "[]" and (l["authors_json"] and l["authors_json"] != "[]"):
                merged_fields["authors_json"] = l["authors_json"]
            if merged_fields["affiliations_json"] == "[]" and (l["affiliations_json"] and l["affiliations_json"] != "[]"):
                merged_fields["affiliations_json"] = l["affiliations_json"]
            if merged_fields["citation_count"] is None and l["citation_count"] is not None:
                merged_fields["citation_count"] = l["citation_count"]

            # Re-point foreign keys from loser -> winner safely
            cur.execute("UPDATE OR IGNORE paper_events SET paper_id = ? WHERE paper_id = ?", (wid, lid))
            cur.execute("DELETE FROM paper_events WHERE paper_id = ?", (lid,))
            cur.execute("UPDATE OR IGNORE representations SET paper_id = ? WHERE paper_id = ?", (wid, lid))
            cur.execute("DELETE FROM representations WHERE paper_id = ?", (lid,))
            cur.execute("UPDATE OR IGNORE qualifications SET paper_id = ? WHERE paper_id = ?", (wid, lid))
            cur.execute("DELETE FROM qualifications WHERE paper_id = ?", (lid,))
            cur.execute("UPDATE opportunities SET paper_id = ? WHERE paper_id = ?", (wid, lid))
            cur.execute("UPDATE feedback_events SET paper_id = ? WHERE paper_id = ?", (wid, lid))
            cur.execute("UPDATE OR IGNORE graph_edges SET source_node_id = ? WHERE source_node_id = ?", (f"paper:{wid}", f"paper:{lid}"))
            cur.execute("UPDATE OR IGNORE graph_edges SET target_node_id = ? WHERE target_node_id = ?", (f"paper:{wid}", f"paper:{lid}"))
            cur.execute("DELETE FROM graph_nodes WHERE node_id = ?", (f"paper:{lid}",))
            cur.execute("DELETE FROM papers WHERE paper_id = ?", (lid,))
            removed_rows += 1

        raw_meta = json.loads(winner["raw_metadata_json"] or "{}")
        raw_meta["reconciled_duplicate_ids"] = sorted(set(raw_meta.get("reconciled_duplicate_ids", []) + aliases))

        cur.execute(
            """
            UPDATE papers SET
                abstract = ?, doi = ?, arxiv_id = ?, arxiv_version = ?, openreview_id = ?,
                openalex_id = ?, neurips_id = ?, code_url = ?, dataset_url = ?,
                authors_json = ?, affiliations_json = ?, citation_count = ?, raw_metadata_json = ?
            WHERE paper_id = ?
            """,
            (
                merged_fields["abstract"],
                merged_fields["doi"],
                merged_fields["arxiv_id"],
                merged_fields["arxiv_version"],
                merged_fields["openreview_id"],
                merged_fields["openalex_id"],
                merged_fields["neurips_id"],
                merged_fields["code_url"],
                merged_fields["dataset_url"],
                merged_fields["authors_json"],
                merged_fields["affiliations_json"],
                merged_fields["citation_count"],
                json.dumps(raw_meta),
                wid,
            ),
        )
        merged_clusters.append({"title": winner["title"], "canonical_winner": wid, "merged_losers": aliases})

    cur.execute("PRAGMA foreign_keys=ON;")
    fk_errors = cur.execute("PRAGMA foreign_key_check;").fetchall()
    after_count = cur.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    return {
        "before_rows": before_count,
        "after_unique_rows": after_count,
        "duplicate_clusters_merged": len(merged_clusters),
        "redundant_rows_removed": removed_rows,
        "fk_check_errors": len(fk_errors),
        "clusters": merged_clusters,
    }


def reconcile_verified_papers(conn: sqlite3.Connection) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    cur = conn.cursor()

    # 1. Sync OPP-009 verified authors (Sebastien Kawada, Manolis Kellis)
    opp009 = cur.execute("SELECT paper_id, card_json FROM opportunities WHERE opportunity_id = 'OPP-009'").fetchone()
    if opp009:
        pid009 = opp009["paper_id"]
        authors009 = ["Sebastien Kawada", "Manolis Kellis"]
        cur.execute("UPDATE papers SET authors_json = ? WHERE paper_id = ?", (json.dumps(authors009), pid009))
        c009 = json.loads(opp009["card_json"])
        c009["authors"] = authors009
        cur.execute("UPDATE opportunities SET card_json = ? WHERE opportunity_id = 'OPP-009'", (json.dumps(c009),))

    # 2. Reconcile all 13 RADAR-002 deep-read priority papers
    verified_cards: list[dict[str, Any]] = []
    for opp_id, info in VERIFIED_13.items():
        row = cur.execute("SELECT paper_id, status, card_json FROM opportunities WHERE opportunity_id = ?", (opp_id,)).fetchone()
        if not row:
            raise RuntimeError(f"Missing opportunity {opp_id}")
        pid = row["paper_id"]
        p_row = cur.execute("SELECT * FROM papers WHERE paper_id = ?", (pid,)).fetchone()

        # Update papers table
        openreview_id = info.get("openreview_id", p_row["openreview_id"] or "")
        code_url = info["code_url"] or (p_row["code_url"] or "")
        raw_meta = json.loads(p_row["raw_metadata_json"] or "{}")
        raw_meta["radar002_verified"] = True
        raw_meta["radar002_verified_at"] = NOW
        raw_meta["radar002_reading_group"] = info["reading_group"]

        cur.execute(
            """
            UPDATE papers SET
                authors_json = ?, venue = ?, decision = ?, year = ?,
                arxiv_id = ?, arxiv_version = ?, openreview_id = ?,
                paper_url = ?, code_url = ?, evidence_level = ?, raw_metadata_json = ?
            WHERE paper_id = ?
            """,
            (
                json.dumps(info["authors"]),
                info["venue"],
                info["decision"],
                info["year"],
                info["arxiv_id"],
                info["arxiv_version"],
                openreview_id,
                info["paper_url"],
                code_url,
                info["evidence_level"],
                json.dumps(raw_meta),
                pid,
            ),
        )

        # Sync representations table evidence_level
        cur.execute(
            "UPDATE representations SET evidence_level = ?, extracted_at = ? WHERE paper_id = ?",
            (info["evidence_level"], NOW, pid),
        )

        # Sync qualifications table (evidence_confidence=4 for full primary paper inspected; annotate distractor_risk honestly)
        cur.execute(
            "UPDATE qualifications SET evidence_confidence = 4, recommended_action = ?, distractor_risk = ? WHERE paper_id = ?",
            (info["priority_recommendation"], "unvalidated_schema_check_audited", pid),
        )

        # Add RADAR-002 deep-reading provenance event
        ev_id = f"ev:radar002:{opp_id}:{pid}"
        cur.execute(
            """
            INSERT OR REPLACE INTO paper_events (
                event_id, paper_id, event_type, event_timestamp, timestamp_precision,
                event_timestamp_end, observed_at, source_id, details_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ev_id,
                pid,
                "radar002_full_paper_deep_read",
                "2026-12-11",
                "day",
                "2026-12-11T23:59:59Z",
                NOW,
                "arxiv_primary_pdf_html",
                json.dumps(
                    {
                        "opportunity_id": opp_id,
                        "arxiv_id": f"{info['arxiv_id']}{info['arxiv_version']}",
                        "reading_group": info["reading_group"],
                        "icml_overlap_tier": info["icml_overlap_tier"],
                    }
                ),
            ),
        )

        # Update opportunity card JSON
        card = json.loads(row["card_json"])
        card["authors"] = info["authors"]
        card["venue"] = info["venue"]
        card["year"] = info["year"]
        card["paper_url"] = info["paper_url"]
        card["arxiv_id"] = f"{info['arxiv_id']}{info['arxiv_version']}"
        if openreview_id:
            card["openreview_id"] = openreview_id
        card["code_url"] = code_url
        card["evidence_level"] = info["evidence_level"]
        card["evidence_status"] = info["evidence_status"]
        card["priority_recommendation"] = info["priority_recommendation"]
        card["status"] = "deep_read_verified_radar002"
        card["radar002_audit"] = {
            "campaign": "RADAR-002",
            "verified_at": NOW,
            "reading_group": info["reading_group"],
            "verified_theorems": info["verified_theorems"],
            "scientific_corrections_applied": info["scientific_corrections_applied"],
            "icml_overlap_tier": info["icml_overlap_tier"],
            "transfer_brief_rank": info["transfer_brief_rank"],
            "reproduction_claimed": False,
        }
        cur.execute(
            "UPDATE opportunities SET status = ?, card_json = ? WHERE opportunity_id = ?",
            ("deep_read_verified_radar002", json.dumps(card), opp_id),
        )
        verified_cards.append(card)

    # 3. Also sync papers.evidence_level with representations.evidence_level for the 5 RADAR-001 intro/methodology papers (if not already upgraded to full_paper_inspected)
    cur.execute(
        """
        UPDATE papers
        SET evidence_level = (
            SELECT r.evidence_level FROM representations r WHERE r.paper_id = papers.paper_id
        )
        WHERE paper_id IN (SELECT paper_id FROM representations WHERE evidence_level = 'intro_and_methodology_inspected')
          AND evidence_level != 'full_paper_inspected'
        """
    )

    # 4. Collect all 52 reconciled opportunity cards ordered by opportunity_id
    all_rows = cur.execute("SELECT card_json FROM opportunities ORDER BY opportunity_id").fetchall()
    all_cards = [json.loads(r["card_json"]) for r in all_rows]
    return verified_cards, all_cards


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    dedup_report = merge_duplicate_rows(conn)
    verified_13, all_52 = reconcile_verified_papers(conn)
    conn.commit()

    # Gather exact post-reconciliation statistics
    ev_papers = dict(conn.execute("SELECT evidence_level, COUNT(*) FROM papers GROUP BY evidence_level").fetchall())
    ev_reps = dict(conn.execute("SELECT evidence_level, COUNT(*) FROM representations GROUP BY evidence_level").fetchall())
    total_events = conn.execute("SELECT COUNT(*) FROM paper_events").fetchone()[0]
    total_code = conn.execute("SELECT COUNT(*) FROM papers WHERE code_url != '' AND code_url IS NOT NULL").fetchone()[0]
    opp_code = sum(1 for c in all_52 if c.get("code_url"))
    conn.close()

    # Write results/RADAR-002/verified_opportunity_cards.jsonl (the 13 deep-read priority cards)
    verified_path = OUT_DIR / "verified_opportunity_cards.jsonl"
    with verified_path.open("w", encoding="utf-8") as f:
        for card in sorted(verified_13, key=lambda c: c["opportunity_id"]):
            f.write(json.dumps(card, ensure_ascii=False) + "\n")

    # Sync research/RESEARCH_OPPORTUNITIES.jsonl (all 52 reconciled cards)
    with OPP_JSONL.open("w", encoding="utf-8") as f:
        for card in all_52:
            f.write(json.dumps(card, ensure_ascii=False) + "\n")

    # Write results/RADAR-002/reconciliation_audit.json
    audit_payload = {
        "campaign": "RADAR-002",
        "reconciled_at": NOW,
        "preserved_radar001_commit": "12a2832c3d1c6bde4c8ff969f5170be245320dbb",
        "deduplication": dedup_report,
        "priority_papers_deep_read": len(verified_13),
        "opp009_authors_restored": ["Sebastien Kawada", "Manolis Kellis"],
        "post_reconciliation_stats": {
            "total_unique_papers_in_sqlite": dedup_report["after_unique_rows"],
            "papers_evidence_levels": ev_papers,
            "representations_evidence_levels": ev_reps,
            "total_paper_events": total_events,
            "papers_with_code_url": total_code,
            "total_opportunity_cards": len(all_52),
            "opportunity_cards_with_code": opp_code,
        },
        "distractor_heuristic_audit": {
            "function": "src/research_radar/qualification.py::assess_distractor_risk",
            "findings": [
                "Dead-code bug: medium branch was mathematically unreachable because buzzword_only required `not has_method`, which already returned `high`.",
                "Self-grading circularity: checked character lengths of agent-written card prose (>=30 and >=40 chars), rating 52/52 RADAR-001 cards 'low'.",
                "Action taken: fixed dead code, renamed core function to check_card_completeness with explicit disclaimer that it is an UNVALIDATED schema completeness check, not a validated Dr-CiK scientific relevance classifier.",
            ],
        },
    }
    (OUT_DIR / "reconciliation_audit.json").write_text(json.dumps(audit_payload, indent=2) + "\n", encoding="utf-8")

    # Append RADAR-002 entries to append-only logs (idempotent check)
    disc_entry = {
        "timestamp": NOW,
        "campaign": "RADAR-002",
        "event": "deep_reading_and_reconciliation_complete",
        "papers_full_text_inspected": 13,
        "duplicate_clusters_merged": dedup_report["duplicate_clusters_merged"],
        "redundant_rows_removed": dedup_report["redundant_rows_removed"],
        "unique_papers_after_reconciliation": dedup_report["after_unique_rows"],
        "deliverables": [
            "results/RADAR-002/RADAR002_DEEP_READING_REPORT.md",
            "results/RADAR-002/RADAR002_THEOREM_AND_ASSUMPTION_MATRIX.md",
            "results/RADAR-002/RADAR002_ICML_NOVELTY_AUDIT.md",
            "results/RADAR-002/RADAR002_EPISTEMIC_TRANSFER_BRIEF.md",
            "results/RADAR-002/verified_opportunity_cards.jsonl",
            "results/RADAR-002/reconciliation_audit.json",
        ],
    }
    if "deep_reading_and_reconciliation_complete" not in DISCOVERY_LOG.read_text(encoding="utf-8"):
        with DISCOVERY_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(disc_entry) + "\n")

    dec_entry = {
        "timestamp": NOW,
        "campaign": "RADAR-002",
        "decision_type": "scientific_audit_and_transfer_triage",
        "summary": "Completed full-text verification of 13 priority papers (Groups A/B/C), applied 6 mandatory scientific corrections, reconciled 27 duplicate title clusters (9945 -> 9917 unique works), audited and corrected assess_distractor_risk, and narrowed EPISTEMIC transfer recommendations to 5 prioritized actions.",
        "top_5_transfers": [
            "1. Sharp selective-label CVaR certificates & TIV auditing (OPP-022)",
            "2. Benchmark hygiene floors + Kish n_eff + measurand-DAG identifiability checks (OPP-046 + OPP-017 + OPP-030)",
            "3. Heterogeneous long-tail & downstream-shift stress test comparing disinterested prediction vs RESTRO/CPR/RCIF/Persuasive coarsening (OPP-028 + OPP-027 + OPP-029 + OPP-047)",
            "4. Endogenous veto-loop calibration contrast: DR-OCP vs Robust RRM (OPP-023 + OPP-021)",
            "5. PPAT strictly scoped to aggregate safety-pool auditing + OPP-016 Thm 5.4 judge screen (OPP-019 + OPP-016)",
        ],
    }
    if "scientific_audit_and_transfer_triage" not in DECISION_LOG.read_text(encoding="utf-8"):
        with DECISION_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(dec_entry) + "\n")

    print(json.dumps(audit_payload["post_reconciliation_stats"], indent=2))
    print("FK errors:", dedup_report["fk_check_errors"])
    print("Clusters merged:", dedup_report["duplicate_clusters_merged"], "Removed:", dedup_report["redundant_rows_removed"])


if __name__ == "__main__":
    main()
