"""Reproducible Phase 4 acquisition script: Cross-domain, historical foundational, arXiv 2026 preprints, and bounded citation expansion."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from research_radar.models import PaperEvent, PaperRecord
from research_radar.normalization import deduplicate_papers, normalize_title, precision_interval_end
from research_radar.sources.arxiv import fetch_arxiv_by_ids, search_arxiv
from research_radar.sources.openalex import fetch_openalex_citations, search_openalex_works
from research_radar.storage import RadarStore, append_jsonl, write_jsonl


DB_PATH = Path("data/indexes/research_radar.sqlite")
RESULTS_DIR = Path("results/RADAR-001")
RESEARCH_DIR = Path("research")

# Known high-value 2026 arXiv IDs discovered during Phase 0-3
TARGET_ARXIV_IDS = [
    "2606.29657",  # Bengio et al. (LawZero): Safety from Honesty in a Disinterested AI Predictor
    "2605.27904",  # Tang, Williams et al. (ServiceNow): Dr-CiK
    "2609.10630",  # Bengio et al.: AI Safety: Not Optional, Not Later
    "2610.41713",  # EvoRobust @ NeurIPS 2026: Simple Features Beat Most AI Control Monitors
    "2610.31237",  # TAE @ NeurIPS 2026: Can We Trust Evaluations of AI Weather Forecasts for Extremes?
    "2612.14449",  # E-Values @ NeurIPS 2026: Robust Monitoring of Changes in Sequential Bayesian Experimental Design with E-Values
    "2610.01980",  # MLxOR @ NeurIPS 2026: The Curvature of Regret in Contextual Linear Optimization
    "2610.04693",  # EvoRobust @ NeurIPS 2026: Penumbra: Sample-Efficient Adversarial Search for Regulatory Obligations
    "2610.34617",  # E-Values @ NeurIPS 2026: Valid Early Detection of Memorization in Diffusion Models
    "2510.08867",  # Sahu, Pal et al.: ReviewerToo
]

# Targeted arXiv searches for recent 2025-2026 preprints (including workshop papers & LawZero/EPISTEMIC themes)
ARXIV_QUERIES = [
    ('ti:"PyINE" OR (au:"Bengio" AND ti:"consistency") OR ti:"Probabilistic Calibration Is a Trainable Capability"', "direct_safety_and_predictive", 8),
    ('ti:"Minimum Detectable Improvement" OR ti:"Ranking Under Biased Missingness" OR ti:"Hindsight Is 20/20"', "workshops_and_emerging", 8),
    ('ti:"Simple Features" AND (ti:"Monitor" OR ti:"Uncertainty" OR ti:"Calibration")', "contradictory_and_foundational", 6),
    ('(ti:"Decision-Focused Learning" OR ti:"Predict-Then-Optimize") AND (ti:"misspecification" OR ti:"regret" OR ti:"calibration")', "cross_domain_transfer", 8),
    ('(ti:"correlated" AND ti:"judge") OR (ti:"noisy" AND ti:"judge" AND ti:"evaluation")', "adjacent_ml_methodologies", 8),
    ('ti:"shadow evaluation" OR (au:"Narayanan" AND ti:"research agent") OR ti:"Information-Geometric Blind Spots"', "contradictory_and_foundational", 6),
]

# OpenAlex queries spanning historical foundations, cross-domain transfer, contradictions, and collaborator programs
OPENALEX_QUERIES = [
    # Medical diagnostics / biostatistics: latent class with correlated diagnostic tests
    ("Maximum Likelihood Estimation of Observer Error-Rates Using the EM Algorithm Dawid Skene", "cross_domain_transfer", "Biostatistics & Medical Diagnostics", 3),
    ("Random effects models in latent class analysis for evaluating accuracy of diagnostic tests Qu Tan Kutner", "cross_domain_transfer", "Biostatistics & Medical Diagnostics", 4),
    ("Bayesian approaches to modeling the conditional dependence between multiple diagnostic tests Dendukuri Joseph", "cross_domain_transfer", "Biostatistics & Medical Diagnostics", 4),
    ("Reliable Decision Support using Counterfactual Models Schulam Saria", "cross_domain_transfer", "Clinical AI & Counterfactuals", 4),
    # Statistics: Prediction-Powered Inference, Active Inference, E-values, Conformal Risk Control
    ("Prediction-Powered Inference Angelopoulos Bates Fannjiang Jordan Zrnic", "adjacent_ml_methodologies", "Statistics & Semi-Supervised Inference", 4),
    ("Active Statistical Inference Zrnic Candes", "adjacent_ml_methodologies", "Statistics & Active Measurement", 4),
    ("Game-Theoretic Statistics and Safe Anytime-Valid Inference Ramdas Grunwald Vovk Shafer", "cross_domain_transfer", "Sequential Statistics & E-Values", 4),
    ("Safe Testing Grunwald de Heide Koolen", "cross_domain_transfer", "Sequential Statistics & E-Values", 4),
    ("Conformal Risk Control Angelopoulos Bates Fisch Lei Schuster", "adjacent_ml_methodologies", "Distribution-Free Uncertainty & Risk", 4),
    # Operations Research: Predict-Then-Optimize vs Decision-Focused Learning & Confounding-Robust Policy
    ("Smart Predict then Optimize Elmachtoub Grigas", "cross_domain_transfer", "Operations Research & Decision-Focused ML", 4),
    ("Decision-Focused Learning Foundations State of the Art Benchmark Mandi Kotary Berden", "cross_domain_transfer", "Operations Research & Decision-Focused ML", 4),
    ("Confounding-Robust Policy Improvement Kallus Zhou", "cross_domain_transfer", "Econometrics & Causal Policy", 4),
    # Econometrics & Endogenous Experience: Selective Labels, Performative Prediction, Partial Identification
    ("The Selective Labels Problem Evaluating Algorithmic Predictions in the Presence of Unobservables Lakkaraju Kleinberg", "cross_domain_transfer", "Econometrics & Selective Labels", 4),
    ("Performative Prediction Perdomo Zrnic Mendler-Dunner Hardt", "adjacent_ml_methodologies", "Endogenous Learning & Performative Prediction", 4),
    ("Nonparametric Bounds on Treatment Effects Manski", "contradictory_and_foundational", "Econometrics & Partial Identification", 4),
    # AI Evaluation Science & Collaborator Watchlist
    ("Larger and more instructable language models become less reliable Zhou Schellaert Hernandez-Orallo", "contradictory_and_foundational", "AI Evaluation & Measurement Science", 4),
    ("Active Testing Sample-Efficient Model Evaluation Kossen Farquhar Gal Rainforth", "adjacent_ml_methodologies", "Active Evaluation & Measurement", 4),
    ("Context is Key A Benchmark for Forecasting with Essential Textual Information Williams", "workshops_and_emerging", "Forecasting & Research Agents", 4),
    ("Performative Prediction Gauthier Gidel", "adjacent_ml_methodologies", "Performative Optimization & Games", 5),
    ("Sanmi Koyejo calibration evaluation measurement trustworthy", "adjacent_ml_methodologies", "Trustworthy ML & Measurement", 5),
    # Contradictions & Theoretical Limits
    ("Quantifying Aleatoric and Epistemic Uncertainty in Machine Learning Are Conditional Entropy and Mutual Information Appropriate Measures Wimmer", "contradictory_and_foundational", "Uncertainty Theory & Foundations", 4),
    ("Can You Trust Your Model's Uncertainty Evaluating Predictive Uncertainty Under Dataset Shift Ovadia Snoek", "contradictory_and_foundational", "Predictive Uncertainty & Calibration", 4),
    ("Active Learning for Deep Neural Networks Failure Cold Start Karamcheti", "contradictory_and_foundational", "Active Learning Critique", 4),
    ("Reward Hacking Goodhart Law Skalse Howe Krasheninnikov Krueger", "direct_safety_and_predictive", "AI Safety & Goodhart Dynamics", 4),
    # Robotics, Control Barrier Functions, Rare-Event Simulation, Probabilistic Circuits
    ("Control Barrier Functions Theory and Applications Ames Coogan Egerstedt", "cross_domain_transfer", "Control Theory & Safe Robotics", 4),
    ("Probabilistic Circuits A Unifying Framework for Tractable Probabilistic Models Choi Vergari Van den Broeck", "adjacent_ml_methodologies", "Probabilistic Models & Composition", 4),
    ("Importance Sampling Rare Event Simulation Multilevel Monte Carlo Safety", "cross_domain_transfer", "Rare-Event Simulation & Operations Research", 5),
    ("FlyingSquid Fast and Easy Weak Supervision with Ising Models Fu Chen Sala Re", "adjacent_ml_methodologies", "Weak Supervision & Latent Models", 4),
]

CITATION_SEEDS_TITLES = [
    "Prediction-Powered Inference",
    "The Selective Labels Problem",
    "Smart \"Predict, then Optimize\"",
    "Performative Prediction",
]


def main() -> None:
    t0 = time.time()
    session = requests.Session()
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    all_records: list[dict] = []

    # 1. Exact arXiv ID batch
    print("Fetching targeted 2026 arXiv preprints...")
    try:
        ax_batch = fetch_arxiv_by_ids(TARGET_ARXIV_IDS, session=session)
        for r in ax_batch:
            aid = r.get("arxiv_id", "")
            if aid in ("2606.29657", "2609.10630"):
                r["discovery_category"] = "direct_safety_and_predictive"
            elif aid in ("2610.41713",):
                r["discovery_category"] = "contradictory_and_foundational"
            elif aid in ("2612.14449", "2610.01980", "2610.31237", "2610.34617"):
                r["discovery_category"] = "cross_domain_transfer"
            else:
                r["discovery_category"] = "workshops_and_emerging"
        all_records.extend(ax_batch)
        print(f"  Batch arXiv fetched: {len(ax_batch)}")
    except Exception as e:
        print(f"  Batch arXiv error: {e}")

    # 2. Targeted arXiv queries
    for q, cat, limit in ARXIV_QUERIES:
        try:
            res = search_arxiv(q, max_results=limit, session=session)
            for r in res:
                r["discovery_category"] = cat
            all_records.extend(res)
            print(f"  arXiv query [{cat}]: {len(res)} results")
            time.sleep(1.2)
        except Exception as e:
            print(f"  arXiv query error ({q[:40]}): {e}")

    # 3. OpenAlex cross-domain & foundational queries
    print("Querying OpenAlex across 28 cross-domain, historical, and contradictory topics...")
    seed_oa_ids: list[tuple[str, str]] = []
    for q, cat, dom, limit in OPENALEX_QUERIES:
        try:
            res = search_openalex_works(q, per_page=limit, session=session)
            for idx, r in enumerate(res):
                r["discovery_category"] = cat
                if not r.get("domain"):
                    r["domain"] = dom
                else:
                    r["domain"] = f"{dom} ({r['domain']})"
                if idx == 0 and r.get("openalex_id"):
                    # Keep key seeds for bounded citation expansion
                    for st in CITATION_SEEDS_TITLES:
                        if st.lower().replace('"', '') in r["title"].lower().replace('"', ''):
                            seed_oa_ids.append((r["paper_id"], r["openalex_id"]))
            all_records.extend(res)
            time.sleep(0.2)
        except Exception as e:
            print(f"  OpenAlex error ({q[:35]}): {e}")

    # 4. Bounded citation expansion (top 5 citing papers per seed, 2024-2026)
    verified_citation_edges: list[tuple[str, str, str]] = []
    seen_seeds = set()
    for seed_pid, seed_oaid in seed_oa_ids:
        if seed_oaid in seen_seeds:
            continue
        seen_seeds.add(seed_oaid)
        try:
            citing = fetch_openalex_citations(seed_oaid, per_page=6, session=session)
            for c in citing:
                c["discovery_category"] = "cross_domain_transfer"
                all_records.append(c)
                verified_citation_edges.append((c["paper_id"], seed_pid, f"Verified OpenAlex citation of {seed_oaid}"))
            print(f"  Citation expansion for {seed_oaid}: {len(citing)} citing papers")
            time.sleep(0.2)
        except Exception as e:
            print(f"  Citation expansion error ({seed_oaid}): {e}")

    unique_records, dedup_stats = deduplicate_papers(all_records)
    print(f"Phase 4 dedup stats: {dedup_stats}")

    store = RadarStore(DB_PATH)
    for rec in unique_records:
        p = PaperRecord(
            paper_id=rec["paper_id"],
            title=rec["title"],
            authors=rec.get("authors", []),
            affiliations=rec.get("affiliations", []),
            year=rec.get("year"),
            venue=rec.get("venue", ""),
            track=rec.get("track", ""),
            decision=rec.get("decision", ""),
            domain=rec.get("domain", ""),
            discovery_category=rec.get("discovery_category", "cross_domain_transfer"),
            abstract=rec.get("abstract", ""),
            doi=rec.get("doi"),
            arxiv_id=rec.get("arxiv_id"),
            arxiv_version=rec.get("arxiv_version"),
            openreview_id=rec.get("openreview_id"),
            openalex_id=rec.get("openalex_id"),
            paper_url=rec.get("paper_url", ""),
            code_url=rec.get("code_url", ""),
            dataset_url=rec.get("dataset_url", ""),
            discovery_source=rec.get("discovery_source", ""),
            acquired_at=rec.get("acquired_at", now_iso),
            evidence_level=rec.get("evidence_level", "abstract_inspected" if rec.get("abstract") else "title_and_metadata_only"),
            citation_count=rec.get("citation_count"),
            keywords=rec.get("keywords", []),
            raw_metadata=rec.get("raw_metadata", {}),
        )
        store.upsert_paper(p, normalize_title(p.title))
        # Record timestamped publication event using Williams precision-interval contract
        pub_date = (rec.get("raw_metadata") or {}).get("published") or (rec.get("raw_metadata") or {}).get("publication_date") or ""
        if len(pub_date) >= 10:
            ts = pub_date[:10]
            prec = "day"
        elif rec.get("year"):
            ts = str(rec["year"])
            prec = "year"
        else:
            ts = ""
            prec = "year"
        if ts:
            store.add_event(
                PaperEvent(
                    event_id=f"ev_pub_{p.paper_id}",
                    paper_id=p.paper_id,
                    event_type="publication",
                    event_timestamp=ts,
                    timestamp_precision=prec,
                    event_timestamp_end=precision_interval_end(ts, prec),
                    observed_at=now_iso,
                    source_id=p.discovery_source.split(";")[0] if p.discovery_source else "openalex_api",
                    details={"venue": p.venue, "arxiv_version": p.arxiv_version},
                )
            )

    for src_pid, tgt_pid, expl in verified_citation_edges:
        store.upsert_edge(
            edge_id=f"edge_cite_{src_pid}_{tgt_pid}",
            source_node_id=src_pid,
            target_node_id=tgt_pid,
            relation_type="cites",
            provenance="verified_citation",
            explanation=expl,
            evidence_level="title_and_metadata_only",
        )

    store.commit()
    stats = store.stats()
    store.close()

    write_jsonl(RESULTS_DIR / "phase4_cross_domain_historical.jsonl", unique_records)
    append_jsonl(
        RESEARCH_DIR / "DISCOVERY_LOG.jsonl",
        [
            {
                "timestamp": now_iso,
                "phase": "phase_4_historical_cross_domain_and_citations",
                "dedup_stats": dedup_stats,
                "verified_citation_edges_added": len(verified_citation_edges),
                "database_totals": stats,
                "elapsed_sec": round(time.time() - t0, 2),
            }
        ],
    )
    print(f"Done in {time.time() - t0:.1f}s. DB stats: {stats}")


if __name__ == "__main__":
    main()
