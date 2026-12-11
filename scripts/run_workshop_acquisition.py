"""Reproducible Phase 3 workshop acquisition script for NeurIPS 2026 workshops."""

from __future__ import annotations

import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import requests

from research_radar.models import PaperEvent, PaperRecord, WorkshopRecord
from research_radar.normalization import canonical_paper_id, extract_openreview_id, normalize_title, precision_interval_end
from research_radar.storage import RadarStore, append_jsonl, write_jsonl


DB_PATH = Path("data/indexes/research_radar.sqlite")
RESULTS_DIR = Path("results/RADAR-001")
RESEARCH_DIR = Path("research")


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def fetch_html(url: str) -> str:
    r = requests.get(url, headers={"User-Agent": "ResearchRadar/0.1"}, timeout=20)
    r.raise_for_status()
    return r.text


def parse_aiwild_papers() -> list[dict]:
    """Parse all 171 accepted papers from AIWILD @ NeurIPS 2026 (Hall 5, Dec 11)."""
    text = fetch_html("https://agentwild-workshop.github.io/neurips2026/")
    # Papers appear in two poster session lists with title text and OpenReview links
    papers: list[dict] = []
    # Match poster items in HTML
    items = re.findall(r"<li[^>]*class=\"[^\"]*poster[^\"]*\"[^>]*>(.*?)</li>", text, re.S | re.I)
    if not items:
        # Fallback: extract titles from poster cards/table rows or list items inside posters section
        psec_idx = text.lower().find("poster session 1")
        if psec_idx > 0:
            sub = text[psec_idx : text.lower().find("invited speakers", psec_idx)]
            # Look for structured elements with title
            for m in re.finditer(r'<(?:div|li|span|td|p|a)[^>]*class="[^"]*(?:poster-title|paper-title|title)[^"]*"[^>]*>(.*?)</(?:div|li|span|td|p|a)>', sub, re.S | re.I):
                t = _clean(m.group(1))
                if len(t) > 12:
                    papers.append({"title": t, "url": "https://agentwild-workshop.github.io/neurips2026/#posters"})
            if not papers:
                # Extract <li> or <details> or <summary> blocks
                for m in re.finditer(r"<(?:summary|li)[^>]*>(.*?)</(?:summary|li)>", sub, re.S | re.I):
                    t = _clean(m.group(1))
                    if 15 < len(t) < 220 and not t.lower().startswith(("poster session", "hall 5", "browse session")):
                        papers.append({"title": t, "url": "https://agentwild-workshop.github.io/neurips2026/#posters"})
    else:
        for block in items:
            t = _clean(block)
            or_m = re.search(r"https?://openreview\.net/forum\?id=[A-Za-z0-9_-]+", block)
            if len(t) > 12:
                papers.append({"title": t, "url": or_m.group(0) if or_m else "https://agentwild-workshop.github.io/neurips2026/#posters"})
    # Deduplicate by normalized title
    seen = set()
    uniq = []
    for p in papers:
        nt = normalize_title(p["title"])
        if nt and nt not in seen:
            seen.add(nt)
            uniq.append(p)
    return uniq


def parse_tae_papers() -> list[dict]:
    """Parse accepted papers from TAE @ NeurIPS 2026 (Can We Trust AI Evaluation?)."""
    text = fetch_html("https://tai-eval.github.io/papers/")
    papers: list[dict] = []
    # Find blocks with OpenReview forum links and preceding/enclosed titles
    for m in re.finditer(r'<a[^>]*href="(https?://openreview\.net/forum\?id=[A-Za-z0-9_-]+)"[^>]*>(.*?)</a>', text, re.S | re.I):
        url, label = m.group(1), _clean(m.group(2))
        if len(label) > 15 and label.lower() not in ("openreview", "pdf", "paper", "link"):
            papers.append({"title": label, "url": url})
    if not papers:
        # Try extracting <tr> or <li> containing openreview links
        for m in re.finditer(r"<(?:tr|li|div)[^>]*>(.*?openreview\.net/forum\?id=[A-Za-z0-9_-]+.*?)</(?:tr|li|div)>", text, re.S | re.I):
            blk = m.group(1)
            url_m = re.search(r"https?://openreview\.net/forum\?id=[A-Za-z0-9_-]+", blk)
            # Get bold/strong/h3/h4 title if present
            tm = re.search(r"<(?:strong|b|h3|h4|h5)[^>]*>(.*?)</(?:strong|b|h3|h4|h5)>", blk, re.S | re.I)
            t = _clean(tm.group(1)) if tm else _clean(blk)[:180]
            if url_m and len(t) > 12:
                papers.append({"title": t, "url": url_m.group(0)})
    seen = set()
    uniq = []
    for p in papers:
        nt = normalize_title(p["title"])
        if nt and nt not in seen:
            seen.add(nt)
            uniq.append(p)
    return uniq


