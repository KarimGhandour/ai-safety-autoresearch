"""Reproducible Phase 2 & 3 acquisition script: NeurIPS 2026 bulk index + multi-bucket screening + abstract fetch."""

from __future__ import annotations

import concurrent.futures
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from research_radar.embeddings import lexical_and_svd_screen
from research_radar.models import PaperEvent, PaperRecord
from research_radar.normalization import deduplicate_papers, normalize_title, precision_interval_end
from research_radar.sources.neurips import fetch_neurips_abstract, load_neurips_2026_bulk
from research_radar.storage import RadarStore, append_jsonl, write_jsonl


DB_PATH = Path("data/indexes/research_radar.sqlite")
RESULTS_DIR = Path("results/RADAR-001")
RESEARCH_DIR = Path("research")

# Multi-bucket scientific queries across all 5 exploration budget categories
SCREENING_QUERIES = {
    # Bucket 1: Direct AI safety & predictive intelligence (25%)
    "direct_oversight_and_monitors": (
        "ai safety oversight monitor verification judge reward hacking deceptive alignment "
        "evaluation awareness chain of thought faithfulness latent monitor guardrail abstention"
    ),
    "direct_predictive_and_probabilistic_safety": (
        "scientist ai predictive safety bayesian posterior epistemic uncertainty calibration "
        "world model consequence prediction probabilistic self consistency risk control"
    ),
    # Bucket 2: Adjacent ML methodologies (30%)
    "adj_measurement_and_noisy_labels": (
        "noisy labels measurement error latent variable identifiability weak supervision "
        "correlated errors annotation disagreement judge bias label noise calibration"
    ),
    "adj_selective_prediction_and_conformal": (
        "conformal prediction conformal risk control selective prediction abstention defer "
        "e-values anytime valid sequential testing test martingale stopping rule"
    ),
    "adj_active_measurement_and_bayes_design": (
        "bayesian experimental design active learning active testing information acquisition "
        "prediction powered inference semi supervised scarce labels surrogate evaluation"
    ),
    "adj_compositional_and_world_models": (
        "compositional generalization probabilistic circuits gflownet structured inference "
        "latent world model counterfactual rollout model based reinforcement learning"
    ),
    "adj_endogenous_and_performative": (
        "performative prediction distribution shift feedback loop selective labels censoring "
        "endogenous data shift strategic classification online learning continual calibration"
    ),
    # Bucket 3: Cross-domain methodological transfer (20%)
    "xdom_predict_then_optimize_or": (
        "predict then optimize decision focused learning regret contextual stochastic optimization "
        "operations research inventory routing risk sensitive spectral risk cvar"
    ),
    "xdom_medical_and_scientific_uncertainty": (
        "clinical diagnosis medical imaging pathology diagnostic error biological failure "
        "weather extreme event rare event simulation scientific discovery surrogate"
    ),
    "xdom_robotics_and_control_safety": (
        "safe control barrier function trajectory uncertainty robot world model "
        "offline reinforcement learning epigraph safety constrained mdp"
    ),
    "xdom_econometrics_causal_and_interp": (
        "partial identification causal identification observational equivalence instrumental variable "
        "mechanistic interpretability weight space linear representation probing"
    ),
    # Bucket 4: Evaluation science & agent trajectories (15%)
    "eval_measurement_and_benchmarks": (
        "benchmark validity evaluation methodology item response theory psychometric leaderboard "
        "forecasting performance calibration auditing trajectory evaluation agentic"
    ),
    # Bucket 5: Contradictory & negative results (10%)
    "contra_limits_and_simple_baselines": (
        "not sufficient fails failure mode limitations illusion myth simple baseline beats "
        "fallacy brittle unfaithful miscalibrated breakdown impossibility lower bound"
    ),
}

BUCKET_MAP = {
    "direct_oversight_and_monitors": "direct_safety_and_predictive",
    "direct_predictive_and_probabilistic_safety": "direct_safety_and_predictive",
    "adj_measurement_and_noisy_labels": "adjacent_ml_methodologies",
    "adj_selective_prediction_and_conformal": "adjacent_ml_methodologies",
    "adj_active_measurement_and_bayes_design": "adjacent_ml_methodologies",
    "adj_compositional_and_world_models": "adjacent_ml_methodologies",
    "adj_endogenous_and_performative": "adjacent_ml_methodologies",
    "xdom_predict_then_optimize_or": "cross_domain_transfer",
    "xdom_medical_and_scientific_uncertainty": "cross_domain_transfer",
    "xdom_robotics_and_control_safety": "cross_domain_transfer",
    "xdom_econometrics_causal_and_interp": "cross_domain_transfer",
    "eval_measurement_and_benchmarks": "workshops_and_emerging",
    "contra_limits_and_simple_baselines": "contradictory_and_foundational",
}

TOP_K_MAP = {
    "direct_oversight_and_monitors": 26,
    "direct_predictive_and_probabilistic_safety": 24,
    "adj_measurement_and_noisy_labels": 18,
    "adj_selective_prediction_and_conformal": 18,
    "adj_active_measurement_and_bayes_design": 16,
    "adj_compositional_and_world_models": 16,
    "adj_endogenous_and_performative": 16,
    "xdom_predict_then_optimize_or": 14,
    "xdom_medical_and_scientific_uncertainty": 14,
    "xdom_robotics_and_control_safety": 14,
    "xdom_econometrics_causal_and_interp": 14,
    "eval_measurement_and_benchmarks": 20,
    "contra_limits_and_simple_baselines": 22,
}


