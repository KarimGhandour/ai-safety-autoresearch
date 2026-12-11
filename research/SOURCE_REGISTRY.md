# Research Radar — Verified Source Registry

**Verified Date:** December 11, 2026 (Updated in RADAR-003)  
**Machine-Readable Config:** [`configs/sources.yaml`](../configs/sources.yaml)

## Active Primary Sources Used Across RADAR-001, RADAR-002 & RADAR-003

| Source ID | Role | URL / Endpoint | Status | Licensing & Access Notes |
|---|---|---|---|---|
| `arxiv_primary_pdf_html` | **RADAR-002 (13) + RADAR-003 (+23 = 36 total full texts)** via direct HTML/PDF with preserved MathML-LaTeX | `https://arxiv.org/pdf/{id}`, `https://arxiv.org/html/{id}` | **Active (HTTP 200)** | All RADAR-003 full texts cached locally in gitignored `data/cache/radar003_papers/` (25/25 clean parses + 6 Track C texts; never committed). Note: `export.arxiv.org/api/query` returned HTTP 429 rate-limit from shared VM IP during RADAR-003; bypassed politely via direct HTML/PDF retrieval with 0.8–1.2s delays. |
| `pmlr_primary_pdf` | Official PMLR proceedings full-text inspection (`bengio25a` v286; `schwinn26a` v306) | `https://proceedings.mlr.press/v286/bengio25a.html`, `https://proceedings.mlr.press/v306/schwinn26a.html` | **Active (HTTP 200)** | Open-access PMLR full texts inspected directly (note `bengio25a` PDF footer prints `PMLR 244:257-270`). |
| `github_repo_metadata_api` | Safe metadata/license/README verification of public benchmark & code repos (ZERO code executed; ZERO attack scripts downloaded) | `https://api.github.com/repos/{owner}/{repo}` | **Active (HTTP 200)** | Verified licenses, update timestamps, and file manifests for 8 RADAR-003 repos (`SchwinnL/LLMJudgeReliability` MIT, `Linusaronsson/AFA-Benchmark` MIT, `testbed-benchmark/testbed` Apache-2.0, `google-research/ljer` Apache-2.0, `AntiQuality/agentabstain` MIT, `UKGovernmentBEIS/control-arena` MIT, `fredcallaway/Mouselab-MDP` MIT, `ScalerLab/JudgeBench` NO LICENSE). |
| `neurips_2026_official_json` | Primary conference bulk metadata (9,111 unique) + poster page verification | `https://neurips.cc/static/virtual/data/neurips-2026-orals-posters.json`, `https://neurips.cc/virtual/2026/{id}` | **Active (HTTP 200)** | Official public NeurIPS 2026 feed. |
| `neurips_2026_workshops` | Workshop intelligence & accepted papers (**14 tracked workshops** in RADAR-003) | `https://neurips.cc/virtual/2026/workshops.html` + official workshop websites (`ai4sciencecommunity.github.io/neurips26`, etc.) | **Active (HTTP 200)** | Added 2 newly discovered NeurIPS 2026 workshops (*Verification in the Age of AI Scientists*, *World Models in Physical AI*). Quarantined 1 noisy RADAR-001 scraped header artifact (`title:dbc789c928f7`). |
| `crossref_api` | DOI bibliographic resolution | `https://api.crossref.org/works/{doi}` | **Active (HTTP 200)** | Verified Wiley `doi:10.1002/aaai.70117` (Oct 22, 2026) and foundational economics/biostatistics DOIs (`10.1016/j.jet.2017.07.001`). |
| `dr_cik_github_hf` | Research-agent evaluation methodology reference | `https://github.com/ServiceNow/Dr-CiK` | **Active (CC BY 4.0)** | Reference methodology for blinded evaluation protocol (`results/RADAR-003/exploration_audit.json`). |

## Public Repositories Verified in RADAR-002 & RADAR-003 (Metadata Only — Not Cloned or Executed)