def parse_fmts_papers() -> list[dict]:
    """Parse accepted papers (9 orals + 144 posters) from FMTS @ NeurIPS 2026."""
    text = fetch_html("https://fmts-workshop.github.io/papers.html")
    papers: list[dict] = []
    for m in re.finditer(r'<li[^>]*class="[^"]*paper[^"]*"[^>]*>(.*?)</li>', text, re.S | re.I):
        blk = m.group(1)
        tm = re.search(r'<a[^>]*class="paper-title"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', blk, re.S | re.I)
        am = re.search(r'<span[^>]*class="paper-authors"[^>]*>(.*?)</span>', blk, re.S | re.I)
        if tm:
            url, t = tm.group(1), _clean(tm.group(2))
            authors = [a.strip() for a in _clean(am.group(1)).split(",") if a.strip()] if am else []
            if len(t) > 10:
                papers.append({"title": t, "authors": authors, "url": url})
    seen = set()
    uniq = []
    for p in papers:
        nt = normalize_title(p["title"])
        if nt and nt not in seen:
            seen.add(nt)
            uniq.append(p)
    return uniq


def parse_evalues_papers() -> list[dict]:
    """Parse posters from E-Values: From Statistics to ML @ NeurIPS 2026."""
    text = fetch_html("https://e-values-workshop.github.io/posters.html")
    papers: list[dict] = []
    for m in re.finditer(r'<tr[^>]*data-poster-id="[^"]+"[^>]*>.*?<td[^>]*>(.*?)</td>', text, re.S | re.I):
        t = _clean(m.group(1))
        if len(t) > 10:
            papers.append({"title": t, "authors": [], "url": "https://e-values-workshop.github.io/posters.html"})
    return papers


def parse_mlxor_papers() -> list[dict]:
    """Parse accepted papers from Second Workshop on MLxOR @ NeurIPS 2026."""
    text = fetch_html("https://mlxor-2026.github.io/papers/")
    papers: list[dict] = []
    for m in re.finditer(r"<article[^>]*>(.*?)</article>", text, re.S | re.I):
        blk = m.group(1)
        tm = re.search(r'<a[^>]*href="(https?://openreview\.net/forum\?id=[A-Za-z0-9_-]+)"[^>]*>(.*?)</a>', blk, re.S | re.I)
        pm = re.search(r"<p[^>]*>(.*?)</p>", blk, re.S | re.I)
        if tm:
            url, t = tm.group(1), _clean(tm.group(2))
            authors = [a.strip() for a in _clean(pm.group(1)).split(",") if a.strip()] if pm else []
            if len(t) > 10:
                papers.append({"title": t, "authors": authors, "url": url})
    seen = set()
    uniq = []
    for p in papers:
        nt = normalize_title(p["title"])
        if nt and nt not in seen:
            seen.add(nt)
            uniq.append(p)
    return uniq