def main() -> None:
    t0 = time.time()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    RESEARCH_DIR.mkdir(parents=True, exist_ok=True)

    raw_records = load_neurips_2026_bulk()
    unique_records, dedup_stats = deduplicate_papers(raw_records)
    print(f"Loaded NeurIPS 2026 bulk: {dedup_stats}")

    store = RadarStore(DB_PATH)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Persist all unique NeurIPS 2026 metadata records into SQLite
    for rec in unique_records:
        p = PaperRecord(
            paper_id=rec["paper_id"],
            title=rec["title"],
            authors=rec["authors"],
            affiliations=rec["affiliations"],
            year=rec["year"],
            venue=rec["venue"],
            track=rec["track"],
            decision=rec["decision"],
            domain=rec["domain"],
            abstract=rec["abstract"],
            openreview_id=rec.get("openreview_id"),
            neurips_id=rec.get("neurips_id"),
            paper_url=rec["paper_url"],
            code_url=rec.get("code_url", ""),
            dataset_url=rec.get("dataset_url", ""),
            discovery_source=rec["discovery_source"],
            acquired_at=rec["acquired_at"],
            evidence_level=rec["evidence_level"],
            raw_metadata=rec.get("raw_metadata", {}),
        )
        store.upsert_paper(p, normalize_title(p.title))
    store.commit()

    # Screen all 9,274 titles + topics + tracks locally on CPU
    corpus_texts = [
        f"{r['title']} | {r['domain']} | {r['track']} | {r['decision']}"
        for r in unique_records
    ]
    hits = lexical_and_svd_screen(corpus_texts, SCREENING_QUERIES, top_k_per_query=28)

    selected: dict[str, dict] = {}
    for qname, scored in hits.items():
        limit = TOP_K_MAP[qname]
        for idx, score in scored[:limit]:
            rec = unique_records[idx]
            pid = rec["paper_id"]
            if pid not in selected:
                selected[pid] = {
                    **rec,
                    "discovery_category": BUCKET_MAP[qname],
                    "matched_queries": [(qname, score)],
                }
            else:
                selected[pid]["matched_queries"].append((qname, score))

    # Also explicitly guarantee inclusion of key known-relevance / Bengio / Hernández-Orallo / Koyejo / Gidel / LawZero NeurIPS 2026 items
    watchlist_patterns = [
        r"epistemic arbitration|llms can verify what they still accept",
        r"chain-of-thought is not sufficient for explainability",
        r"prompt optimization makes reward hacking legible",
        r"loracles",
        r"alien space of science",
        r"do enterprise systems need learned world models",
        r"generative recursive reasoning",
        r"probabilistic calibration",
        r"distributional reinforcement learning using characteristic",
    ]
    watch_re = re.compile("|".join(watchlist_patterns), re.I)
    for rec in unique_records:
        if watch_re.search(rec["title"]) or any(
            any(nm in a.lower() for nm in ("yoshua bengio", "gauthier gidel", "hernández-orallo", "hernandez-orallo", "sanmi koyejo"))
            for a in rec["authors"]
        ):
            pid = rec["paper_id"]
            if pid not in selected:
                selected[pid] = {
                    **rec,
                    "discovery_category": "direct_safety_and_predictive",
                    "matched_queries": [("watchlist_program_match", 1.0)],
                }

    print(f"Shortlisted {len(selected)} diverse NeurIPS 2026 papers for abstract acquisition.")

    # Politely fetch real abstracts from neurips.cc virtual pages (small thread pool)
    session = requests.Session()
    fetched_count = 0

    def _fetch_one(item: tuple[str, dict]) -> tuple[str, str]:
        pid, rec = item
        url = rec.get("paper_url", "")
        if "neurips.cc/virtual/2026/" not in url:
            return pid, ""
        try:
            abs_txt = fetch_neurips_abstract(url, session=session, timeout=12)
            return pid, abs_txt
        except Exception:
            return pid, ""

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for pid, abs_txt in ex.map(_fetch_one, list(selected.items())):
            if abs_txt:
                selected[pid]["abstract"] = abs_txt
                selected[pid]["evidence_level"] = "abstract_inspected"
                fetched_count += 1
                store.conn.execute(
                    "UPDATE papers SET abstract = ?, evidence_level = ?, discovery_category = ? WHERE paper_id = ?",
                    (abs_txt, "abstract_inspected", selected[pid]["discovery_category"], pid),
                )
                store.add_event(
                    PaperEvent(
                        event_id=f"ev_nips_{pid}",
                        paper_id=pid,
                        event_type="conference_presentation",
                        event_timestamp="2026-12-09",
                        timestamp_precision="day",
                        event_timestamp_end=precision_interval_end("2026-12-09", "day"),
                        observed_at=now_iso,
                        source_id="neurips_2026_official_json",
                        details={"decision": selected[pid]["decision"], "track": selected[pid]["track"]},
                    )
                )
            else:
                store.conn.execute(
                    "UPDATE papers SET discovery_category = ? WHERE paper_id = ?",
                    (selected[pid]["discovery_category"], pid),
                )
    store.commit()
    store.close()

    # Save screened NeurIPS 2026 pool
    out_file = RESULTS_DIR / "neurips_2026_screened.jsonl"
    write_jsonl(out_file, selected.values())

    append_jsonl(
        RESEARCH_DIR / "DISCOVERY_LOG.jsonl",
        [
            {
                "timestamp": now_iso,
                "phase": "phase_2_neurips_2026_bulk_and_screen",
                "source": "neurips_2026_official_json",
                "dedup_stats": dedup_stats,
                "shortlisted_count": len(selected),
                "abstracts_fetched": fetched_count,
                "elapsed_sec": round(time.time() - t0, 2),
            }
        ],
    )
    print(f"Done in {time.time() - t0:.1f}s: {fetched_count}/{len(selected)} NeurIPS 2026 abstracts fetched and persisted.")


if __name__ == "__main__":
    main()
