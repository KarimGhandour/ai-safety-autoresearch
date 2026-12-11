# Research Radar — Persistent Scientific State

**Current Campaign:** RADAR-001 (Completed December 11, 2026)  
**Database:** `data/indexes/research_radar.sqlite` (9,945 unique papers, 324 inspected abstracts, 12 workshops, 52 opportunity cards, 14 cross-domain bridges, 5 multi-paper syntheses, 378 temporal events)  
**Primary Report:** [`results/RADAR-001/DISCOVERY_REPORT.md`](../results/RADAR-001/DISCOVERY_REPORT.md)  
**Interactive Landscape:** [`results/RADAR-001/research_map.html`](../results/RADAR-001/research_map.html)

## Completed Discovery Work (RADAR-001)

1. **Phase 0 (Inspirations Verified):** Audited Jay Alammar's NeurIPS 2026 map (noting unlicensed data caveat), discovered Andrew Williams et al.'s exact FMTS 2026 paper/repo (`ai-for-peer-review/article-impact-data`, HTTP 404) and implemented its precision-interval temporal admissibility contract, extracted Dr-CiK's 5-subtype distractor evaluation rubric, and verified ICML 2027 deadlines (Abstract Jan 14, Full Paper Jan 22, First-Stage Reject Feb 23, 2027).
2. **Phase 1 (Core System):** Built independent `research-radar` Python package (`src/research_radar/`), SQLite knowledge graph, local multi-view TF-IDF+SVD+t-SNE/Ward engine, Pareto qualification, feedback CLI, and standalone HTML map visualizer (unit-tested).
3. **Phase 2 (NeurIPS 2026 Bulk + Selective Screening):** Indexed 9,274 official NeurIPS 2026 records (9,111 unique after merging 163 oral/poster duplicates) and fetched 246/246 real author abstracts across all 5 budget buckets.
4. **Phase 3 (Workshop Intelligence):** Verified all **three** Friday Dec 11 NeurIPS 2026 Sydney workshops involving Yoshua Bengio—**AIWILD** (Hall 5, 2:15 PM invited talk *"Non-Agentic Honest Predictors as a Building Block for Safe Agents"* + 171 posters), **EvoRobust** (Room C4.2, 10:30 AM *"Scientist AI"* keynote), and **BiAlign** (Cockle Bay Room 1, co-organizer & Panel I)—plus FMTS, TAE, JUDGe, E-Values (Paris), MLxOR (Atlanta), Interpretability as a Science, ICBINB Biology, and Sim2Science (754 workshop papers indexed).
5. **Phase 4–8 (Cross-Domain, Qualification, Synthesis, Map, Report):** Acquired 79 verified arXiv + Crossref cross-domain/foundational records, qualified 52 papers into structured Opportunity Cards (35 Track A / 15 Track B / 2 Both), linked 14 explicit cross-domain bridges, authored 5 multi-paper syntheses, generated the multi-view HTML map, and published `DISCOVERY_REPORT.md`.

## Major Scientific Shifts Discovered

