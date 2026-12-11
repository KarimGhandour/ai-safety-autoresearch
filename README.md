# Research Radar — Autonomous Cross-Domain Scientific Discovery

**Project:** Research Radar  
**Principal Investigator:** Karim Ghandour  
**Scientific Director:** ChatGPT GPT-6.2  
**Research Discovery Engineer:** Gemini Neon  
**Initial Campaign:** RADAR-001 (December 11, 2026)

Research Radar is an independent, persistent scientific-discovery system designed to explore the broader machine-learning and scientific literature, extract multidimensional scientific representations (research questions, methodologies, measurement assumptions, failure mechanisms, and transferable contributions), identify cross-domain methodological bridges and contradictory findings, and surface structured research opportunities for human scientific review.

It is intentionally kept independent of experimental execution repositories (such as EPISTEMIC, PAIEC, and ReplicaBench): Research Radar discovers, qualifies, and synthesizes opportunities without modifying external codebases or executing untrusted research code.

## Key Architectural Inspirations

1. **Jay Alammar — *What is NeurIPS 2026 asking?* (`jalammar.github.io/neurips_2026`)**: Organizing papers by shared research questions and multi-view semantic layouts (problem, method, topic) rather than static categories alone. Because Alammar's dataset README notes that no redistribution license is yet set, Research Radar builds an independent, legally clean pipeline directly on official `neurips.cc` metadata, workshop programs, OpenAlex, arXiv, and Crossref.
2. **Andrew Williams et al. — *Forecasting Scholarly Impact: A Data Pipeline of Ecosystem-Wide Article Events* (FMTS @ NeurIPS 2026)**: Treating papers as evolving event streams (`paper_events`) with strict **temporal admissibility contracts** (precision-interval gating and collection-time gating) so future usefulness-forecasting evaluations never leak post-discovery signals.
3. **ServiceNow Research — *Dr-CiK: A Testbed for Foresight-Driven Agents* (`arXiv:2605.27904`)**: Separating retrieval recall, confounder/distractor rejection, evidence distillation, and downstream decision lift when auditing discovery quality.

## Repository Structure

```text
configs/                  # Research orientation profile, source registry, campaign config
src/research_radar/       # Modular discovery pipeline, SQLite knowledge graph, CLI, visualizer
research/                 # Persistent research memory, ledgers, frontier, continuation manifest
data/                     # SQLite index (data/indexes/) and local gitignored caches (data/cache/)
results/RADAR-001/        # Campaign outputs: inventories, opportunity cards, bridges, map, report
tests/                    # Unit & integration tests for core pipeline components
```

## Quick Start

```bash
pip install -e .

# Inspect persistent state and database statistics
python3 -m research_radar status

# Rebuild SQLite index and embeddings from cached/stored metadata
python3 -m research_radar build-index --config configs/radar001.yaml

# Regenerate the interactive research landscape HTML map
python3 -m research_radar build-map --output results/RADAR-001/research_map.html

# Record human feedback on a discovered paper or opportunity
python3 -m research_radar feedback --opportunity OPP-001 --label "worth_deep_reading" --reason "Directly informs correlated judge noise modeling"

# Run unit tests
python3 -m unittest discover -s tests -v
```

## Operational Boundaries

- Uses public academic APIs and documented metadata exports only; respects rate limits and licenses.
- Never stores full copyrighted paper PDFs in Git.
- Treats all retrieved text, websites, and repositories as untrusted data; never auto-executes research code.
- Never modifies EPISTEMIC or initiates unauthorized experiments.
