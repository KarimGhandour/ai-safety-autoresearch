"""Fetch verified historical foundational, cross-domain, collaborator, and contradictory papers via arXiv & Crossref."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from research_radar.models import PaperEvent, PaperRecord
from research_radar.normalization import canonical_paper_id, deduplicate_papers, extract_doi, normalize_title, precision_interval_end
from research_radar.sources.arxiv import fetch_arxiv_by_ids, search_arxiv
from research_radar.storage import RadarStore, append_jsonl, write_jsonl


DB_PATH = Path("data/indexes/research_radar.sqlite")
RESULTS_DIR = Path("results/RADAR-001")
RESEARCH_DIR = Path("research")

# Verified arXiv IDs of foundational, cross-domain, and contradictory papers
FOUNDATIONAL_ARXIV_IDS = [
    # Semi-supervised inference & active measurement (Theme B)
    ("2301.09633", "adjacent_ml_methodologies", "Statistics & Semi-Supervised Inference"),        # Angelopoulos et al., Science 2023: Prediction-Powered Inference
    ("2403.03208", "adjacent_ml_methodologies", "Statistics & Active Measurement"),              # Zrnic & Candès, PNAS 2024: Active Statistical Inference
    ("2102.11127", "adjacent_ml_methodologies", "Active Evaluation & Measurement"),              # Kossen et al., ICML 2021: Active Testing
    # Distribution-free risk & anytime-valid e-values (Themes E, G)
    ("2208.02814", "adjacent_ml_methodologies", "Distribution-Free Risk Control"),               # Angelopoulos et al., ICLR 2024: Conformal Risk Control
    ("2210.01948", "cross_domain_transfer", "Sequential Statistics & E-Values"),                 # Ramdas, Grünwald, Vovk, Shafer, Stat. Sci. 2023: Game-Theoretic Statistics & SAVI
    ("1906.07801", "cross_domain_transfer", "Sequential Statistics & E-Values"),                 # Grünwald, de Heide, Koolen, JRSS-B 2024: Safe Testing
    # Operations Research: Predict-then-Optimize vs Decision-Focused Learning (Theme D)
    ("1710.08005", "cross_domain_transfer", "Operations Research & Predict-then-Optimize"),      # Elmachtoub & Grigas, Mgmt Sci 2022: Smart Predict, then Optimize
    ("2307.13565", "cross_domain_transfer", "Operations Research & Decision-Focused Learning"),  # Mandi et al., JAIR 2024: Decision-Focused Learning
    # Endogenous experience, performative prediction, confounding-robust policy (Themes F, G)
    ("2002.06673", "adjacent_ml_methodologies", "Endogenous Learning & Performative Prediction"),# Perdomo et al., ICML 2020: Performative Prediction
    ("1805.08593", "cross_domain_transfer", "Econometrics & Causal Policy"),                     # Kallus & Zhou, Mgmt Sci 2021: Confounding-Robust Policy Improvement
    ("1703.00523", "cross_domain_transfer", "Clinical AI & Counterfactual Decision Support"),    # Schulam & Saria, NeurIPS 2017: Reliable Decision Support using Counterfactual Models
    # Weak supervision & correlated noisy measurements (Theme A)
    ("2002.11955", "adjacent_ml_methodologies", "Weak Supervision & Latent Models"),             # Fu et al., ICML 2020: FlyingSquid
    # Contradictions & theoretical limits (Themes C, E, F)
    ("2306.09318", "contradictory_and_foundational", "Uncertainty Theory Critique"),             # Wimmer et al., UAI 2023: Are Conditional Entropy and MI Appropriate?
    ("1906.02530", "contradictory_and_foundational", "Predictive Uncertainty under Shift"),      # Ovadia et al., NeurIPS 2019: Can You Trust Your Model's Uncertainty?
    ("2209.13085", "direct_safety_and_predictive", "AI Safety & Goodhart Dynamics"),             # Skalse et al., NeurIPS 2022: Defining and Characterizing Reward Hacking
    ("2106.08359", "contradictory_and_foundational", "Active Learning Critique"),                # Karamcheti et al., ACL 2021: Mind Your Outliers! Investigating Negative Impact of Active Learning
    # Safe robotics control & compositional probabilistic inference (Themes C, E)
    ("1903.11199", "cross_domain_transfer", "Control Theory & Safe Robotics"),                   # Ames et al., ECC 2019: Control Barrier Functions
    ("2006.10862", "adjacent_ml_methodologies", "Probabilistic Circuits & Composition"),         # Choi, Vergari, Van den Broeck, 2020: Probabilistic Circuits
    # Collaborator & Scientist AI 2025-2026 ecosystem
    ("2502.15657", "direct_safety_and_predictive", "Scientist AI & Predictive Safety"),          # Bengio et al. (2025): Superintelligent Agents Pose Catastrophic Risks: Can Scientist AI Offer a Safer Path?
    ("2410.18959", "workshops_and_emerging", "Context-Aided Forecasting"),                       # Williams et al., ICML 2025: Context is Key (CiK)
]

# Additional targeted arXiv searches (LawZero 2026 calibration/PCP, Selective Labels, Hernández-Orallo, Gidel, Koyejo, Medical latent class)
EXTRA_ARXIV_QUERIES = [
    ('ti:"Probabilistic Calibration Is a Trainable Capability" OR (au:"Bengio" AND ti:"Self-Consistency")', "direct_safety_and_predictive", "Scientist AI & Calibration", 6),
    ('ti:"Selective Labels" AND (ti:"Evaluat" OR ti:"Audit" OR ti:"Confound" OR ti:"Bias")', "cross_domain_transfer", "Econometrics & Selective Labels", 6),
    ('au:"Gidel" AND (ti:"Performative" OR ti:"Safety" OR ti:"Game")', "adjacent_ml_methodologies", "Performative Games & Optimization (Gidel)", 5),
    ('au:"Koyejo" AND (ti:"Evaluation" OR ti:"Calibrat" OR ti:"Uncertaint" OR ti:"Judge")', "adjacent_ml_methodologies", "Trustworthy Evaluation (Koyejo)", 5),
    ('au:"Hernandez-Orallo" AND (ti:"Reliab" OR ti:"Evaluat" OR ti:"Forecast" OR ti:"Predict")', "contradictory_and_foundational", "AI Measurement Science (Hernández-Orallo)", 5),
    ('ti:"latent class" AND (ti:"diagnostic" OR ti:"correlated" OR ti:"gold standard")', "cross_domain_transfer", "Biostatistics & Diagnostic Measurement", 5),
    ('ti:"Shadow Evaluation" OR (ti:"Autonomous" AND ti:"Research" AND ti:"Failure")', "contradictory_and_foundational", "AI Research Agent Evaluation", 5),
]

# Classic non-arXiv DOIs to verify cleanly via Crossref REST API (Biostatistics & Econometrics foundations)
CROSSREF_DOIS = [
    ("10.2307/2346806", "cross_domain_transfer", "Biostatistics & Latent Measurement"),          # Dawid & Skene (1979), JRSS-C
    ("10.2307/2533043", "cross_domain_transfer", "Biostatistics & Correlated Diagnostics"),      # Qu, Tan & Kutner (1996), Biometrics: Random Effects Models in Latent Class Analysis
    ("10.1111/j.0006-341x.2001.00158.x", "cross_domain_transfer", "Biostatistics & Correlated Diagnostics"),  # Dendukuri & Joseph (2001), Biometrics: Bayesian Conditional Dependence
    ("10.1145/3097983.3098066", "cross_domain_transfer", "Econometrics & Selective Labels"),     # Lakkaraju, Kleinberg, Leskovec, Ludwig, Mullainathan (KDD 2017)
    ("10.1038/s41586-024-07930-y", "contradictory_and_foundational", "AI Evaluation Science"),   # Zhou, Schellaert, ..., Hernández-Orallo (Nature 2024)
    ("10.2307/2006601", "contradictory_and_foundational", "Econometrics & Partial Identification"),  # Manski (1990), AER: Nonparametric Bounds on Treatment Effects
]


def fetch_crossref_doi(doi: str, cat: str, dom: str, session: requests.Session) -> dict | None:
    url = f"https://api.crossref.org/works/{doi}"
    r = session.get(url, headers={"User-Agent": "ResearchRadar/0.1 (mailto:research-radar@example.org)"}, timeout=15)
    if r.status_code != 200:
        print(f"  Crossref {doi} -> HTTP {r.status_code}")
        return None
    m = r.json().get("message", {})
    title = (m.get("title") or [""])[0]
    if not title:
        return None
    authors = [f"{a.get('given','')} {a.get('family','')}".strip() for a in (m.get("author") or []) if a.get("family")]
    year = None
    for fld in ("published-print", "published-online", "issued", "created"):
        parts = (m.get(fld) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = int(parts[0][0])
            break
    venue = (m.get("container-title") or [""])[0]
    clean_doi = extract_doi(doi)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "paper_id": canonical_paper_id(title=title, doi=clean_doi, first_author=authors[0] if authors else "", year=year),
        "title": title,
        "authors": authors,
        "affiliations": [],
        "year": year,
        "venue": venue,
        "track": m.get("type", ""),
        "decision": "Published",
        "domain": dom,
        "discovery_category": cat,
        "abstract": (m.get("abstract") or "").replace("<jats:p>", "").replace("</jats:p>", "").strip(),
        "doi": clean_doi,
        "paper_url": m.get("URL") or f"https://doi.org/{clean_doi}",
        "code_url": "",
        "dataset_url": "",
        "discovery_source": "crossref_api",
        "acquired_at": now_iso,
        "evidence_level": "abstract_inspected" if m.get("abstract") else "title_and_metadata_only",
        "citation_count": m.get("is-referenced-by-count"),
        "keywords": [],
        "raw_metadata": {"publisher": m.get("publisher", "")},
    }


def main() -> None:
    session = requests.Session()
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    records: list[dict] = []

    # 1. Batch fetch foundational arXiv IDs
    meta_map = {aid: (cat, dom) for aid, cat, dom in FOUNDATIONAL_ARXIV_IDS}
    ax_batch = fetch_arxiv_by_ids([aid for aid, _, _ in FOUNDATIONAL_ARXIV_IDS], session=session)
    for r in ax_batch:
        cat, dom = meta_map.get(r["arxiv_id"], ("cross_domain_transfer", r.get("domain", "")))
        r["discovery_category"] = cat
        r["domain"] = dom
    records.extend(ax_batch)
    print(f"Foundational arXiv batch fetched: {len(ax_batch)}/{len(FOUNDATIONAL_ARXIV_IDS)}")

    # 2. Extra targeted arXiv queries
    for q, cat, dom, limit in EXTRA_ARXIV_QUERIES:
        try:
            res = search_arxiv(q, max_results=limit, session=session)
            for r in res:
                r["discovery_category"] = cat
                r["domain"] = dom
            records.extend(res)
            print(f"  arXiv [{dom}]: {len(res)}")
            time.sleep(1.5)
        except Exception as e:
            print(f"  arXiv err [{dom}]: {e}")

    # 3. Crossref DOI verification for classic non-arXiv biostatistics/econometrics/Nature works
    for doi, cat, dom in CROSSREF_DOIS:
        try:
            rec = fetch_crossref_doi(doi, cat, dom, session)
            if rec:
                records.append(rec)
                print(f"  Crossref OK: {rec['title'][:65]} ({rec['year']}, cites={rec['citation_count']})")
            time.sleep(0.3)
        except Exception as e:
            print(f"  Crossref err {doi}: {e}")

    unique, dedup_stats = deduplicate_papers(records)
    print(f"Foundational+Cross-domain dedup: {dedup_stats}")

    store = RadarStore(DB_PATH)
    for rec in unique:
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
        pub_date = (rec.get("raw_metadata") or {}).get("published") or ""
        if len(pub_date) >= 10:
            ts, prec = pub_date[:10], "day"
        elif rec.get("year"):
            ts, prec = str(rec["year"]), "year"
        else:
            ts, prec = "", "year"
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
                    source_id=p.discovery_source.split(";")[0] or "arxiv_api",
                    details={"venue": p.venue},
                )
            )
    store.commit()
    stats = store.stats()
    store.close()

    write_jsonl(RESULTS_DIR / "phase4_foundational_verified.jsonl", unique)
    append_jsonl(
        RESEARCH_DIR / "DISCOVERY_LOG.jsonl",
        [
            {
                "timestamp": now_iso,
                "phase": "phase_4b_foundational_arxiv_and_crossref",
                "dedup_stats": dedup_stats,
                "database_totals": stats,
            }
        ],
    )
    print("Updated DB stats:", stats)


if __name__ == "__main__":
    main()
