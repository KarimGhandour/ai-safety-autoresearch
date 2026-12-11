# Research Radar — Verified Source Registry

**Verified Date:** December 11, 2026 (Updated in RADAR-002)  
**Machine-Readable Config:** [`configs/sources.yaml`](../configs/sources.yaml)

## Active Primary Sources Used in RADAR-001 & RADAR-002

| Source ID | Role | URL / Endpoint | Status | Licensing & Access Notes |
|---|---|---|---|---|
| `arxiv_primary_pdf_html` | **RADAR-002 primary full-text reading** (13/13 priority papers PDF + lossless HTML/MathML-LaTeX) | `https://arxiv.org/pdf/{id}`, `https://arxiv.org/html/{id}`, `https://export.arxiv.org/api/query` | **Active (HTTP 200)** | All 13 RADAR-002 priority papers acquired in full and cached locally under gitignored `data/cache/radar002_papers/` (41 MB; never committed to Git). Exact arXiv versions, author lists, venues, theorem/equation references, and 5 public GitHub repos verified directly from primary text. |
| `neurips_2026_official_json` | Primary conference bulk metadata (9,274 records $\to$ 9,111 unique) + poster page verification | `https://neurips.cc/static/virtual/data/neurips-2026-orals-posters.json`, `https://neurips.cc/virtual/2026/{id}` | **Active (HTTP 200)** | Official public NeurIPS 2026 feed. In RADAR-002, also verified `OPP-009` (`neurips.cc/virtual/2026/161270`) authors: Sebastien Kawada, Manolis Kellis. |
| `neurips_2026_workshops` | Workshop intelligence & accepted papers (12 workshops, 754 papers) | `https://neurips.cc/virtual/2026/loc/{sydney,paris,atlanta}/events/workshop` + official GitHub Pages | **Active (HTTP 200)** | Verified official workshop websites: AIWILD (172), TAE (221), FMTS (153), E-Values (63), MLxOR (145); plus EvoRobust, BiAlign, JUDGe, Interpretability as a Science, ICBINB Biology, Sim2Science. |
| `crossref_api` | DOI resolution & citation counts for classic journals | `https://api.crossref.org/works/{doi}` | **Active (HTTP 200)** | Verified foundational biostatistics, econometrics, and *Nature* DOIs (Dawid & Skene 1979, Qu et al. 1996, Dendukuri & Joseph 2001, Lakkaraju et al. 2017, Zhou/Hernández-Orallo 2024). |
| `dr_cik_github_hf` | Research-agent evaluation methodology reference | `https://github.com/ServiceNow/Dr-CiK` & HF `ServiceNow/Dr-CiK` | **Active (CC BY 4.0)** | Inspected repo, schema, 279 tasks, 10,342 documents, 5 distractor subtypes. *(RADAR-002 audit note: Research Radar's local `assess_distractor_risk` was confirmed to be an unvalidated schema-completeness check, NOT a validated Dr-CiK detector; fixed and relabeled `check_card_completeness`.)* |

## Public Research Code Repositories Verified in RADAR-002 Primary Texts (Metadata Only — Not Executed)

| OPP ID | Paper | Verified GitHub Repository | License / Status |
|---|---|---|---|
| `OPP-029` | Reduced Cost Influence Functions (`arXiv:2611.02086v1`) | `https://github.com/william-zhang64/Reduced-Cost-Influence-Functions` | Linked in paper; not cloned/executed |
| `OPP-021` | Performative Prediction with Selective Labels (`arXiv:2610.08272v2`) | `https://github.com/recod-ai/perf_selective` | Linked in Sec. 1; not cloned/executed |
| `OPP-022` | Hidden Tails (`arXiv:2611.12713v1`) | `https://github.com/E-zClap/hidden-tails` | Linked in App. D.7 with repro manifest; not cloned/executed |
| `OPP-019` | Prediction-Powered Active Testing (`arXiv:2607.08347v2`) | `https://github.com/kiaashour/PPAT` | Linked in Sec. 5; not cloned/executed |
| `OPP-046` | Simple Features Beat Most AI Control Monitors (`arXiv:2610.41713v1`) | `https://github.com/ShubsDS/authorship-not-sabotage` | MIT license (rebuilt pairs + 32 scripts + 258 validators); not cloned/executed |

*(The other 8 RADAR-002 priority papers had no public GitHub URL in their primary arXiv text as of Dec 11, 2026: `OPP-027` code promised upon AAAI 2027 acceptance; `OPP-028`, `OPP-023`, `OPP-050`, `OPP-030`, `OPP-017` no URL in preprint; `OPP-016` anonymous ICLR supplementary archive only; `OPP-047` pure theory with no experiments.)*

## Reference-Only, Rate-Limited, or Unavailable Sources (Honest Audit)

| Source ID | URL | Verified Status (Dec 11, 2026) | Policy / Limitation Recorded |
|---|---|---|---|
| `jalammar_neurips_2026` | `https://jalammar.github.io/neurips_2026/` | **Reference-only (unlicensed data)** | `data/README.md` specifies no redistribution license; kept strictly reference-only. |
| `williams_article_impact_repo` | `https://github.com/ai-for-peer-review/article-impact-data` | **Unavailable (HTTP 404)** | Linked on FMTS poster page `175081` (`Vh8UNbs0cB`); returns HTTP 404 as of Dec 11, 2026. |
| `openalex_api` | `https://api.openalex.org/works` | **Rate-limited (HTTP 429 on `search=`)** | Unauthenticated shared VM IP daily budget exhausted; requires personal `OPENALEX_API_KEY` for future multi-hop citation expansion. |
| `openreview_api2` | `https://api2.openreview.net/notes` | **Blocked (HTTP 403 from VM)** | Direct unauthenticated VM calls blocked; bypassed cleanly for RADAR-002 via exact arXiv preprints/camera-readies (13/13 full texts verified). |
| `semantic_scholar_api` | `https://api.semanticscholar.org/graph/v1` | **Rate-limited (HTTP 429 without key)** | Shared unauthenticated burst cap triggered. |
| `bialign_accepted_papers` | `https://bialign.org/` | **JS SPA (partial access)** | Organizers, speakers, and panels verified; full accepted list requires JS interaction or OpenReview access. |
