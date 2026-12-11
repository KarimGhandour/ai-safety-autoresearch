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


if __name__ == "__main__":
    unittest.main()