def main() -> None:
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    store = RadarStore(DB_PATH)

    aiwild_list = parse_aiwild_papers()
    tae_list = parse_tae_papers()
    fmts_list = parse_fmts_papers()
    evalues_list = parse_evalues_papers()
    mlxor_list = parse_mlxor_papers()
    print(
        f"Parsed workshop lists: AIWILD={len(aiwild_list)}, TAE={len(tae_list)}, "
        f"FMTS={len(fmts_list)}, EValues={len(evalues_list)}, MLxOR={len(mlxor_list)}"
    )

    workshops = [
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-AIWILD",
            name="The Third Workshop on Agents in the Wild: Safety, Security, and Beyond (AIWILD @ NeurIPS 2026)",
            conference="NeurIPS",
            year=2026,
            location="Sydney (Hall 5, ICC Sydney)",
            date="2026-12-11",
            neurips_url="https://neurips.cc/virtual/2026/workshop/137500",
            website_url="https://agentwild-workshop.github.io/neurips2026/",
            openreview_url="https://openreview.net/group?id=NeurIPS.cc/2026/Workshop/AIWILD",
            organizers=["Chenguang Wang", "Wei Wang", "Yuan (Emily) Xue", "Nicholas Crispino", "Tianneng Shi", "Vincent Siu", "Zhe Ye"],
            invited_speakers=[
                "Yoshua Bengio (Université de Montréal, LawZero & Mila) — 'Non-Agentic Honest Predictors as a Building Block for Safe Agents' (2:15–2:45 PM AEDT)",
                "Dawn Song (UC Berkeley / RDI) — 'Towards Building Safe and Secure Agentic AI'",
                "Zifan (Sail) Wang (Meta Superintelligence Labs) — 'Measuring and Reducing Loss of Control Risks'",
                "Jiawei Han (UIUC)",
                "Qingyun Wu (AG2)",
                "Udari Madhushani Sehwag (Scale)",
                "Dadi Atar (ALICE)",
                "Daniel Shaar (Modal)",
            ],
            scientific_scope="Safety, security, oversight, runtime verification, latent monitoring, abstention, and world-modeling for deployed autonomous agents operating in open-ended environments.",
            archival_status="non-archival (public on OpenReview after Dec 4, 2026)",
            accepted_paper_count=171,
            related_historical_editions=["AIWILD @ ICLR 2026 (237 submissions)", "AIWILD @ ICML 2026 (327 submissions)", "4th AIWILD confirmed at ICLR 2027 (San Francisco)"],
            emerging_questions=[
                "Do pooled monitor accuracy metrics conceal reasoning-dependent or rare-shortcut failures?",
                "Can agents learn to evade latent activation monitors from prior feedback alone?",
                "Does swap-consistency or hypothetical evaluation certify consequential runtime oversight?",
                "How does intervention history alter subsequent sabotage and abstention policies?",
            ],
            relevance_to_icml2027_and_epistemic="PRIMARY WORKSHOP MATCH FOR PI'S DEC 11 ATTENDANCE (with EvoRobust & BiAlign): Yoshua Bengio's 2:15 PM invited talk directly presented Scientist AI non-agentic honest predictors, flanked by 171 AI safety posters in Hall 5 that do not appear in Jay Alammar's main-track map.",
            status="confirmed",
            access_limitations="All 171 titles publicly listed on workshop site; OpenReview API v2 returns HTTP 403 from VM so abstracts require arXiv/browser lookup.",
        ),
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-EVOROBUST",
            name="Self-Evolving Diversity-Driven Search for Robust AI Systems (EvoRobust @ NeurIPS 2026)",
            conference="NeurIPS",
            year=2026,
            location="Sydney (Room C4.2, ICC Sydney)",
            date="2026-12-11",
            neurips_url="https://neurips.cc/virtual/2026/workshop/137504",
            website_url="https://liuj-2023.github.io/EvoRobust-NeurIPS2026/",
            openreview_url="https://openreview.net/group?id=NeurIPS.cc/2026/Workshop/EvoRobust",
            organizers=["Jiao Liu", "Haofeng Wu", "Seyed Mohsen Moosavi-Dezfooli", "Chaoqi Chen", "Yonghong (Catherine) Huang", "Sergio Escalera", "Yew-Soon Ong"],
            invited_speakers=[
                "Yoshua Bengio (Mila / UdeM / LawZero) — Keynote: 'Scientist AI' (10:30–11:00 AM AEDT)",
                "Lora Aroyo (Google DeepMind)",
                "David Wagner (UC Berkeley) — 'Codify, Don't Classify — Robust AI for Cybersecurity'",
                "Hussein Abbass (UNSW Canberra)",
                "Frank Neumann (Adelaide University)",
                "Xin Yao (Lingnan University)",
                "Ismini Lourentzou (UIUC)",
            ],
            scientific_scope="Quality-diversity and self-evolving search for discovering unseen safety failure modes, multi-objective safety-utility trade-offs, and adaptive robustness evaluation.",
            archival_status="non-archival",
            accepted_paper_count=None,
            related_historical_editions=["Inaugural NeurIPS 2026 edition"],
            emerging_questions=[
                "How do simple engineered features compare against complex LLM/activation monitors for AI control (arXiv:2610.41713)?",
                "How to allocate costly robustness evaluations via certified spectral-risk decisions?",
                "How to search diverse long-tail failure spaces without overfitting to known red-team prompts?",
            ],
            relevance_to_icml2027_and_epistemic="CO-PRIMARY MATCH FOR PI'S DEC 11 ATTENDANCE: Yoshua Bengio delivered the morning 'Scientist AI' keynote in Room C4.2; includes high-impact negative result 'Simple Features Beat Most AI Control Monitors' (arXiv:2610.41713).",
            status="confirmed",
            access_limitations="Accepted paper list not published as flat HTML table on workshop page; individual accepted papers discovered via arXiv comments and lab announcements.",
        ),
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-BIALIGN",
            name="NeurIPS 2026 Workshop on Dynamic Alignment in Human-AI Coupled Systems (BiAlign)",
            conference="NeurIPS",
            year=2026,
            location="Sydney (Cockle Bay Room 1, ICC Sydney)",
            date="2026-12-11",
            neurips_url="https://neurips.cc/virtual/2026/workshop/137502",
            website_url="https://bialign.org/",
            openreview_url="https://openreview.net/forum?id=cAgKYrGfms",
            organizers=["Hua Shen", "Divy Thakkar", "Gordon Dai", "Vivek Myers", "Nick Haber", "Joan Bruna", "Dawn Song", "Yoshua Bengio"],
            invited_speakers=[
                "Aaron Roth (UPenn)", "Shayne Longpre (Anthropic)", "Verena Rieser (Google DeepMind)",
                "Grace Lam (OpenAI)", "Brian Tse (Concordia AI)", "Karl Berzins (FAR.AI)", "Herman Cappelen (HKU)",
                "Panel I: Yoshua Bengio, Hua Shen, Brian Tse, Paul Liang, Pavel Izmailov",
            ],
            scientific_scope="Alignment as an evolving property of bidirectionally coupled human-AI systems under endogenous feedback, non-stationary preferences, trust dynamics, and co-evolution.",
            archival_status="non-archival",
            accepted_paper_count=None,
            related_historical_editions=["BiAlign @ ICLR 2025", "BiAlign @ CHI 2025", "NeurIPS 2025 Bidirectional Alignment Tutorial", "CHI 2026"],
            emerging_questions=[
                "How do human trust, oversight compliance, and agent policies co-evolve under feedback loops?",
                "How should dynamic alignment be measured beyond single-turn static benchmarks?",
            ],
            relevance_to_icml2027_and_epistemic="THIRD DEC 11 BENGIO WORKSHOP (co-organizer & Panel I): Directly aligns with Theme G (Endogenous Experience & Performative Coupling). Strong candidate community for future ICML 2027 workshop editions.",
            status="confirmed",
            access_limitations="bialign.org is a JS SPA; accepted paper list requires client-side JS or OpenReview portal.",
        ),
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-FMTS",
            name="Foundation Models for Temporal Systems: From Forecasting to World Modeling (FMTS @ NeurIPS 2026)",
            conference="NeurIPS",
            year=2026,
            location="Sydney (Room C4.5, ICC Sydney)",
            date="2026-12-11",
            neurips_url="https://neurips.cc/virtual/2026/workshop/137514",
            website_url="https://fmts-workshop.github.io/",
            openreview_url="https://openreview.net/group?id=NeurIPS.cc/2026/Workshop/FMTS",
            organizers=["Boris N. Oreshkin", "Danielle Maddix Robinson", "Omri Azencot", "Ming Jin", "Emadeldeen Eldele", "Mayank Jauhari", "Chenghao Liu", "N. Benjamin Erichson"],
            invited_speakers=["Michael W. Mahoney", "Rose Yu", "Junnan Li", "William Gilpin", "Aditi Krishnapriyan", "Abdul Fatir Ansari", "Flora Salim", "Marinka Zitnik", "Daniel F. Schmidt"],
            scientific_scope="Temporal world modeling, action-conditioned counterfactual rollouts, asynchronous event streams, leakage-aware evaluation, and forecasting reliability.",
            archival_status="non-archival",
            accepted_paper_count=153,
            related_historical_editions=["Complements TSALM (NeurIPS 2024, ICLR 2026), BERT2S, MiLeTS"],
            emerging_questions=[
                "How do we construct strict leakage-free temporal event benchmarks (Williams et al. poster)?",
                "Do published forecasting leaderboard margins fall inside test-set noise?",
                "How can we detect when agreement-on-the-line breaks under temporal shift without labels?",
            ],
            relevance_to_icml2027_and_epistemic="HOME OF ANDREW WILLIAMS ET AL.'S 'Forecasting Scholarly Impact' POSTER (NeurIPS virtual ID 175081); also hosts WhatIf-Bench, Vendster, and leakage-aware evaluation methodology.",
            status="confirmed",
            access_limitations="All 153 accepted titles & OpenReview/NeurIPS links publicly listed on fmts-workshop.github.io/papers.html.",
        ),
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-TAE",
            name="Can We Trust AI Evaluation? Robustness, Causality, and Risk in Modern AI Assessment (TAE @ NeurIPS 2026)",
            conference="NeurIPS",
            year=2026,
            location="Sydney (MR C2.2 & C2.3, ICC Sydney)",
            date="2026-12-12",
            neurips_url="https://neurips.cc/virtual/2026/workshop/137525",
            website_url="https://tai-eval.github.io/",
            openreview_url="https://openreview.net/group?id=NeurIPS.cc/2026/Workshop/TAE",
            organizers=["Sarah M. Erfani", "Paolo Giudici", "Xingjun Ma", "Eduard Hovy", "Hanxun Huang", "Barbara Tarantino"],
            invited_speakers=["Bin Yu (UC Berkeley)", "Soheil Feizi (UMD)", "Jindong Gu (Oxford)", "Tiberio Caetano (Gradient Institute)", "Kate Conroy (Australian AISI)", "Liming Zhu (CSIRO/UNSW)", "James Bailey (Monash)"],
            scientific_scope="Science of AI evaluation: measurement and causal validity, judge reliability, benchmark auditing, extreme-event scoring, and decision-relevant deployment risk.",
            archival_status="non-archival",
            accepted_paper_count=len(tae_list) or None,
            related_historical_editions=["Inaugural NeurIPS 2026 edition"],
            emerging_questions=[
                "What is the Minimum Detectable Improvement (MDI) of a noisy LLM judge?",
                "When is model ranking unidentifiable under biased missingness in sparse leaderboards?",
                "Why do AI vs. physics weather extreme-event rankings flip across scoring rules?",
            ],
            relevance_to_icml2027_and_epistemic="DIRECT HIT FOR THEMES A, F, H & ICML 2027 TRACK A: High density of measurement-validity, judge-noise-floor, partial-identifiability, and extreme-event calibration papers.",
            status="confirmed",
            access_limitations="Accepted paper titles & OpenReview links publicly scraped from tai-eval.github.io/papers/.",
        ),
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-EVALUES",
            name="E-Values: From Statistics to ML (NeurIPS 2026 Workshop)",
            conference="NeurIPS",
            year=2026,
            location="Paris (Room 251, Palais des Congrès)",
            date="2026-12-13",
            neurips_url="https://neurips.cc/virtual/2026/workshop/137611",
            website_url="https://e-values-workshop.github.io/",
            openreview_url="https://openreview.net/group?id=NeurIPS.cc/2026/Workshop/E-Values",
            organizers=["Shubhada Agrawal", "Sebastian Arnold", "Yo Joong (YJ) Choe", "Peter Grünwald", "Aaditya Ramdas"],
            invited_speakers=["Michael I. Jordan (UC Berkeley/INRIA)", "Rianne de Heide (Twente/CWI)", "Emilie Kaufmann (CNRS/Lille)", "Eugenio Clerico (Oxford)", "Nick Koning (Erasmus Rotterdam)"],
            scientific_scope="E-values, e-processes, test supermartingales, anytime-valid sequential monitoring, active testing, adaptive stopping, and sequential auditing of ML systems.",
            archival_status="non-archival (papers not posted publicly on OpenReview after workshop)",
            accepted_paper_count=len(evalues_list) or None,
            related_historical_editions=["Builds on Ramdas/Grünwald/Vovk/Shafer safe-testing community"],
            emerging_questions=[
                "How do e-values generalize hypothesis tests to multi-decision validity (Nick Koning)?",
                "Where do conformal test martingales have information-geometric blind spots?",
                "How can e-values certify adaptive Bayesian inference time and sequential experimental design?",
            ],
            relevance_to_icml2027_and_epistemic="HIGH-VALUE CROSS-DOMAIN STATISTICAL TRANSFER (Themes B, E, G): Direct mathematical framework for anytime-valid safety monitoring, adaptive audit stopping, and sequential risk bounds.",
            status="confirmed",
            access_limitations="Workshop is strictly non-archival and keeps OpenReview submissions private; poster titles scraped from e-values-workshop.github.io/posters.html and matched to arXiv preprints where available.",
        ),
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-MLXOR",
            name="Second Workshop on MLxOR: Mathematical Foundations and Operational Integration of ML for Uncertainty-Aware Decision-Making",
            conference="NeurIPS",
            year=2026,
            location="Atlanta (Room C111-112, GWCC)",
            date="2026-12-13",
            neurips_url="https://neurips.cc/virtual/2026/workshop/137558",
            website_url="https://mlxor-2026.github.io/",
            openreview_url="https://openreview.net/group?id=NeurIPS.cc/2026/Workshop/MLxOR",
            organizers=["Minshuo Chen", "Jing Dong", "Henry Lam", "Karthyek Murthy", "Min-hwan Oh", "Devavrat Shah", "Renyuan Xu", "Enlu Zhou"],
            invited_speakers=[
                "Nathan Kallus (Netflix / Cornell) — 'How Do You Grade an AI Scientist? Agent Evaluation from Adaptive Experiments'",
                "David Simchi-Levi (MIT / Purdue)",
                "Emma Brunskill (Stanford)",
                "Panels: Milind Tambe, Phebe Vayanos, Erick Delage, Yao Xie, Assaf Zeevi",
            ],
            scientific_scope="Decision-focused learning vs. predict-then-optimize, stochastic control, distributional robustness, rare-event OR risk estimation for GenAI, post-bandit inference.",
            archival_status="non-archival (with journal invitation pathways to Operations Research, Math of OR, Stochastic Systems)",
            accepted_paper_count=len(mlxor_list) or None,
            related_historical_editions=["Inaugural MLxOR @ NeurIPS 2025"],
            emerging_questions=[
                "When does predict-then-optimize beat or lose to decision-focused learning under regret?",
                "How to sharply characterize inference bias after adaptive/bandit collection?",
                "How to aggregate multi-LLM outputs cost-effectively under hierarchical dependence (Pitman-Yor)?",
            ],
            relevance_to_icml2027_and_epistemic="PREMIER CROSS-DOMAIN BRIDGE (Operations Research ↔ Themes D, E, G): Directly mirrors predictive-vs-reward learning and endogenous post-bandit inference.",
            status="confirmed",
            access_limitations="Accepted paper titles scraped from mlxor-2026.github.io/papers/.",
        ),
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-JUDGE",
            name="Can We Trust the Judge? Building Reliable Evaluation for Language Models (JUDGe @ NeurIPS 2026)",
            conference="NeurIPS",
            year=2026,
            location="Atlanta (Room C205, GWCC)",
            date="2026-12-13",
            neurips_url="https://neurips.cc/virtual/2026/workshop/137574",
            website_url="https://judge2026.github.io/",
            openreview_url="https://openreview.net/group?id=NeurIPS.cc/2026/Workshop/JUDGe",
            organizers=["Jayash Koshal", "Shanu Kumar", "JUDGe 2026 Committee"],
            invited_speakers=["JUDGe 2026 Program"],
            scientific_scope="Reliability, calibration, provenance, inter-judge disagreement, and failure facets of LLM-as-a-Judge systems used in evaluation and training.",
            archival_status="non-archival",
            accepted_paper_count=None,
            related_historical_editions=["Inaugural NeurIPS 2026 edition"],
            emerging_questions=[
                "Why does between-judge disagreement exceed within-judge retest noise across rubrics?",
                "How can judge choice alone shift published safety violation rates from 13% to 32%?",
            ],
            relevance_to_icml2027_and_epistemic="CRITICAL FOR THEME A (Measurement Validity) & ICML 2027 TRACK A: Establishes judge-induced measurement variance as a first-order confounder.",
            status="confirmed",
            access_limitations="Full accepted-paper list partially indexed via alphaXiv workshop hub.",
        ),
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-INTERPSCI",
            name="Interpretability as a Science: Toward Rigorous Foundations for Understanding LLMs",
            conference="NeurIPS",
            year=2026,
            location="Sydney (Hall 2, ICC Sydney)",
            date="2026-12-11",
            neurips_url="https://neurips.cc/virtual/2026/workshop/137527",
            website_url="https://neurips.cc/virtual/2026/workshop/137527",
            openreview_url="",
            organizers=["Dhanya Sridhar", "Navita Goyal", "Shruti Joshi", "Patrik Reizinger", "Gemma Moran", "David Klindt", "Hal Daumé"],
            invited_speakers=["Keynotes & breakout panels across causal representation learning, neuroscience, statistics"],
            scientific_scope="Formal falsifiability, measurement standards, and causal experimental designs distinguishing genuine internal mechanisms from artifacts in LLM interpretability.",
            archival_status="non-archival",
            accepted_paper_count=None,
            related_historical_editions=["Related to NeurIPS Mechanistic Interpretability & Causal Representation Learning workshops"],
            emerging_questions=["How can mechanistic interpretability distinguish causal mechanisms from post-hoc artifacts when comparing predictive vs. reward-trained representations?"],
            relevance_to_icml2027_and_epistemic="Relevant to Theme D (comparing internal representations of predictive vs. reward-trained networks) and Theme A (measurement rigor).",
            status="confirmed",
            access_limitations="Schedule details gated on neurips.cc virtual login.",
        ),
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-ICBINB-BIO",
            name="I Can't Believe It's Not Better (ICBINB): Failure Modes of AI in Biology",
            conference="NeurIPS",
            year=2026,
            location="Sydney (Room C4.8, ICC Sydney)",
            date="2026-12-11",
            neurips_url="https://neurips.cc/virtual/2026/workshop/137508",
            website_url="https://neurips.cc/virtual/2026/workshop/137508",
            openreview_url="",
            organizers=["Peter Koo", "Maria Brbic", "Su-In Lee", "Bianca Dumitrascu", "Siba Smarak Panigrahi", "Masayuki Nagai", "Soham Gadgil", "Ozgur Beker"],
            invited_speakers=["Biology & ML failure-mode speakers"],
            scientific_scope="Negative results and real-world failure modes under substantial measurement noise, scarce labels, weak or confounded ground truth, and distribution shift in biology.",
            archival_status="non-archival",
            accepted_paper_count=None,
            related_historical_editions=["ICBINB @ NeurIPS 2020–2025", "ICBINB @ ICLR 2025"],
            emerging_questions=["Why does benchmark performance collapse under weak/confounded ground truth and inter-individual biological heterogeneity?"],
            relevance_to_icml2027_and_epistemic="CROSS-DOMAIN MEASUREMENT BRIDGE (Biology ↔ Theme A/B/H): Shares exact weak/confounded ground-truth failure structure with AI safety evaluation.",
            status="confirmed",
            access_limitations="Accepted papers not publicly listed on neurips.cc without login.",
        ),
        WorkshopRecord(
            workshop_id="WS-NEURIPS2026-SIM2SCI",
            name="Sim2Science: ML with Imperfect Scientific Models",
            conference="NeurIPS",
            year=2026,
            location="Paris (Palais des Congrès)",
            date="2026-12-12",
            neurips_url="https://neurips.cc/virtual/2026/workshop/137629",
            website_url="https://neurips.cc/virtual/2026/workshop/137629",
            openreview_url="",
            organizers=["Sim2Science Paris Committee"],
            invited_speakers=["Scientific ML & simulation-based inference researchers"],
            scientific_scope="Learning, calibrating, and correcting inference when forward simulators and scientific models are systematically misspecified.",
            archival_status="non-archival",
            accepted_paper_count=None,
            related_historical_editions=["Complements AI4Science & Simulation-Based Inference workshops"],
            emerging_questions=["How to achieve valid uncertainty quantification and decision-making under misspecified world/forward models?"],
            relevance_to_icml2027_and_epistemic="CROSS-DOMAIN EPISTEMIC LIMITS BRIDGE (Scientific Simulation ↔ Theme F): Model inadequacy in physical simulators mirrors world-model inadequacy in Scientist AI.",
            status="confirmed",
            access_limitations="Workshop schedule on neurips.cc login-gated.",
        ),
        WorkshopRecord(
            workshop_id="WS-ICML2027-POTENTIAL-VENUES",
            name="Projected ICML 2027 Workshop Targets (Unconfirmed Future Editions)",
            conference="ICML",
            year=2027,
            location="Rio de Janeiro, Brazil (Workshops Aug 5–6, 2027)",
            date="2027-08-05",
            neurips_url="https://icml.cc/Conferences/2027/Dates",
            website_url="https://icml.cc/Conferences/2027/CallForWorkshops",
            openreview_url="",
            organizers=["TBD (ICML 2027 workshop selection pending)"],
            invited_speakers=[],
            scientific_scope="Potential recurring workshop lineages for EPISTEMIC/Research Radar follow-up papers: Agents in the Wild (AIWILD — ran ICLR/ICML/NeurIPS 2026, confirmed ICLR 2027), Trustworthy AI Evaluation (TAE), Reliable ML / Uncertainty & Calibration, Dynamic Alignment (BiAlign), MLxOR / Decision-Focused ML, and Safe/Reliable Foundation Models.",
            archival_status="potential_future",
            accepted_paper_count=None,
            related_historical_editions=["AIWILD @ ICML 2026", "FMSD @ ICML 2026", "Reliable ML / Evaluation workshops at ICML 2025–2026"],
            emerging_questions=["Verify ICML 2027 accepted workshop list once announced in spring 2027; do not conflate projected editions with confirmed venues."],
            relevance_to_icml2027_and_epistemic="Main ICML 2027 submission deadlines verified: Abstract Jan 14, 2027 AoE; Full Paper Jan 22, 2027 AoE; First-Stage Reject Feb 23, 2027.",
            status="potential_future",
            access_limitations="ICML 2027 accepted workshops not yet announced as of Dec 11, 2026.",
        ),
    ]

    for ws in workshops:
        store.upsert_workshop(ws)

    # Also index parsed workshop paper metadata (lightweight records) into SQLite
    ws_batches = [
        ("NeurIPS 2026 Workshop: AIWILD", "WS-NEURIPS2026-AIWILD", aiwild_list, "workshops_and_emerging", "AI Safety & Agent Oversight"),
        ("NeurIPS 2026 Workshop: TAE", "WS-NEURIPS2026-TAE", tae_list, "workshops_and_emerging", "AI Evaluation & Measurement Science"),
        ("NeurIPS 2026 Workshop: FMTS", "WS-NEURIPS2026-FMTS", fmts_list, "workshops_and_emerging", "Temporal World Models & Forecasting"),
        ("NeurIPS 2026 Workshop: E-Values", "WS-NEURIPS2026-EVALUES", evalues_list, "cross_domain_transfer", "Sequential Statistics & E-Values"),
        ("NeurIPS 2026 Workshop: MLxOR", "WS-NEURIPS2026-MLXOR", mlxor_list, "cross_domain_transfer", "Operations Research & Decision-Focused ML"),
    ]
    ws_indexed = 0
    ws_paper_dump = []
    for venue_label, ws_id, plist, dcat, dom in ws_batches:
        for item in plist:
            title = item["title"]
            url = item.get("url", "")
            or_id = extract_openreview_id(url)
            cid = canonical_paper_id(title=title, openreview_id=or_id, year=2026)
            pr = PaperRecord(
                paper_id=cid,
                title=title,
                authors=item.get("authors", []),
                year=2026,
                venue=venue_label,
                track="Workshop Poster/Oral",
                decision="Accept (Workshop)",
                domain=dom,
                discovery_category=dcat,
                openreview_id=or_id,
                paper_url=url,
                discovery_source=f"workshop_site:{ws_id}",
                acquired_at=now_iso,
                evidence_level="title_and_metadata_only",
            )
            store.upsert_paper(pr, normalize_title(title))
            store.upsert_edge(
                edge_id=f"edge_ws_{ws_id}_{cid}",
                source_node_id=cid,
                target_node_id=ws_id,
                relation_type="appears_at_workshop",
                provenance="verified_venue",
                explanation=f"Listed on official workshop accepted-papers program ({venue_label}).",
                evidence_level="title_and_metadata_only",
            )
            ws_indexed += 1
            ws_paper_dump.append({"workshop_id": ws_id, "venue": venue_label, "paper_id": cid, "title": title, "url": url})

    store.commit()
    store.close()

    write_jsonl(RESULTS_DIR / "workshop_inventory.jsonl", [w.to_dict() for w in workshops])
    write_jsonl(RESULTS_DIR / "workshop_papers_index.jsonl", ws_paper_dump)
    append_jsonl(
        RESEARCH_DIR / "DISCOVERY_LOG.jsonl",
        [
            {
                "timestamp": now_iso,
                "phase": "phase_3_workshop_discovery",
                "workshops_recorded": len(workshops),
                "workshop_papers_indexed": ws_indexed,
                "breakdown": {
                    "AIWILD": len(aiwild_list),
                    "TAE": len(tae_list),
                    "FMTS": len(fmts_list),
                    "EValues": len(evalues_list),
                    "MLxOR": len(mlxor_list),
                },
            }
        ],
    )
    print(f"Stored {len(workshops)} workshops and {ws_indexed} workshop papers into SQLite + workshop_inventory.jsonl.")


if __name__ == "__main__":
    main()
