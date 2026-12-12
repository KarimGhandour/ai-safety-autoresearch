"""Unit tests for Research Radar core pipeline."""

import tempfile
import unittest
from pathlib import Path

from research_radar.embeddings import compute_view_projection
from research_radar.feedback import build_chronological_snapshot, record_human_feedback
from research_radar.models import PaperEvent, PaperRecord, QualificationScore
from research_radar.normalization import (
    canonical_paper_id,
    deduplicate_papers,
    extract_arxiv_id,
    normalize_title,
    precision_interval_end,
)
from research_radar.qualification import assess_distractor_risk, compute_pareto_frontier
from research_radar.storage import RadarStore


class TestResearchRadarCore(unittest.TestCase):
    def test_normalization_and_dedup(self) -> None:
        base, ver = extract_arxiv_id("https://arxiv.org/abs/2606.29657v2")
        self.assertEqual(base, "2606.29657")
        self.assertEqual(ver, "v2")

        cid1 = canonical_paper_id("Safety from Honesty", arxiv_id="2606.29657v1")
        cid2 = canonical_paper_id("Safety from Honesty", doi="10.48550/arXiv.2606.29657")
        self.assertEqual(cid1, cid2)
        self.assertEqual(cid1, "arxiv:2606.29657")

        recs = [
            {"title": "Test Paper: A Study", "arxiv_id": "2605.27904", "abstract": "", "discovery_source": "src1"},
            {"title": "Test Paper: A Study", "doi": "10.48550/arXiv.2605.27904", "abstract": "Long abstract text here.", "code_url": "https://github.com/example/repo", "discovery_source": "src2"},
        ]
        uniq, stats = deduplicate_papers(recs)
        self.assertEqual(stats["unique_papers"], 1)
        self.assertEqual(stats["duplicates_merged"], 1)
        self.assertEqual(uniq[0]["code_url"], "https://github.com/example/repo")
        self.assertIn("Long abstract", uniq[0]["abstract"])

    def test_williams_temporal_admissibility_contract(self) -> None:
        # Month-granular date 2026-06 ends 2026-06-30T23:59:59Z -> MUST be refused at mid-month 2026-06-15
        end_june = precision_interval_end("2026-06", "month")
        self.assertEqual(end_june, "2026-06-30T23:59:59Z")

        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "radar.sqlite"
            store = RadarStore(db)
            p = PaperRecord(paper_id="arxiv:2606.29657", title="Test Predictor", year=2026)
            store.upsert_paper(p, normalize_title(p.title))
            store.add_event(
                PaperEvent(
                    event_id="ev1",
                    paper_id=p.paper_id,
                    event_type="citation",
                    event_timestamp="2026-06",
                    timestamp_precision="month",
                    event_timestamp_end=end_june,
                    observed_at="2026-06-10T00:00:00Z",
                    source_id="openalex",
                )
            )
            store.add_event(
                PaperEvent(
                    event_id="ev2",
                    paper_id=p.paper_id,
                    event_type="publication",
                    event_timestamp="2026-06-05",
                    timestamp_precision="day",
                    event_timestamp_end=precision_interval_end("2026-06-05", "day"),
                    observed_at="2026-06-06T00:00:00Z",
                    source_id="arxiv",
                )
            )
            store.commit()

            mid_june = build_chronological_snapshot(store, "2026-06-15T00:00:00Z")
            self.assertEqual(mid_june["total_admissible_events"], 1)
            july = build_chronological_snapshot(store, "2026-07-01T00:00:00Z")
            self.assertEqual(july["total_admissible_events"], 2)

            fb = record_human_feedback(
                store=store,
                decision_log_path=str(Path(tmp) / "decisions.jsonl"),
                labels=["worth_deep_reading"],
                reason="Strong formal baseline",
                paper_id=p.paper_id,
            )
            self.assertEqual(fb["labels"], ["worth_deep_reading"])
            store.close()

    def test_pareto_and_embeddings(self) -> None:
        s1 = QualificationScore("p1", 4, 3, 2, 4, 4, 3, contradictory_value=0)
        s2 = QualificationScore("p2", 2, 4, 4, 4, 1, 3, contradictory_value=4)  # Hard but novel & contradictory
        s3 = QualificationScore("p3", 2, 2, 1, 2, 2, 2, contradictory_value=0)  # Dominated by s1
        frontier = compute_pareto_frontier([s1, s2, s3])
        self.assertIn("p1", frontier)
        self.assertIn("p2", frontier)
        self.assertNotIn("p3", frontier)

        risk_hi, _ = assess_distractor_risk("Test", "Abs", "short", "short")
        self.assertEqual(risk_hi, "high")
        risk_med, _ = assess_distractor_risk(
            "A Survey of Safety Benchmarks",
            "Overview of existing evaluation tasks.",
            "Concrete comparative taxonomy of safety measurement failure modes.",
            "Maps directly to EPISTEMIC measurement validity evaluation protocols.",
        )
        self.assertEqual(risk_med, "medium")
        risk_lo, _ = assess_distractor_risk(
            "Sharp Tail Bounds",
            "Selective label bounds.",
            "Cross-fitted Neyman-orthogonal sharp CVaR partial identification estimator.",
            "Transfers to EPISTEMIC veto-censored tail-risk evaluation under explicit Gamma.",
        )
        self.assertEqual(risk_lo, "low")

        proj = compute_view_projection(
            [
                "latent measurement error in diagnostic testing with correlated judges",
                "performative prediction and selective labels under controller feedback",
                "decision focused learning versus predict then optimize under regret",
                "anytime valid e values and test supermartingales for sequential auditing",
                "compositional probabilistic circuits and Bayesian posterior inference",
                "reward hacking and evaluation awareness in autonomous coding agents",
            ],
            n_components=4,
            n_clusters=3,
        )
        self.assertEqual(len(proj["coords"]), 6)
        self.assertEqual(len(proj["clusters"]), 6)

    def test_radar003_map_renderer_and_artifact_schemas(self) -> None:
        import json
        from research_radar.reporting import RADAR003_THEMATIC_VIEWS, render_radar003_research_map_html

        self.assertEqual(len(RADAR003_THEMATIC_VIEWS), 9)
        sample_payload = {
            "meta": {"campaign": "RADAR-003", "total_indexed_corpus": 9947, "generated_at": "2026-12-11T14:00:00Z"},
            "papers": [
                {
                    "paper_id": "arxiv:2612.11038",
                    "opportunity_id": "OPP-053",
                    "title": "Robust Experimental Design Should Target Actions, Not Uncertainty",
                    "authors": ["Gavin Kerrigan", "Zhuoyue Huang", "Tom Rainforth"],
                    "venue": "arXiv",
                    "year": 2026,
                    "discovery_category": "contradictory_and_foundational",
                    "evidence_level": "full_paper_inspected",
                    "radar003_views": ["theoretical_foundations", "robust_experimental_design", "novelty_threats"],
                    "scores": {"relevance": 4, "transferability": 4},
                    "coords": {"research_question": [0.1, 0.2]},
                    "clusters": {"research_question": 0},
                }
            ],
            "bridges": [{"bridge_id": "BRG-015", "source_paper_id": "arxiv:2108.05091", "target_paper_id": "arxiv:2612.11038", "provenance": "agent_inferred_conceptual"}],
            "verified_edges": [{"edge_id": "VER-001", "source_paper_id": "arxiv:2612.11038", "target_paper_id": "arxiv:2606.23662", "provenance": "verified_citation"}],
            "workshops": [],
            "syntheses": [],
            "view_clusters": {},
        }
        with tempfile.TemporaryDirectory() as tmp:
            out_html = render_radar003_research_map_html(sample_payload, Path(tmp) / "radar003_map.html")
            html_str = out_html.read_text(encoding="utf-8")
            for view_key, _ in RADAR003_THEMATIC_VIEWS:
                self.assertIn(view_key, html_str)
            self.assertIn("Verified Citations: ON", html_str)
            self.assertIn("Speculative Bridges: ON", html_str)

        # Validate live RADAR-003 machine-readable files if present in repo
        r3_dir = Path(__file__).resolve().parent.parent / "results" / "RADAR-003"
        if r3_dir.exists():
            expected_files = [
                "candidate_inventory.jsonl",
                "opportunity_cards.jsonl",
                "scientific_bridges.jsonl",
                "multi_paper_syntheses.jsonl",
                "dataset_registry.jsonl",
                "theorem_assumption_matrix.jsonl",
                "novelty_threats.jsonl",
                "workshop_inventory.jsonl",
                "exploration_audit.json",
                "research_map.html",
            ]
            for fn in expected_files:
                self.assertTrue((r3_dir / fn).exists(), f"Missing RADAR-003 artifact: {fn}")
            audit = json.loads((r3_dir / "exploration_audit.json").read_text(encoding="utf-8"))
            self.assertEqual(audit["database_totals_verified"]["foreign_key_errors"], 0)
            self.assertEqual(audit["database_totals_verified"]["duplicate_norm_titles"], 0)
            self.assertEqual(audit["database_totals_verified"]["feedback_events"], 0)

    def test_radar004_deliverables_corrections_and_integrity(self):
        import json

        repo_root = Path(__file__).resolve().parent.parent
        r4_dir = repo_root / "results" / "RADAR-004"
        self.assertTrue(r4_dir.exists(), "Missing results/RADAR-004 directory")

        expected_md = [
            "RADAR004_DISCOVERY_REPORT.md",
            "RADAR004_ARED_STRONGEST_COMPARATOR.md",
            "RADAR004_OBJECTIVE_TRANSFER_FOUNDATIONS.md",
            "RADAR004_MODULAR_INFERENCE_AND_STRUCTURAL_RELIABILITY.md",
            "RADAR004_MODEL_CRITICISM_AND_FALSIFICATION.md",
            "RADAR004_THEORETICAL_CORRECTION_AUDIT.md",
            "RADAR004_EXTERNAL_MEASUREMENT_RECONCILIATION.md",
            "RADAR004_BENCHMARK_IMPLEMENTATION_CARDS.md",
            "RADAR004_JOINT_IDENTIFICATION_FRONTIER.md",
            "RADAR004_ICML_ADVERSARIAL_REVIEW.md",
            "RADAR004_SCIENTIFIC_MEDITATIONS.md",
            "RADAR004_EPISTEMIC_TRANSFER_BRIEF.md",
        ]
        expected_data = [
            "opportunity_cards.jsonl",
            "scientific_bridges.jsonl",
            "multi_paper_syntheses.jsonl",
            "theorem_assumption_matrix.jsonl",
            "dataset_registry.jsonl",
            "novelty_threats.jsonl",
            "method_implementation_contracts.jsonl",
            "theoretical_corrections.jsonl",
            "exploration_audit.json",
        ]
        for fn in expected_md + expected_data:
            path = r4_dir / fn
            self.assertTrue(path.exists(), f"Missing RADAR-004 deliverable: {fn}")
            self.assertGreater(path.stat().st_size, 500, f"Suspiciously small RADAR-004 deliverable: {fn}")

        # Verify every JSONL file parses cleanly
        for fn in expected_data:
            if fn.endswith(".jsonl"):
                lines = (r4_dir / fn).read_text(encoding="utf-8").strip().splitlines()
                self.assertGreater(len(lines), 0, f"Empty JSONL: {fn}")
                for line in lines:
                    self.assertIsInstance(json.loads(line), dict)

        # Verify theoretical_corrections.jsonl preserves all required audit fields + key withdrawals/fixes
        corrections = [
            json.loads(line)
            for line in (r4_dir / "theoretical_corrections.jsonl").read_text(encoding="utf-8").strip().splitlines()
        ]
        self.assertEqual(len(corrections), 9)
        required_corr_keys = {
            "correction_id",
            "status",
            "original_claim",
            "corrected_interpretation",
            "reason_for_correction",
            "supporting_primary_source",
            "campaign_revision",
        }
        by_id = {}
        for c in corrections:
            self.assertTrue(required_corr_keys.issubset(c.keys()), f"Missing keys in {c.get('correction_id')}")
            by_id[c["correction_id"]] = c
        self.assertEqual(by_id["TC-004"]["status"], "explicitly_withdrawn")
        self.assertIn("5,205", by_id["TC-006"]["corrected_interpretation"])
        self.assertIn("Valter Schutz", by_id["TC-007"]["corrected_interpretation"])

        # Verify implementation contracts include ARED and intersection-union e-process
        contracts = [
            json.loads(line)
            for line in (r4_dir / "method_implementation_contracts.jsonl").read_text(encoding="utf-8").strip().splitlines()
        ]
        self.assertEqual(len(contracts), 5)
        self.assertEqual({c["contract_id"] for c in contracts}, {"MIC-01", "MIC-02", "MIC-03", "MIC-04", "MIC-05"})

        # Verify exploration_audit.json DB integrity invariants
        audit = json.loads((r4_dir / "exploration_audit.json").read_text(encoding="utf-8"))
        db_totals = audit["database_totals_verified"]
        self.assertEqual(db_totals["foreign_key_errors"], 0)
        self.assertEqual(db_totals["duplicate_norm_titles"], 0)
        self.assertEqual(db_totals["papers"], 9963)
        self.assertEqual(db_totals["full_paper_inspected"], 52)
        self.assertEqual(db_totals["opportunities"], 99)
        self.assertEqual(db_totals["syntheses"], 14)

    def test_radar005_deliverables_and_exchange(self):
        import json

        repo_root = Path(__file__).resolve().parent.parent
        r5_dir = repo_root / "results" / "RADAR-005"
        self.assertTrue(r5_dir.exists(), "Missing results/RADAR-005 directory")

        expected_r5 = [
            "RADAR005_PRESERVATION_AND_REPRODUCIBILITY_AUDIT.md",
            "RADAR005_CROSS_AGENT_COMPARISON.md",
            "RADAR005_OPERATIONAL_AND_EPROCESS_AUDIT.md",
            "RADAR005_PRIMARY_LITERATURE_REVIEW.md",
            "RADAR005_UNIFIED_CLAIM_EVIDENCE_REVIEW.md",
        ]
        for fn in expected_r5:
            path = r5_dir / fn
            self.assertTrue(path.exists(), f"Missing RADAR-005 deliverable: {fn}")
            self.assertGreater(path.stat().st_size, 2000, f"Suspiciously small RADAR-005 deliverable: {fn}")

        ex_dir = repo_root / "research" / "icml27_exchange" / "neon"
        status = json.loads((ex_dir / "STATUS.json").read_text(encoding="utf-8"))
        self.assertEqual(status["campaign"], "ICML27-LH001")
        self.assertEqual(status["review_campaign"], "RADAR-005")
        self.assertEqual(status["review"], "completed")
        self.assertTrue(status["private_manuscripts_excluded"])

        review = json.loads((ex_dir / "reviews" / "NEON-0004.json").read_text(encoding="utf-8"))
        self.assertEqual(review["message_id"], "NEON-0004")
        self.assertEqual(set(review["in_response_to"]), {"ASTRA-0001", "ASTRA-0002", "ASTRA-0003"})
        self.assertEqual(review["audited_astra_commit"], "cc415a9d33e1ad318be8369a49165c567080a95f")
        self.assertEqual(review["preserved_neon_experimental_commit"], "73e2859a03e4f8aa3ac9df09871a4d3cc83ff609")

        idx_lines = (ex_dir / "INDEX.jsonl").read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(len(idx_lines), 1)
        self.assertEqual(json.loads(idx_lines[0])["message_id"], "NEON-0004")


if __name__ == "__main__":
    unittest.main()