1. **Operations Research has already formalized—and begun transcending—our Predictive vs. Reward dilemma:** Lee et al. (AAAI 2027, `arXiv:2612.10859`) prove poor calibration in Decision-Focused Learning is an unclaimed nullspace degree of freedom inside decision-equivalence cones (*Cone-constrained Prediction Recovery*), while Zhang, Amin & Perakis (NeurIPS 2026) introduce *Reduced Cost Influence Functions* using a small clean audit set to reweight abundant noisy data near decision boundaries.
2. **Biostatistics + 2026 LLM Judge studies expose two distinct failure modes in multi-detector safety:** Kohli (`arXiv:2605.29800`) shows 9 frontier LLM judges yield ~2 effective votes; Dendukuri & Schiller (`arXiv:2607.14473`) prove via DAGs that collapsing detectors with mismatched measurands into a 2-class latent model estimates the wrong construct; Sunkavalli (`arXiv:2609.08826`) diagnoses contaminated calibration anchors in closed form.
3. **Veto-induced selective labels hide catastrophic tail risk even at infinite sample size:** Mansouri (NeurIPS 2026, *Hidden Tails*) proves selective censoring leaves population CVaR unidentifiable and derives sharp partial-ID CVaR bounds; Valdrighi et al. (NeurIPS 2026) analyze performative prediction under selective labels; Qiao et al. (NeurIPS 2026) expose counterfactual miscoverage in online conformal prediction under adaptive logging.
4. **Severe Track A ICML 2027 overlap & calibration alerts:** Feng et al. (ICLR 2026, `arXiv:2601.20913`, *Noisy but Valid*) directly certifies LLM safety thresholds from imperfect judges + small audit sets—must be read in full and positioned against before Jan 14, 2027.
5. **Sharp scientific contradictions requiring experimental controls:** *Simple Features Beat Most AI Control Monitors* (`arXiv:2610.41713`, EvoRobust 2026 — beats 20/24 LLM monitors via authorship artifacts!), *Persuasive Prediction via Decision Calibration* (NeurIPS 2026 — calibration alone does not prevent strategic receiver steering), *Predictive but Not Plannable* (NeurIPS 2026), and *Information-Geometric Blind Spots of Conformal Test Martingales* (`arXiv:2610.23131`).

## Active Unresolved Research Questions

- Under what exact conditions does **Cone-constrained Prediction Recovery (CPR)** lose to pure disinterested prediction (e.g., when safety-utility weights shift at test time)?
- How much of **Feng et al. (ICLR 2026)**'s *Noisy but Valid* certification breaks under correlated multi-judge panels and contaminated audit anchors?
- Can multi-view nonconformity ensembles eliminate **Szabadváry's** 1D push-forward blind spots without sacrificing anytime-valid power under tight audit budgets?
- Do **LLMs Can Verify What They Still Accept** epistemic arbitration failures disappear completely under externalized Scientist AI gating, or do subtle prior-leakage pathways persist?

## Underexplored Domains & Known Limitations

- **Underexplored domains:** Formal methods / runtime verification (temporal I/O logic seen in AIWILD), rare-event importance sampling & multilevel Monte Carlo in operations research, cognitive-science bounded rationality under advice channels, and robotics Hamilton-Jacobi reachability beyond offline RL.
- **Technical limitations:** OpenAlex search hit shared-IP HTTP 429 without an API key (limiting automated multi-hop citation expansion); OpenReview API v2 returned HTTP 403 from VM (preventing bulk abstract fetch for AIWILD/TAE/MLxOR workshop posters); all RADAR-001 newly discovered 2026 papers remain at `abstract_inspected` or `intro_and_methodology_inspected` level—zero full-paper verification or code execution performed.

## Recommended Next Exploration Branches (RADAR-002+)

1. **RADAR-002 (Urgent ICML Track A Deep-Read Triage):** Deep-read full PDFs of top 8 Track A overlap/baseline papers (`2601.20913`, `2606.29657`, `2612.10859`, `FnMwOr3VoG`, `MCFiU6DNGg`, `2605.29800`, `2609.08826`, `2610.41713`) before Jan 14 abstract deadline.
2. **RADAR-003 (AIWILD & TAE Workshop Abstract Harvest):** Resolve OpenReview/arXiv abstracts for the top 30 AIWILD Hall 5 & TAE posters (e.g., *MDI: Minimum Detectable Improvement*, *Ranking Under Biased Missingness*, *LLMs Learn to Evade Latent Monitors*, *Exposure Is Not Commitment*, *AgentAbstain*).
3. **RADAR-004 (Rare-Event Simulation & Control Barrier Transfer):** Deep dive into OR rare-event importance sampling, Hamilton-Jacobi reachability, and formal runtime verification for long-horizon agent trajectories.
4. **RADAR-005 (Research Radar Blind Evaluation Panel):** Run a Dr-CiK-inspired blind 30-paper evaluation with the PI comparing Research Radar against keyword and nearest-neighbor retrieval once OpenAlex API key is configured.