| ID | Resource / Paper | Verified GitHub Repository | Verified License / Status |
|---|---|---|---|
| `D-01` / `OPP-073` | *A Coin Flip for Safety* (`2603.06594v2`) | `https://github.com/SchwinnL/LLMJudgeReliability` | **MIT** (3 CSVs + PDF only; NO attack code; updated `2026-11-10`) |
| `D-02` / `OPP-071` | `AFABench` (`2508.14734v3`) | `https://github.com/Linusaronsson/AFA-Benchmark` | **MIT** (8 datasets incl. `CUBE-NM`, `PhysioNet 2012`) |
| `D-03` / `OPP-072` | `TestBED` (`2611.06633v1`, Oxford) | `https://github.com/testbed-benchmark/testbed` | **Apache-2.0** (updated `2026-12-11`; hosts Action-BED) |
| `D-04` / `OPP-031` | `ljer` / VerifyBench (`2510.23874v5`) | `https://github.com/google-research/ljer` | **Apache-2.0** (52,500 correlated ratings + BB-LCM) |
| `D-05` / `OPP-083` | `AgentAbstain` (`2607.10059`, NeurIPS 2026 Oral) | `https://github.com/AntiQuality/agentabstain` | **MIT** (8 abstention categories, paired tasks) |
| `D-06` | `ControlArena` (UK AISI) | `https://github.com/UKGovernmentBEIS/control-arena` | **MIT** (agentic AI-control settings & audit protocols) |
| `D-08` / `OPP-080` | Composo Judge UQ (`2609.06444v3`) | `https://github.com/composo-ai/judge-uncertainty-decomposition` | Public GitHub (ChaosNLI epistemic vs. aleatoric) |
| `D-11` | `JudgeBench` (ICLR 2025) | `https://github.com/ScalerLab/JudgeBench` | **NO LICENSE FILE** (redistribution caveat logged) |
| `D-12` / `OPP-061` | `Mouselab-MDP` (`1711.06892`) | `https://github.com/fredcallaway/Mouselab-MDP` | **MIT** (BMPS rational metareasoning suite) |
| `OPP-029` / `021` / `022` / `019` / `046` | RADAR-002 Verified Repos | `william-zhang64/Reduced-Cost-Influence-Functions`, `recod-ai/perf_selective`, `E-zClap/hidden-tails`, `kiaashour/PPAT`, `ShubsDS/authorship-not-sabotage` | Preserved from RADAR-002 audit; not cloned/executed |

## Reference-Only, Paywalled, Rate-Limited, or Blocked Sources (Honest Audit)

| Source ID | URL | Verified Status (Dec 11, 2026) | Policy / Limitation Recorded |
|---|---|---|---|
| `wiley_aaai_70117` | `https://doi.org/10.1002/aaai.70117` | **Paywalled publisher PDF** | Verified metadata via Crossref; supplemented with open-access `arXiv:2502.15657v2` without bypassing paywall. |
| `openreview_api2` | `https://api2.openreview.net/notes`, `openreview.net/pdf` | **Blocked (HTTP 403 from VM IP)** | Prevented direct PDF download of TAE/TMLR papers (`uChoQnR1tj`, `4iEUFDVg1I`, `J2Yg9vJcYb`); exact titles and findings verified via SQLite index, `neurips.cc/virtual/2026`, and web summaries. |
| `arxiv_search_api` | `https://export.arxiv.org/api/query` | **Rate-limited (HTTP 429)** | Resolved via direct `arxiv.org/html` and `arxiv.org/pdf` fetches with polite delays. |
| `openalex_api` & `semantic_scholar_api` | `api.openalex.org`, `api.semanticscholar.org` | **Rate-limited (HTTP 429 unauthenticated)** | Configure personal API keys for future automated multi-hop citation crawling. |
| `jalammar_neurips_2026` | `https://jalammar.github.io/neurips_2026/` | **Reference-only (unlicensed data)** | Kept strictly reference-only. |
| `williams_article_impact_repo` | `https://github.com/ai-for-peer-review/article-impact-data` | **Unavailable (HTTP 404)** | Remains HTTP 404 as of Dec 11, 2026. |
