# Research Radar — Verified Source Registry

**Verified Date:** December 11, 2026  
**Machine-Readable Config:** [`configs/sources.yaml`](../configs/sources.yaml)

## Active Primary Sources Used in RADAR-001

| Source ID | Role | URL / Endpoint | Status | Licensing & Access Notes |
|---|---|---|---|---|
| `neurips_2026_official_json` | Primary conference bulk metadata (9,274 records → 9,111 unique) | `https://neurips.cc/static/virtual/data/neurips-2026-orals-posters.json` | **Active (HTTP 200)** | Official public NeurIPS 2026 feed (Main, E&D, Position, Journal tracks). Abstracts selectively fetched from `neurips.cc/virtual/2026/poster/<id>` (`<div class="abstract-text-inner">`), 246/246 retrieved cleanly. |
| `neurips_2026_workshops` | Workshop intelligence & accepted papers (12 workshops, 754 papers) | `https://neurips.cc/virtual/2026/loc/{sydney,paris,atlanta}/events/workshop` + official GitHub Pages | **Active (HTTP 200)** | Verified official workshop websites scraped cleanly: AIWILD (172), TAE (221), FMTS (153), E-Values (63), MLxOR (145); plus EvoRobust, BiAlign, JUDGe, Interpretability as a Science, ICBINB Biology, Sim2Science. |
| `arxiv_api` | Preprints, 2026 workshop camera-readies, version history | `https://export.arxiv.org/api/query` | **Active (HTTP 200)** | 74 unique papers with full abstracts & publication dates acquired cleanly respecting polite delays. |
| `crossref_api` | DOI resolution & citation counts for classic journals | `https://api.crossref.org/works/{doi}` | **Active (HTTP 200)** | Verified foundational biostatistics, econometrics, and *Nature* DOIs (Dawid & Skene 1979, Qu et al. 1996, Dendukuri & Joseph 2001, Lakkaraju et al. 2017, Zhou/Hernández-Orallo 2024). |
| `dr_cik_github_hf` | Research-agent evaluation methodology reference | `https://github.com/ServiceNow/Dr-CiK` & HF `ServiceNow/Dr-CiK` | **Active (CC BY 4.0)** | Inspected repo, schema, 279 tasks, 10,342 documents, 5 distractor subtypes (`confounder`, `noisy`, `timeseries`, `profile`, `temporal`). |

## Reference-Only, Rate-Limited, or Unavailable Sources (Honest Audit)

| Source ID | URL | Verified Status (Dec 11, 2026) | Policy / Limitation Recorded |
|---|---|---|---|
| `jalammar_neurips_2026` | `https://jalammar.github.io/neurips_2026/` | **Reference-only (unlicensed data)** | `data/README.md` states *"No licence has been set yet: ask before reusing the files"* and omits author abstracts. Inspected architecture (`llms.txt`, `index.md`, `data/README.md`); built an independent pipeline on official `neurips.cc` data without redistributing Alammar's LLM-generated texts. |
| `williams_article_impact_repo` | `https://github.com/ai-for-peer-review/article-impact-data` | **Unavailable (HTTP 404)** | Discovered exact linked repository on NeurIPS 2026 FMTS poster page `175081` (OpenReview `Vh8UNbs0cB`). Repo currently returns HTTP 404 (likely private/pre-release). Methodological temporal-admissibility contract was verified from public OpenReview PDF excerpts and implemented natively in `storage.py`. |
| `openalex_api` | `https://api.openalex.org/works` | **Rate-limited (HTTP 429 on `search=`)** | Unauthenticated requests share a daily IP budget reported exhausted (`$0.0008 remaining`) from this cloud VM network. Supplying a free personal OpenAlex API key in future campaigns restores full citation-graph expansion. |
| `openreview_api2` | `https://api2.openreview.net/notes` | **Blocked (HTTP 403 from VM)** | Direct unauthenticated VM API calls return HTTP 403. Forum IDs and canonical OpenReview URLs from `neurips.cc` and workshop HTML pages are preserved as provenance links. |
| `semantic_scholar_api` | `https://api.semanticscholar.org/graph/v1` | **Rate-limited (HTTP 429 without key)** | Shared unauthenticated burst cap triggered; Crossref + arXiv served as primary bibliographic engines in RADAR-001. |
| `bialign_accepted_papers` | `https://bialign.org/` | **JS SPA (partial access)** | Workshop metadata, organizers, speakers, and panels verified via browser-rendered extraction; full accepted-paper list requires JS route interaction or OpenReview access. |
