"""Command-line interface for Research Radar."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .embeddings import compute_view_projection
from .feedback import build_chronological_snapshot, record_human_feedback
from .reporting import render_research_map_html
from .storage import RadarStore


DEFAULT_DB = "data/indexes/research_radar.sqlite"


def cmd_status(args: argparse.Namespace) -> None:
    store = RadarStore(args.db)
    stats = store.stats()
    print(json.dumps({"database": args.db, "counts": stats}, indent=2))
    store.close()


def cmd_feedback(args: argparse.Namespace) -> None:
    store = RadarStore(args.db)
    labels = [x.strip() for x in args.label.split(",") if x.strip()]
    rec = record_human_feedback(
        store=store,
        decision_log_path=args.decision_log,
        labels=labels,
        reason=args.reason,
        opportunity_id=args.opportunity,
        paper_id=args.paper,
        delayed_outcome=args.delayed_outcome,
        reviewer=args.reviewer,
    )
    print(json.dumps(rec, indent=2))
    store.close()


def cmd_snapshot(args: argparse.Namespace) -> None:
    store = RadarStore(args.db)
    snap = build_chronological_snapshot(store, args.boundary)
    print(json.dumps({k: v for k, v in snap.items() if k != "events_by_paper"}, indent=2))
    store.close()


def cmd_build_map(args: argparse.Namespace) -> None:
    store = RadarStore(args.db)
    opp_rows = store.conn.execute("SELECT card_json FROM opportunities ORDER BY opportunity_id").fetchall()
    papers_payload = []
    for row in opp_rows:
        card = json.loads(row["card_json"])
        pid = card["paper_id"]
        prow = store.conn.execute("SELECT abstract, raw_metadata_json FROM papers WHERE paper_id = ?", (pid,)).fetchone()
        rrow = store.conn.execute("SELECT * FROM representations WHERE paper_id = ?", (pid,)).fetchone()
        erows = store.conn.execute("SELECT * FROM paper_events WHERE paper_id = ? ORDER BY event_timestamp_end", (pid,)).fetchall()
        card["abstract"] = prow["abstract"] if prow else ""
        card["representation"] = dict(rrow) if rrow else {}
        card["events"] = [dict(e) for e in erows]
        papers_payload.append(card)

    views = {
        "research_question": [f"{p['scientific_problem']} {(p.get('representation') or {}).get('research_question','')}" for p in papers_payload],
        "methodology": [f"{p['method']} {(p.get('representation') or {}).get('methodology','')} {(p.get('representation') or {}).get('transferable_component','')}" for p in papers_payload],
        "failure_mechanism": [f"{p['alternative_interpretation']} {(p.get('representation') or {}).get('failure_mechanism','')}" for p in papers_payload],
        "measurement": [f"{(p.get('representation') or {}).get('measurement_observed','')} {(p.get('representation') or {}).get('measurement_latent','')} {(p.get('representation') or {}).get('measurement_assumptions','')}" for p in papers_payload],
        "full_scientific": [f"{p['title']} {p.get('abstract','')} {p['scientific_problem']} {p['method']}" for p in papers_payload],
    }

    view_clusters = {}
    for p in papers_payload:
        p["coords"] = {}
        p["clusters"] = {}
    for vname, texts in views.items():
        proj = compute_view_projection(texts, n_components=24, n_clusters=min(8, max(2, len(texts) // 5)))
        view_clusters[vname] = proj["cluster_terms"]
        for i, p in enumerate(papers_payload):
            p["coords"][vname] = proj["coords"][i]
            p["clusters"][vname] = proj["clusters"][i]

    edge_rows = store.conn.execute(
        "SELECT * FROM graph_edges WHERE relation_type = 'cross_domain_bridge'"
    ).fetchall()
    bridges = []
    for er in edge_rows:
        meta = json.loads(er["metadata_json"] or "{}")
        bridges.append(
            {
                "bridge_id": er["edge_id"],
                "source_paper_id": er["source_node_id"],
                "target_paper_id": er["target_node_id"],
                "source_domain": meta.get("source_domain", ""),
                "target_domain": meta.get("target_domain", ""),
                "structural_isomorphism": meta.get("structural_isomorphism", ""),
                "explanation": er["explanation"],
                "provenance": er["provenance"],
            }
        )

    ws_rows = store.conn.execute("SELECT workshop_id, name, conference, year FROM workshops").fetchall()
    syn_rows = store.conn.execute("SELECT synthesis_id, title FROM syntheses").fetchall()
    total_corpus = store.conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]

    payload = {
        "meta": {"campaign": "RADAR-001", "total_indexed_corpus": total_corpus},
        "papers": papers_payload,
        "bridges": bridges,
        "view_clusters": view_clusters,
        "workshops": [dict(w) for w in ws_rows],
        "syntheses": [dict(s) for s in syn_rows],
    }
    out_path = render_research_map_html(payload, args.output)
    print(f"Wrote interactive research map to {out_path} ({len(papers_payload)} papers, {len(bridges)} bridges)")
    store.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="research-radar", description="Research Radar Discovery CLI")
    parser.add_argument("--db", default=DEFAULT_DB, help="Path to SQLite knowledge graph DB")
    sub = parser.add_subparsers(dest="command", required=True)

    p_stat = sub.add_parser("status", help="Show persistent database counts")
    p_stat.set_defaults(func=cmd_status)

    p_map = sub.add_parser("build-map", help="Generate standalone interactive HTML research map")
    p_map.add_argument("--output", default="results/RADAR-001/research_map.html")
    p_map.set_defaults(func=cmd_build_map)

    p_fb = sub.add_parser("feedback", help="Record human usefulness feedback")
    p_fb.add_argument("--opportunity", default=None)
    p_fb.add_argument("--paper", default=None)
    p_fb.add_argument("--label", required=True, help="Comma-separated labels from USEFULNESS_LABELS")
    p_fb.add_argument("--reason", required=True)
    p_fb.add_argument("--delayed-outcome", default=None)
    p_fb.add_argument("--reviewer", default="Karim Ghandour")
    p_fb.add_argument("--decision-log", default="research/DECISION_LOG.jsonl")
    p_fb.set_defaults(func=cmd_feedback)

    p_snap = sub.add_parser("snapshot", help="Check Williams temporal-admissibility event snapshot at boundary T")
    p_snap.add_argument("--boundary", required=True, help="ISO timestamp boundary e.g. 2026-12-11T00:00:00Z")
    p_snap.set_defaults(func=cmd_snapshot)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
