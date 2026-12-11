"""Standalone interactive HTML Research Landscape Map generator (Prompt Section 16).

Generates a self-contained, zero-server portable HTML interface supporting:
- Multi-view semantic layouts (Research Questions, Methodologies, Failure Mechanisms,
  Measurement Frameworks, Full Scientific, Domain/Relevance view)
- Inspectable cross-domain bridge overlays with written structural explanations
- Paper detail drawer with abstract, extracted representations, 0-4 qualification scores,
  opportunity card, discovery timeline events, and interactive feedback JSON export
- Research opportunity dashboard views (Direct, Cross-Domain, Contradictions, ICML Track A,
  Workshops, Code Available, Pareto Frontier)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Research Radar — RADAR-001 Interactive Scientific Landscape</title>
<style>
  :root {
    --bg: #0f172a;
    --panel: #1e293b;
    --panel2: #0b1220;
    --border: #334155;
    --text: #e2e8f0;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --amber: #f59e0b;
    --emerald: #10b981;
    --rose: #f43f5e;
    --violet: #a78bfa;
    --cyan: #22d3ee;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--text); height: 100vh; display: flex; flex-direction: column; overflow: hidden;
  }
  header {
    background: var(--panel2); border-bottom: 1px solid var(--border);
    padding: 10px 18px; display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  }
  header h1 { margin: 0; font-size: 16px; letter-spacing: 0.3px; color: #f8fafc; }
  header .sub { font-size: 12px; color: var(--muted); }
  .controls { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
  select, input[type="text"], button {
    background: var(--panel); color: var(--text); border: 1px solid var(--border);
    border-radius: 6px; padding: 6px 10px; font-size: 12px; cursor: pointer;
  }
  input[type="text"] { cursor: text; width: 190px; }
  button:hover, select:hover { border-color: var(--accent); }
  button.active { background: #0369a1; border-color: var(--accent); color: #fff; }
  .main { display: grid; grid-template-columns: 290px 1fr 410px; flex: 1; min-height: 0; }
  .sidebar {
    background: var(--panel2); border-right: 1px solid var(--border); display: flex; flex-direction: column; min-height: 0;
  }
  .tabs { display: flex; flex-wrap: wrap; gap: 4px; padding: 8px; border-bottom: 1px solid var(--border); }
  .tab {
    font-size: 11px; padding: 4px 7px; border-radius: 4px; background: var(--panel); border: 1px solid var(--border);
    color: var(--muted); cursor: pointer;
  }
  .tab.active { background: #0369a1; color: #fff; border-color: var(--accent); }
  .list { overflow-y: auto; flex: 1; padding: 6px; }
  .item {
    padding: 8px 9px; margin-bottom: 6px; border-radius: 6px; background: var(--panel);
    border: 1px solid transparent; cursor: pointer; transition: border-color 0.15s;
  }
  .item:hover { border-color: var(--accent); }
  .item.selected { border-color: var(--amber); background: #26354d; }
  .item .t { font-size: 12px; font-weight: 600; line-height: 1.3; margin-bottom: 4px; }
  .item .meta { font-size: 11px; color: var(--muted); display: flex; gap: 6px; flex-wrap: wrap; }
  .badge {
    display: inline-block; font-size: 10px; padding: 1px 6px; border-radius: 999px; font-weight: 600;
  }
  .b-direct { background: #0ea5e933; color: #38bdf8; }
  .b-adjacent { background: #a78bfa33; color: #c4b5fd; }
  .b-cross { background: #10b98133; color: #34d399; }
  .b-workshop { background: #f59e0b33; color: #fbbf24; }
  .b-contra { background: #f43f5e33; color: #fb7185; }
  .b-tracka { background: #eab30833; color: #fde047; border: 1px solid #eab30866; }
  .b-pareto { background: #22d3ee22; color: #67e8f9; border: 1px solid #22d3ee55; }
  .canvas-wrap { position: relative; display: flex; flex-direction: column; min-height: 0; background: #09101d; }
  .map-bar {
    padding: 7px 12px; background: var(--panel2); border-bottom: 1px solid var(--border);
    display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; font-size: 11px; color: var(--muted);
  }
  .caveat { color: #fbbf24; font-size: 11px; }
  svg#map { width: 100%; flex: 1; display: block; }
  .legend {
    position: absolute; bottom: 10px; left: 12px; background: rgba(15,23,42,0.92);
    border: 1px solid var(--border); border-radius: 6px; padding: 7px 10px; font-size: 11px;
    display: flex; gap: 10px; flex-wrap: wrap; max-width: 92%;
  }
  .leg-item { display: flex; align-items: center; gap: 5px; }
  .dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
  .detail {
    background: var(--panel2); border-left: 1px solid var(--border); overflow-y: auto; padding: 14px 16px; font-size: 12.5px; line-height: 1.5;
  }
  .detail h2 { margin: 0 0 6px 0; font-size: 15px; color: #f8fafc; line-height: 1.3; }
  .detail h3 { margin: 14px 0 5px 0; font-size: 12px; text-transform: uppercase; letter-spacing: 0.6px; color: var(--accent); border-bottom: 1px solid var(--border); padding-bottom: 3px; }
  .detail a { color: var(--accent); text-decoration: none; }
  .detail a:hover { text-decoration: underline; }
  .score-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin: 8px 0; }
  .score-box { background: var(--panel); padding: 6px 8px; border-radius: 6px; border: 1px solid var(--border); }
  .score-box .k { font-size: 10px; color: var(--muted); text-transform: uppercase; }
  .score-box .v { font-size: 15px; font-weight: 700; color: #f8fafc; }
  .bridge-card {
    background: #132a27; border: 1px solid #10b98166; border-radius: 6px; padding: 8px 10px; margin-bottom: 8px; font-size: 12px;
  }
  .timeline-row { font-size: 11.5px; padding: 4px 0; border-bottom: 1px dashed #1e293b; color: #cbd5e1; }
  .fb-row { display: flex; gap: 5px; flex-wrap: wrap; margin-top: 6px; }
  .fb-btn { font-size: 11px; padding: 4px 8px; }
  .fb-btn.marked { background: #059669; border-color: #34d399; color: #fff; }
  .tooltip {
    position: absolute; pointer-events: none; background: rgba(15,23,42,0.96); border: 1px solid var(--accent);
    border-radius: 6px; padding: 8px 10px; font-size: 11.5px; max-width: 300px; display: none; z-index: 20;
    box-shadow: 0 8px 24px rgba(0,0,0,0.45);
  }
  .cluster-label { font-size: 10px; fill: #94a3b8; font-weight: 600; pointer-events: none; opacity: 0.78; }
</style>
</head>
<body>
<header>
  <div>
    <h1>Research Radar — RADAR-001 Scientific Landscape</h1>
    <div class="sub" id="summary-stats">Loading campaign dataset...</div>
  </div>
  <div class="controls">
    <label style="font-size:12px;color:#94a3b8">Map View:</label>
    <select id="view-select">
      <option value="research_question">Research Questions</option>
      <option value="methodology">Methodologies</option>
      <option value="failure_mechanism">Failure Mechanisms</option>
      <option value="measurement">Measurement Frameworks</option>
      <option value="full_scientific">Full Scientific Text</option>
      <option value="domain_relevance">Relevance × Transferability Grid</option>
    </select>
    <button id="toggle-bridges" class="active">Cross-Domain Bridges: ON</button>
    <input type="text" id="search-box" placeholder="Filter title, author, theme..." />
    <button id="export-fb">Export Feedback JSON</button>
  </div>
</header>

<div class="main">
  <aside class="sidebar">
    <div class="tabs" id="dashboard-tabs">
      <div class="tab active" data-filter="all">All</div>
      <div class="tab" data-filter="direct_safety_and_predictive">Direct</div>
      <div class="tab" data-filter="cross_domain_transfer">Cross-Domain</div>
      <div class="tab" data-filter="adjacent_ml_methodologies">Adjacent ML</div>
      <div class="tab" data-filter="workshops_and_emerging">Workshops</div>
      <div class="tab" data-filter="contradictory_and_foundational">Contradictions</div>
      <div class="tab" data-filter="track_a">ICML Track A</div>
      <div class="tab" data-filter="code">Has Code</div>
      <div class="tab" data-filter="pareto">Pareto Frontier</div>
      <div class="tab" data-filter="deep_reading">Deep Reading</div>
    </div>
    <div class="list" id="paper-list"></div>
  </aside>

  <section class="canvas-wrap">
    <div class="map-bar">
      <span id="view-desc">Showing 2D cosine-preserving projection of extracted research questions.</span>
      <span class="caveat">⚠ Note: 2D projected distances are approximate; visual proximity does not imply scientific equivalence.</span>
    </div>
    <svg id="map" viewBox="0 0 900 620" preserveAspectRatio="xMidYMid meet"></svg>
    <div class="tooltip" id="tooltip"></div>
    <div class="legend">
      <div class="leg-item"><span class="dot" style="background:#38bdf8"></span>Direct Safety & Predictive</div>
      <div class="leg-item"><span class="dot" style="background:#a78bfa"></span>Adjacent ML</div>
      <div class="leg-item"><span class="dot" style="background:#10b981"></span>Cross-Domain Transfer</div>
      <div class="leg-item"><span class="dot" style="background:#f59e0b"></span>Workshops & Emerging</div>
      <div class="leg-item"><span class="dot" style="background:#f43f5e"></span>Contradictions & Foundational</div>
      <div class="leg-item"><span style="display:inline-block;width:16px;height:2px;background:#34d399;border-top:2px dashed #34d399"></span>Cross-Domain Bridge</div>
    </div>
  </section>

  <aside class="detail" id="detail-panel">
    <h2>Select a paper or cross-domain bridge</h2>
    <p style="color:#94a3b8">Click any node on the map or any card on the left to inspect its abstract, extracted scientific representation, 0–4 qualification scores, structured Research Opportunity Card, cross-domain bridges, scholarly event timeline, and feedback controls.</p>
  </aside>
</div>

<script>
const DATA = __DATA_JSON__;

const CAT_COLORS = {
  direct_safety_and_predictive: "#38bdf8",
  adjacent_ml_methodologies: "#a78bfa",
  cross_domain_transfer: "#10b981",
  workshops_and_emerging: "#f59e0b",
  contradictory_and_foundational: "#f43f5e"
};

const CAT_BADGE = {
  direct_safety_and_predictive: ["b-direct", "Direct"],
  adjacent_ml_methodologies: ["b-adjacent", "Adjacent ML"],
  cross_domain_transfer: ["b-cross", "Cross-Domain"],
  workshops_and_emerging: ["b-workshop", "Workshop"],
  contradictory_and_foundational: ["b-contra", "Contradiction/Found."]
};

const VIEW_DESC = {
  research_question: "2D cosine projection of extracted Research Questions (TF-IDF + SVD + t-SNE).",
  methodology: "2D cosine projection of extracted Methodologies & Learning Objectives.",
  failure_mechanism: "2D cosine projection of extracted Failure Mechanisms & Conditions.",
  measurement: "2D cosine projection of Measurement Models (Observed vs. Latent Quantities).",
  full_scientific: "2D cosine projection of Full Scientific Abstracts & Titles.",
  domain_relevance: "Interpretable 2D Qualification Grid: X = Direct Relevance (0-4), Y = Methodological Transferability (0-4) with jitter."
};

let currentView = "research_question";
let currentFilter = "all";
let searchQuery = "";
let showBridges = true;
let selectedId = DATA.papers.length ? DATA.papers[0].paper_id : null;
const userFeedback = {};

const paperById = Object.fromEntries(DATA.papers.map(p => [p.paper_id, p]));

document.getElementById("summary-stats").textContent =
  `${DATA.meta.total_indexed_corpus.toLocaleString()} corpus records indexed · ${DATA.papers.length} qualified papers mapped · ${DATA.bridges.length} justified cross-domain bridges · ${DATA.workshops.length} NeurIPS 2026 workshops tracked · ${DATA.syntheses.length} multi-paper syntheses`;

function matchesFilter(p) {
  if (currentFilter === "track_a" && !(p.icml_track === "track_a_manuscript_critical" || p.icml_track === "both")) return false;
  else if (currentFilter === "code" && !p.code_url) return false;
  else if (currentFilter === "pareto" && !p.pareto_optimal) return false;
  else if (currentFilter === "deep_reading" && p.scientific_priority !== "deep_reading") return false;
  else if (CAT_COLORS[currentFilter] && p.discovery_category !== currentFilter) return false;

  if (searchQuery) {
    const q = searchQuery.toLowerCase();
    const hay = [p.title, (p.authors||[]).join(" "), p.venue, p.domain, (p.epistemic_themes||[]).join(" "), p.scientific_problem, p.method].join(" ").toLowerCase();
    if (!hay.includes(q)) return false;
  }
  return true;
}

function getXY(p, idx) {
  if (currentView === "domain_relevance") {
    const s = p.scores || {};
    const jx = ((idx * 37) % 100 - 50) / 140;
    const jy = ((idx * 61) % 100 - 50) / 140;
    const x = 110 + ((s.relevance || 0) + jx) * 170;
    const y = 530 - ((s.transferability || 0) + jy) * 110;
    return [x, y];
  }
  const c = (p.coords && p.coords[currentView]) || [0, 0];
  const x = 450 + c[0] * 41;
  const y = 310 - c[1] * 28;
  return [x, y];
}

function renderList() {
  const list = document.getElementById("paper-list");
  const filtered = DATA.papers.filter(matchesFilter);
  list.innerHTML = "";
  if (!filtered.length) {
    list.innerHTML = `<div style="padding:14px;color:#94a3b8;font-size:12px">No papers match this filter.</div>`;
    return;
  }
  filtered.forEach(p => {
    const div = document.createElement("div");
    div.className = "item" + (p.paper_id === selectedId ? " selected" : "");
    const [bcls, blabel] = CAT_BADGE[p.discovery_category] || ["b-direct", p.discovery_category];
    const trackBadge = (p.icml_track === "track_a_manuscript_critical" || p.icml_track === "both") ? `<span class="badge b-tracka">ICML-A</span>` : "";
    const paretoBadge = p.pareto_optimal ? `<span class="badge b-pareto">Pareto</span>` : "";
    div.innerHTML = `
      <div class="t">${escapeHtml(p.title)}</div>
      <div class="meta">
        <span class="badge ${bcls}">${blabel}</span>
        ${trackBadge}${paretoBadge}
        <span>${escapeHtml(p.venue || "")} (${p.year || ""})</span>
      </div>`;
    div.onclick = () => { selectedId = p.paper_id; renderAll(); };
    list.appendChild(div);
  });
}

function renderMap() {
  const svg = document.getElementById("map");
  svg.innerHTML = "";
  document.getElementById("view-desc").textContent = VIEW_DESC[currentView] || "";

  const posMap = {};
  DATA.papers.forEach((p, i) => { posMap[p.paper_id] = getXY(p, i); });

  // Grid lines for Relevance x Transferability view
  if (currentView === "domain_relevance") {
    for (let v = 0; v <= 4; v++) {
      const x = 110 + v * 170;
      const y = 530 - v * 110;
      svg.insertAdjacentHTML("beforeend", `<line x1="${x}" y1="60" x2="${x}" y2="560" stroke="#1e293b" stroke-dasharray="3,4"/>`);
      svg.insertAdjacentHTML("beforeend", `<text x="${x}" y="582" text-anchor="middle" fill="#94a3b8" font-size="11">Rel ${v}</text>`);
      svg.insertAdjacentHTML("beforeend", `<line x1="80" y1="${y}" x2="840" y2="${y}" stroke="#1e293b" stroke-dasharray="3,4"/>`);
      svg.insertAdjacentHTML("beforeend", `<text x="58" y="${y+4}" text-anchor="end" fill="#94a3b8" font-size="11">Trans ${v}</text>`);
    }
  } else {
    // Cluster centroid labels
    const clInfo = (DATA.view_clusters && DATA.view_clusters[currentView]) || {};
    const buckets = {};
    DATA.papers.forEach((p, i) => {
      const cid = p.clusters && p.clusters[currentView];
      if (cid === undefined) return;
      buckets[cid] = buckets[cid] || [];
      buckets[cid].push(posMap[p.paper_id]);
    });
    Object.entries(buckets).forEach(([cid, pts]) => {
      if (pts.length < 2) return;
      const cx = pts.reduce((a, b) => a + b[0], 0) / pts.length;
      const cy = pts.reduce((a, b) => a + b[1], 0) / pts.length;
      const terms = (clInfo[cid] || []).slice(0, 3).join(" · ");
      if (terms) {
        svg.insertAdjacentHTML("beforeend", `<text x="${cx}" y="${cy - 14}" text-anchor="middle" class="cluster-label">${escapeHtml(terms)}</text>`);
      }
    });
  }

  // Draw Cross-Domain Bridges
  if (showBridges) {
    DATA.bridges.forEach(b => {
      const aPos = posMap[b.source_paper_id];
      const tPos = posMap[b.target_paper_id];
      if (!aPos || !tPos) return;
      const isFocus = (selectedId === b.source_paper_id || selectedId === b.target_paper_id);
      const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
      line.setAttribute("x1", aPos[0]); line.setAttribute("y1", aPos[1]);
      line.setAttribute("x2", tPos[0]); line.setAttribute("y2", tPos[1]);
      line.setAttribute("stroke", isFocus ? "#34d399" : "#10b98155");
      line.setAttribute("stroke-width", isFocus ? "2.6" : "1.2");
      line.setAttribute("stroke-dasharray", isFocus ? "6,3" : "3,4");
      svg.appendChild(line);
    });
  }

  // Draw Paper Nodes
  const tip = document.getElementById("tooltip");
  DATA.papers.forEach((p, idx) => {
    const visible = matchesFilter(p);
    const [x, y] = posMap[p.paper_id];
    const color = CAT_COLORS[p.discovery_category] || "#94a3b8";
    const isSel = p.paper_id === selectedId;
    const baseR = p.scientific_priority === "deep_reading" ? 7.5 : (p.pareto_optimal ? 6.5 : 5.2);

    const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
    g.style.cursor = "pointer";
    if (isSel) {
      const ring = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      ring.setAttribute("cx", x); ring.setAttribute("cy", y); ring.setAttribute("r", baseR + 5);
      ring.setAttribute("fill", "none"); ring.setAttribute("stroke", "#fbbf24"); ring.setAttribute("stroke-width", "2.2");
      g.appendChild(ring);
    }
    const c = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    c.setAttribute("cx", x); c.setAttribute("cy", y); c.setAttribute("r", baseR);
    c.setAttribute("fill", color);
    c.setAttribute("fill-opacity", visible ? "0.9" : "0.15");
    c.setAttribute("stroke", isSel ? "#fff" : "#0f172a");
    c.setAttribute("stroke-width", isSel ? "1.8" : "1");
    g.appendChild(c);

    g.onmouseenter = (ev) => {
      tip.style.display = "block";
      tip.innerHTML = `<strong>${escapeHtml(p.title)}</strong><br><span style="color:#94a3b8">${escapeHtml(p.venue)} (${p.year}) · ${escapeHtml(p.original_domain)}</span><br><span style="color:#38bdf8">Priority: ${escapeHtml(p.scientific_priority)}</span>`;
      const rect = svg.getBoundingClientRect();
      tip.style.left = Math.min(rect.width - 310, Math.max(10, ev.clientX - rect.left + 14)) + "px";
      tip.style.top = Math.min(rect.height - 90, Math.max(10, ev.clientY - rect.top + 14)) + "px";
    };
    g.onmouseleave = () => { tip.style.display = "none"; };
    g.onclick = () => { selectedId = p.paper_id; renderAll(); };
    svg.appendChild(g);
  });
}

function renderDetail() {
  const el = document.getElementById("detail-panel");
  const p = paperById[selectedId];
  if (!p) return;
  const s = p.scores || {};
  const rep = p.representation || {};
  const relBridges = DATA.bridges.filter(b => b.source_paper_id === p.paper_id || b.target_paper_id === p.paper_id);
  const events = p.events || [];
  const fbLabels = [
    "worth_deep_reading", "useful_experimental_methodology", "useful_theoretical_connection",
    "worth_implementing", "interesting_background", "not_relevant"
  ];
  const curFb = userFeedback[p.paper_id] || [];

  el.innerHTML = `
    <h2>${escapeHtml(p.title)}</h2>
    <div style="color:#94a3b8;font-size:11.5px;margin-bottom:8px">
      ${escapeHtml((p.authors||[]).slice(0,6).join(", "))}${(p.authors||[]).length > 6 ? " et al." : ""}<br>
      <strong>${escapeHtml(p.venue)}</strong> (${p.year}) · Domain: ${escapeHtml(p.original_domain)}<br>
      Evidence: <code>${escapeHtml(p.evidence_status)}</code> · Feasibility: <code>${escapeHtml(p.implementation_feasibility)}</code> · Priority: <strong>${escapeHtml(p.scientific_priority)}</strong>
    </div>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:8px;font-size:12px">
      ${p.paper_url ? `<a href="${escapeAttr(p.paper_url)}" target="_blank">Primary Paper ↗</a>` : ""}
      ${p.code_url ? `<a href="${escapeAttr(p.code_url)}" target="_blank">Code / Artifact ↗</a>` : ""}
      ${p.dataset_url ? `<a href="${escapeAttr(p.dataset_url)}" target="_blank">Dataset ↗</a>` : ""}
      <span style="color:#94a3b8">ID: <code>${escapeHtml(p.opportunity_id || p.paper_id)}</code></span>
    </div>

    <div class="score-grid">
      <div class="score-box"><div class="k">Relevance</div><div class="v">${s.relevance ?? "-"}/4</div></div>
      <div class="score-box"><div class="k">Transfer</div><div class="v">${s.transferability ?? "-"}/4</div></div>
      <div class="score-box"><div class="k">Novelty</div><div class="v">${s.novelty_to_us ?? "-"}/4</div></div>
      <div class="score-box"><div class="k">Usefulness</div><div class="v">${s.scientific_usefulness ?? "-"}/4</div></div>
      <div class="score-box"><div class="k">Feasibility</div><div class="v">${s.feasibility ?? "-"}/4</div></div>
      <div class="score-box"><div class="k">Contradiction</div><div class="v">${s.contradictory_value ?? "-"}/4</div></div>
    </div>

    <h3>Research Opportunity Card</h3>
    <p><strong>Scientific Problem:</strong> ${escapeHtml(p.scientific_problem)}</p>
    <p><strong>Method:</strong> ${escapeHtml(p.method)}</p>
    <p><strong>Reported Contribution:</strong> ${escapeHtml(p.reported_contribution)}</p>
    <p><strong>Structural Connection to EPISTEMIC:</strong> ${escapeHtml(p.connection_to_our_research)}</p>
    <p><strong>Transfer Hypothesis:</strong> ${escapeHtml(p.transfer_hypothesis)}</p>
    <p><strong>Proposed Minimal Experiment (Unexecuted):</strong> ${escapeHtml(p.proposed_minimal_experiment)}</p>
    <p><strong>Alternative Interpretation / Failure Mode:</strong> ${escapeHtml(p.alternative_interpretation)}</p>

    <h3>Multidimensional Representation</h3>
    <p><strong>Research Question:</strong> ${escapeHtml(rep.research_question || p.scientific_problem)}</p>
    <p><strong>Measurement Model:</strong> Observed: ${escapeHtml(rep.measurement_observed || "—")} | Latent: ${escapeHtml(rep.measurement_latent || "—")}</p>
    <p><strong>Failure Mechanism:</strong> ${escapeHtml(rep.failure_mechanism || "—")}</p>
    <p><strong>Transferable Component:</strong> ${escapeHtml(rep.transferable_component || "—")}</p>

    ${relBridges.length ? `<h3>Cross-Domain Bridges (${relBridges.length})</h3>` + relBridges.map(b => `
      <div class="bridge-card">
        <strong>${escapeHtml(b.source_domain)} ↔ ${escapeHtml(b.target_domain)}</strong> (${escapeHtml(b.provenance)})<br>
        <em>${escapeHtml(b.structural_isomorphism)}</em><br>
        ${escapeHtml(b.explanation)}
      </div>`).join("") : ""}

    <h3>Abstract</h3>
    <p style="color:#cbd5e1;font-size:12px">${escapeHtml(p.abstract || "Title and metadata inspected; abstract not embedded.")}</p>

    <h3>Scholarly & Discovery Timeline</h3>
    ${events.length ? events.map(ev => `<div class="timeline-row"><code>${escapeHtml(ev.event_timestamp)}</code> [${escapeHtml(ev.timestamp_precision)}] <strong>${escapeHtml(ev.event_type)}</strong> — ${escapeHtml(ev.source_id)}</div>`).join("") : `<div style="color:#94a3b8;font-size:11.5px">Discovered during RADAR-001 (2026-12-11).</div>`}

    <h3>Human Review Feedback</h3>
    <div class="fb-row">
      ${fbLabels.map(lb => `<button class="fb-btn ${curFb.includes(lb) ? "marked" : ""}" onclick="toggleFb('${escapeAttr(p.paper_id)}','${lb}')">${lb.replace(/_/g," ")}</button>`).join("")}
    </div>
  `;
}

window.toggleFb = function(pid, label) {
  userFeedback[pid] = userFeedback[pid] || [];
  const i = userFeedback[pid].indexOf(label);
  if (i >= 0) userFeedback[pid].splice(i, 1);
  else userFeedback[pid].push(label);
  renderDetail();
};

function escapeHtml(s) {
  return String(s || "").replace(/[&<>"']/g, m => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[m]));
}
function escapeAttr(s) { return escapeHtml(s); }

function renderAll() { renderList(); renderMap(); renderDetail(); }

document.getElementById("view-select").onchange = (e) => { currentView = e.target.value; renderMap(); };
document.getElementById("toggle-bridges").onclick = (e) => {
  showBridges = !showBridges;
  e.target.textContent = `Cross-Domain Bridges: ${showBridges ? "ON" : "OFF"}`;
  e.target.classList.toggle("active", showBridges);
  renderMap();
};
document.getElementById("search-box").oninput = (e) => { searchQuery = e.target.value; renderAll(); };
document.querySelectorAll("#dashboard-tabs .tab").forEach(tab => {
  tab.onclick = () => {
    document.querySelectorAll("#dashboard-tabs .tab").forEach(t => t.classList.remove("active"));
    tab.classList.add("active");
    currentFilter = tab.dataset.filter;
    renderAll();
  };
});
document.getElementById("export-fb").onclick = () => {
  const blob = new Blob([JSON.stringify({ campaign: "RADAR-001", exported_at: new Date().toISOString(), feedback: userFeedback }, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "radar001_human_feedback.json";
  a.click();
};

renderAll();
</script>
</body>
</html>
"""


def render_research_map_html(payload: dict[str, Any], output_path: str | Path) -> Path:
    """Write standalone interactive research landscape HTML using real indexed papers."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    # Prevent accidental script-tag breakout in embedded JSON
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</script>", "<\\/script>")
    html_text = HTML_TEMPLATE.replace("__DATA_JSON__", safe_json)
    out.write_text(html_text, encoding="utf-8")
    return out


RADAR003_THEMATIC_VIEWS = (
    ("theoretical_foundations", "Theoretical Foundations"),
    ("robust_experimental_design", "Robust Exp. Design"),
    ("active_sensing", "Active Sensing & Control"),
    ("model_criticism", "Model Criticism / M-Open"),
    ("partial_identification", "Partial Identification"),
    ("scientific_investigation", "Scientific Investigation"),
    ("external_validation", "External Validation"),
    ("novelty_threats", "Novelty Threats"),
    ("cross_domain_bridges", "Cross-Domain Bridges"),
)


RADAR003_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Research Radar — RADAR-003 Epistemic Foundations Landscape</title>
<style>
  :root {
    --bg: #0f172a; --panel: #1e293b; --panel2: #0b1220; --border: #334155;
    --text: #e2e8f0; --muted: #94a3b8; --accent: #38bdf8;
    --amber: #f59e0b; --emerald: #10b981; --rose: #f43f5e; --violet: #a78bfa; --cyan: #22d3ee;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--text); height: 100vh; display: flex; flex-direction: column; overflow: hidden; }
  header { background: var(--panel2); border-bottom: 1px solid var(--border);
    padding: 10px 18px; display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }
  header h1 { margin: 0; font-size: 16px; color: #f8fafc; }
  header .sub { font-size: 11.5px; color: var(--muted); }
  .controls { display: flex; gap: 7px; flex-wrap: wrap; align-items: center; }
  select, input[type="text"], button {
    background: var(--panel); color: var(--text); border: 1px solid var(--border);
    border-radius: 6px; padding: 5px 9px; font-size: 11.5px; cursor: pointer; }
  input[type="text"] { cursor: text; width: 175px; }
  button:hover, select:hover { border-color: var(--accent); }
  button.active { background: #0369a1; border-color: var(--accent); color: #fff; }
  button.active-verified { background: #0284c7; border-color: #7dd3fc; color: #fff; }
  button.active-spec { background: #065f46; border-color: #34d399; color: #fff; }
  .main { display: grid; grid-template-columns: 315px 1fr 425px; flex: 1; min-height: 0; }
  .sidebar { background: var(--panel2); border-right: 1px solid var(--border); display: flex; flex-direction: column; min-height: 0; }
  .tabs-section { padding: 6px 8px; border-bottom: 1px solid var(--border); }
  .tabs-label { font-size: 10px; text-transform: uppercase; letter-spacing: 0.6px; color: var(--muted); margin-bottom: 4px; }
  .tabs { display: flex; flex-wrap: wrap; gap: 4px; }
  .tab { font-size: 10.5px; padding: 3px 6px; border-radius: 4px; background: var(--panel);
    border: 1px solid var(--border); color: var(--muted); cursor: pointer; }
  .tab.active { background: #0369a1; color: #fff; border-color: var(--accent); }
  .tab.threat { border-color: #f43f5e66; color: #fda4af; }
  .tab.threat.active { background: #be123c; color: #fff; border-color: #fb7185; }
  .list { overflow-y: auto; flex: 1; padding: 6px; }
  .item { padding: 8px 9px; margin-bottom: 6px; border-radius: 6px; background: var(--panel);
    border: 1px solid transparent; cursor: pointer; }
  .item:hover { border-color: var(--accent); }
  .item.selected { border-color: var(--amber); background: #26354d; }
  .item .t { font-size: 12px; font-weight: 600; line-height: 1.3; margin-bottom: 4px; }
  .item .meta { font-size: 10.5px; color: var(--muted); display: flex; gap: 5px; flex-wrap: wrap; }
  .badge { display: inline-block; font-size: 9.5px; padding: 1px 6px; border-radius: 999px; font-weight: 600; }
  .b-direct { background: #0ea5e933; color: #38bdf8; }
  .b-adjacent { background: #a78bfa33; color: #c4b5fd; }
  .b-cross { background: #10b98133; color: #34d399; }
  .b-workshop { background: #f59e0b33; color: #fbbf24; }
  .b-contra { background: #f43f5e33; color: #fb7185; }
  .b-threat { background: #e11d4833; color: #fda4af; border: 1px solid #f43f5e88; }
  .b-pareto { background: #22d3ee22; color: #67e8f9; border: 1px solid #22d3ee55; }
  .b-r3 { background: #6366f133; color: #a5b4fc; border: 1px solid #818cf866; }
  .canvas-wrap { position: relative; display: flex; flex-direction: column; min-height: 0; background: #09101d; }
  .map-bar { padding: 7px 12px; background: var(--panel2); border-bottom: 1px solid var(--border);
    display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; font-size: 11px; color: var(--muted); }
  .caveat { color: #fbbf24; font-size: 11px; }
  svg#map { width: 100%; flex: 1; display: block; }
  .legend { position: absolute; bottom: 10px; left: 12px; background: rgba(15,23,42,0.94);
    border: 1px solid var(--border); border-radius: 6px; padding: 7px 10px; font-size: 10.5px;
    display: flex; gap: 10px; flex-wrap: wrap; max-width: 94%; }
  .leg-item { display: flex; align-items: center; gap: 5px; }
  .dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
  .line-solid { display:inline-block; width:18px; height:2px; background:#38bdf8; }
  .line-dash { display:inline-block; width:18px; height:0; border-top:2px dashed #34d399; }
  .detail { background: var(--panel2); border-left: 1px solid var(--border); overflow-y: auto; padding: 14px 16px; font-size: 12.5px; line-height: 1.5; }
  .detail h2 { margin: 0 0 6px 0; font-size: 15px; color: #f8fafc; line-height: 1.3; }
  .detail h3 { margin: 13px 0 5px 0; font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.6px; color: var(--accent); border-bottom: 1px solid var(--border); padding-bottom: 3px; }
  .detail a { color: var(--accent); text-decoration: none; }
  .detail a:hover { text-decoration: underline; }
  .score-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin: 8px 0; }
  .score-box { background: var(--panel); padding: 6px 8px; border-radius: 6px; border: 1px solid var(--border); }
  .score-box .k { font-size: 10px; color: var(--muted); text-transform: uppercase; }
  .score-box .v { font-size: 15px; font-weight: 700; color: #f8fafc; }
  .edge-verified { background: #0c233a; border: 1px solid #38bdf888; border-radius: 6px; padding: 8px 10px; margin-bottom: 7px; font-size: 11.5px; }
  .edge-spec { background: #132a27; border: 1px dashed #34d39988; border-radius: 6px; padding: 8px 10px; margin-bottom: 7px; font-size: 11.5px; }
  .timeline-row { font-size: 11px; padding: 4px 0; border-bottom: 1px dashed #1e293b; color: #cbd5e1; }
  .fb-row { display: flex; gap: 5px; flex-wrap: wrap; margin-top: 6px; }
  .fb-btn { font-size: 11px; padding: 4px 8px; }
  .fb-btn.marked { background: #059669; border-color: #34d399; color: #fff; }
  .tooltip { position: absolute; pointer-events: none; background: rgba(15,23,42,0.96); border: 1px solid var(--accent);
    border-radius: 6px; padding: 8px 10px; font-size: 11px; max-width: 310px; display: none; z-index: 20; }
  .cluster-label { font-size: 10px; fill: #94a3b8; font-weight: 600; pointer-events: none; opacity: 0.78; }
</style>
</head>
<body>
<header>
  <div>
    <h1>Research Radar — RADAR-003 Scientific Foundations Landscape</h1>
    <div class="sub" id="summary-stats">Loading RADAR-003 landscape...</div>
  </div>
  <div class="controls">
    <select id="view-select">
      <option value="research_question">Research Questions</option>
      <option value="methodology">Methodologies</option>
      <option value="failure_mechanism">Failure Mechanisms</option>
      <option value="measurement">Measurement Frameworks</option>
      <option value="full_scientific">Full Scientific Text</option>
      <option value="domain_relevance">Relevance × Transferability Grid</option>
    </select>
    <button id="toggle-verified" class="active-verified">Verified Citations: ON</button>
    <button id="toggle-bridges" class="active-spec">Speculative Bridges: ON</button>
    <input type="text" id="search-box" placeholder="Filter title, author, tag..." />
    <button id="export-fb">Export Feedback JSON</button>
  </div>
</header>

<div class="main">
  <aside class="sidebar">
    <div class="tabs-section">
      <div class="tabs-label">RADAR-003 Thematic Views</div>
      <div class="tabs" id="thematic-tabs">
        <div class="tab active" data-filter="all">All (84)</div>
        <div class="tab" data-filter="theoretical_foundations">Theoretical Foundations</div>
        <div class="tab" data-filter="robust_experimental_design">Robust Exp. Design</div>
        <div class="tab" data-filter="active_sensing">Active Sensing</div>
        <div class="tab" data-filter="model_criticism">Model Criticism</div>
        <div class="tab" data-filter="partial_identification">Partial ID</div>
        <div class="tab" data-filter="scientific_investigation">Scientific Investigation</div>
        <div class="tab" data-filter="external_validation">External Validation</div>
        <div class="tab threat" data-filter="novelty_threats">Novelty Threats</div>
        <div class="tab" data-filter="cross_domain_bridges">Cross-Domain Bridges</div>
      </div>
    </div>
    <div class="tabs-section">
      <div class="tabs-label">Cohort & Evidence Filters</div>
      <div class="tabs" id="cohort-tabs">
        <div class="tab" data-filter="radar003_only">RADAR-003 New</div>
        <div class="tab" data-filter="full_text">Full-Text Inspected</div>
        <div class="tab" data-filter="pareto">Pareto Frontier</div>
        <div class="tab" data-filter="code">Has Code</div>
        <div class="tab" data-filter="track_a">ICML Track A</div>
        <div class="tab" data-filter="contradictory_and_foundational">Contradictions</div>
      </div>
    </div>
    <div class="list" id="paper-list"></div>
  </aside>

  <section class="canvas-wrap">
    <div class="map-bar">
      <span id="view-desc">Showing 2D cosine-preserving projection of extracted research questions.</span>
      <span class="caveat">⚠ Solid cyan = Verified Citation/Authorship · Dashed green = Speculative Agent-Inferred Bridge · 2D proximity ≠ equivalence.</span>
    </div>
    <svg id="map" viewBox="0 0 900 620" preserveAspectRatio="xMidYMid meet"></svg>
    <div class="tooltip" id="tooltip"></div>
    <div class="legend">
      <div class="leg-item"><span class="dot" style="background:#38bdf8"></span>Direct Safety & Predictive</div>
      <div class="leg-item"><span class="dot" style="background:#a78bfa"></span>Adjacent ML</div>
      <div class="leg-item"><span class="dot" style="background:#10b981"></span>Cross-Domain Transfer</div>
      <div class="leg-item"><span class="dot" style="background:#f59e0b"></span>Workshops & Emerging</div>
      <div class="leg-item"><span class="dot" style="background:#f43f5e"></span>Contradictions / Threats</div>
      <div class="leg-item"><span class="line-solid"></span>Verified Citation / Authorship</div>
      <div class="leg-item"><span class="line-dash"></span>Speculative Transfer Bridge</div>
    </div>
  </section>

  <aside class="detail" id="detail-panel">
    <h2>Select a paper or edge</h2>
    <p style="color:#94a3b8">Click any paper node or sidebar card to inspect its verified primary evidence level, 0–4 qualification profile, verified citation links (solid), speculative transfer hypotheses (dashed), and feedback controls.</p>
  </aside>
</div>

<script>
const DATA = __DATA_JSON__;

const CAT_COLORS = {
  direct_safety_and_predictive: "#38bdf8",
  adjacent_ml_methodologies: "#a78bfa",
  cross_domain_transfer: "#10b981",
  workshops_and_emerging: "#f59e0b",
  contradictory_and_foundational: "#f43f5e"
};

const CAT_BADGE = {
  direct_safety_and_predictive: ["b-direct", "Direct"],
  adjacent_ml_methodologies: ["b-adjacent", "Adjacent ML"],
  cross_domain_transfer: ["b-cross", "Cross-Domain"],
  workshops_and_emerging: ["b-workshop", "Workshop"],
  contradictory_and_foundational: ["b-contra", "Contradiction/Found."]
};

const VIEW_DESC = {
  research_question: "2D cosine projection of extracted Research Questions (TF-IDF + SVD).",
  methodology: "2D cosine projection of extracted Methodologies & Formal Frameworks.",
  failure_mechanism: "2D cosine projection of extracted Failure Mechanisms & Blind Spots.",
  measurement: "2D cosine projection of Measurement Models (Observed vs. Latent Quantities).",
  full_scientific: "2D cosine projection of Full Scientific Abstracts & Titles.",
  domain_relevance: "Interpretable 2D Qualification Grid: X = Direct Relevance (0-4), Y = Transferability (0-4)."
};

const RADAR3_VIEWS = new Set([
  "theoretical_foundations", "robust_experimental_design", "active_sensing",
  "model_criticism", "partial_identification", "scientific_investigation",
  "external_validation", "novelty_threats", "cross_domain_bridges"
]);

let currentView = "research_question";
let currentFilter = "all";
let searchQuery = "";
let showVerified = true;
let showBridges = true;
let selectedId = DATA.papers.length ? DATA.papers[0].paper_id : null;
const userFeedback = {};

const paperById = Object.fromEntries(DATA.papers.map(p => [p.paper_id, p]));
const bridgedIds = new Set();
(DATA.bridges || []).forEach(b => { bridgedIds.add(b.source_paper_id); bridgedIds.add(b.target_paper_id); });

document.getElementById("summary-stats").textContent =
  `${DATA.meta.total_indexed_corpus.toLocaleString()} unique works · ${DATA.papers.length} opportunity cards · ${(DATA.verified_edges||[]).length} verified citation/authorship edges · ${(DATA.bridges||[]).length} speculative cross-domain bridges · ${DATA.workshops.length} workshops · ${DATA.syntheses.length} syntheses`;

function matchesFilter(p) {
  if (currentFilter === "all") {}
  else if (currentFilter === "cross_domain_bridges") {
    if (!bridgedIds.has(p.paper_id) && !(p.radar003_views || []).includes("cross_domain_bridges")) return false;
  }
  else if (RADAR3_VIEWS.has(currentFilter)) {
    if (!(p.radar003_views || []).includes(currentFilter)) return false;
  }
  else if (currentFilter === "radar003_only") { if (p.campaign !== "RADAR-003") return false; }
  else if (currentFilter === "full_text") { if (p.evidence_level !== "full_paper_inspected") return false; }
  else if (currentFilter === "track_a") { if (!(p.icml_track === "track_a_manuscript_critical" || p.icml_track === "both")) return false; }
  else if (currentFilter === "code") { if (!p.code_url) return false; }
  else if (currentFilter === "pareto") { if (!p.pareto_optimal) return false; }
  else if (CAT_COLORS[currentFilter]) { if (p.discovery_category !== currentFilter) return false; }

  if (searchQuery) {
    const q = searchQuery.toLowerCase();
    const hay = [p.title, (p.authors||[]).join(" "), p.venue, p.original_domain, (p.radar003_views||[]).join(" "), p.scientific_problem, p.method, p.opportunity_id].join(" ").toLowerCase();
    if (!hay.includes(q)) return false;
  }
  return true;
}

function getXY(p, idx) {
  if (currentView === "domain_relevance") {
    const s = p.scores || {};
    const jx = ((idx * 37) % 100 - 50) / 145;
    const jy = ((idx * 61) % 100 - 50) / 145;
    return [110 + ((s.relevance || 0) + jx) * 170, 530 - ((s.transferability || 0) + jy) * 110];
  }
  const c = (p.coords && p.coords[currentView]) || [0, 0];
  return [450 + c[0] * 41, 310 - c[1] * 28];
}

function renderList() {
  const list = document.getElementById("paper-list");
  const filtered = DATA.papers.filter(matchesFilter);
  list.innerHTML = "";
  if (!filtered.length) {
    list.innerHTML = `<div style="padding:14px;color:#94a3b8;font-size:12px">No papers match this filter.</div>`;
    return;
  }
  filtered.forEach(p => {
    const div = document.createElement("div");
    div.className = "item" + (p.paper_id === selectedId ? " selected" : "");
    const [bcls, blabel] = CAT_BADGE[p.discovery_category] || ["b-direct", p.discovery_category];
    const threatBadge = (p.radar003_views || []).includes("novelty_threats") ? `<span class="badge b-threat">Threat</span>` : "";
    const r3Badge = p.campaign === "RADAR-003" ? `<span class="badge b-r3">R3</span>` : "";
    const paretoBadge = p.pareto_optimal ? `<span class="badge b-pareto">Pareto</span>` : "";
    div.innerHTML = `
      <div class="t">${escapeHtml(p.opportunity_id)}: ${escapeHtml(p.title)}</div>
      <div class="meta">
        <span class="badge ${bcls}">${blabel}</span>
        ${r3Badge}${threatBadge}${paretoBadge}
        <span>${escapeHtml(p.venue || "")} (${p.year || ""})</span>
      </div>`;
    div.onclick = () => { selectedId = p.paper_id; renderAll(); };
    list.appendChild(div);
  });
}

function renderMap() {
  const svg = document.getElementById("map");
  svg.innerHTML = "";
  document.getElementById("view-desc").textContent = VIEW_DESC[currentView] || "";
  const posMap = {};
  DATA.papers.forEach((p, i) => { posMap[p.paper_id] = getXY(p, i); });

  if (currentView === "domain_relevance") {
    for (let v = 0; v <= 4; v++) {
      const x = 110 + v * 170, y = 530 - v * 110;
      svg.insertAdjacentHTML("beforeend", `<line x1="${x}" y1="60" x2="${x}" y2="560" stroke="#1e293b" stroke-dasharray="3,4"/>`);
      svg.insertAdjacentHTML("beforeend", `<text x="${x}" y="582" text-anchor="middle" fill="#94a3b8" font-size="11">Rel ${v}</text>`);
      svg.insertAdjacentHTML("beforeend", `<line x1="80" y1="${y}" x2="840" y2="${y}" stroke="#1e293b" stroke-dasharray="3,4"/>`);
      svg.insertAdjacentHTML("beforeend", `<text x="58" y="${y+4}" text-anchor="end" fill="#94a3b8" font-size="11">Trans ${v}</text>`);
    }
  } else {
    const clInfo = (DATA.view_clusters && DATA.view_clusters[currentView]) || {};
    const buckets = {};
    DATA.papers.forEach(p => {
      const cid = p.clusters && p.clusters[currentView];
      if (cid === undefined) return;
      (buckets[cid] = buckets[cid] || []).push(posMap[p.paper_id]);
    });
    Object.entries(buckets).forEach(([cid, pts]) => {
      if (pts.length < 2) return;
      const cx = pts.reduce((a, b) => a + b[0], 0) / pts.length;
      const cy = pts.reduce((a, b) => a + b[1], 0) / pts.length;
      const terms = (clInfo[cid] || []).slice(0, 3).join(" · ");
      if (terms) svg.insertAdjacentHTML("beforeend", `<text x="${cx}" y="${cy - 14}" text-anchor="middle" class="cluster-label">${escapeHtml(terms)}</text>`);
    });
  }

  // 1. Verified Citation / Authorship Edges (SOLID CYAN)
  if (showVerified) {
    (DATA.verified_edges || []).forEach(e => {
      const aPos = posMap[e.source_paper_id], tPos = posMap[e.target_paper_id];
      if (!aPos || !tPos) return;
      const isFocus = (selectedId === e.source_paper_id || selectedId === e.target_paper_id);
      const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
      line.setAttribute("x1", aPos[0]); line.setAttribute("y1", aPos[1]);
      line.setAttribute("x2", tPos[0]); line.setAttribute("y2", tPos[1]);
      line.setAttribute("stroke", isFocus ? "#38bdf8" : "#38bdf844");
      line.setAttribute("stroke-width", isFocus ? "2.6" : "1.3");
      svg.appendChild(line);
    });
  }

  // 2. Speculative / Agent-Inferred Cross-Domain Bridges (DASHED EMERALD)
  if (showBridges) {
    (DATA.bridges || []).forEach(b => {
      const aPos = posMap[b.source_paper_id], tPos = posMap[b.target_paper_id];
      if (!aPos || !tPos) return;
      const isFocus = (selectedId === b.source_paper_id || selectedId === b.target_paper_id);
      const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
      line.setAttribute("x1", aPos[0]); line.setAttribute("y1", aPos[1]);
      line.setAttribute("x2", tPos[0]); line.setAttribute("y2", tPos[1]);
      line.setAttribute("stroke", isFocus ? "#34d399" : "#10b98144");
      line.setAttribute("stroke-width", isFocus ? "2.5" : "1.1");
      line.setAttribute("stroke-dasharray", "5,4");
      svg.appendChild(line);
    });
  }

  const tip = document.getElementById("tooltip");
  DATA.papers.forEach(p => {
    const visible = matchesFilter(p);
    const [x, y] = posMap[p.paper_id];
    const color = CAT_COLORS[p.discovery_category] || "#94a3b8";
    const isSel = p.paper_id === selectedId;
    const isThreat = (p.radar003_views || []).includes("novelty_threats");
    const baseR = p.evidence_level === "full_paper_inspected" ? 7.2 : (p.pareto_optimal ? 6.2 : 5.0);

    const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
    g.style.cursor = "pointer";
    if (isThreat && visible) {
      const thRing = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      thRing.setAttribute("cx", x); thRing.setAttribute("cy", y); thRing.setAttribute("r", baseR + 2.8);
      thRing.setAttribute("fill", "none"); thRing.setAttribute("stroke", "#fb7185"); thRing.setAttribute("stroke-width", "1.4");
      g.appendChild(thRing);
    }
    if (isSel) {
      const ring = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      ring.setAttribute("cx", x); ring.setAttribute("cy", y); ring.setAttribute("r", baseR + 5.5);
      ring.setAttribute("fill", "none"); ring.setAttribute("stroke", "#fbbf24"); ring.setAttribute("stroke-width", "2.2");
      g.appendChild(ring);
    }
    const c = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    c.setAttribute("cx", x); c.setAttribute("cy", y); c.setAttribute("r", baseR);
    c.setAttribute("fill", color);
    c.setAttribute("fill-opacity", visible ? "0.92" : "0.14");
    c.setAttribute("stroke", isSel ? "#fff" : "#0f172a");
    c.setAttribute("stroke-width", isSel ? "1.8" : "1");
    g.appendChild(c);

    g.onmouseenter = (ev) => {
      tip.style.display = "block";
      tip.innerHTML = `<strong>${escapeHtml(p.opportunity_id)}: ${escapeHtml(p.title)}</strong><br><span style="color:#94a3b8">${escapeHtml(p.venue)} (${p.year}) · ${escapeHtml(p.evidence_level)}</span><br><span style="color:#38bdf8">Views: ${escapeHtml((p.radar003_views||[]).join(", ") || "general")}</span>`;
      const rect = svg.getBoundingClientRect();
      tip.style.left = Math.min(rect.width - 320, Math.max(10, ev.clientX - rect.left + 14)) + "px";
      tip.style.top = Math.min(rect.height - 95, Math.max(10, ev.clientY - rect.top + 14)) + "px";
    };
    g.onmouseleave = () => { tip.style.display = "none"; };
    g.onclick = () => { selectedId = p.paper_id; renderAll(); };
    svg.appendChild(g);
  });
}

function renderDetail() {
  const el = document.getElementById("detail-panel");
  const p = paperById[selectedId];
  if (!p) return;
  const s = p.scores || {};
  const rep = p.representation || {};
  const relVerified = (DATA.verified_edges || []).filter(e => e.source_paper_id === p.paper_id || e.target_paper_id === p.paper_id);
  const relBridges = (DATA.bridges || []).filter(b => b.source_paper_id === p.paper_id || b.target_paper_id === p.paper_id);
  const events = p.events || [];
  const fbLabels = ["worth_deep_reading", "useful_experimental_methodology", "useful_theoretical_connection", "worth_implementing", "interesting_background", "not_relevant"];
  const curFb = userFeedback[p.paper_id] || [];

  el.innerHTML = `
    <h2>${escapeHtml(p.opportunity_id)}: ${escapeHtml(p.title)}</h2>
    <div style="color:#94a3b8;font-size:11.5px;margin-bottom:8px">
      ${escapeHtml((p.authors||[]).slice(0,6).join(", "))}${(p.authors||[]).length > 6 ? " et al." : ""}<br>
      <strong>${escapeHtml(p.venue)}</strong> (${p.year}) · Domain: ${escapeHtml(p.original_domain)}<br>
      Evidence: <code>${escapeHtml(p.evidence_level)}</code> · Campaign: <code>${escapeHtml(p.campaign || "RADAR-001/002")}</code> · Priority: <strong>${escapeHtml(p.scientific_priority)}</strong>
    </div>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:8px;font-size:12px">
      ${p.paper_url ? `<a href="${escapeAttr(p.paper_url)}" target="_blank">Primary Paper ↗</a>` : ""}
      ${p.code_url ? `<a href="${escapeAttr(p.code_url)}" target="_blank">Code / Artifact ↗</a>` : ""}
      ${p.dataset_url ? `<a href="${escapeAttr(p.dataset_url)}" target="_blank">Dataset ↗</a>` : ""}
    </div>
    <div class="score-grid">
      <div class="score-box"><div class="k">Relevance</div><div class="v">${s.relevance ?? "-"}/4</div></div>
      <div class="score-box"><div class="k">Transfer</div><div class="v">${s.transferability ?? "-"}/4</div></div>
      <div class="score-box"><div class="k">Novelty</div><div class="v">${s.novelty_to_us ?? "-"}/4</div></div>
      <div class="score-box"><div class="k">Usefulness</div><div class="v">${s.scientific_usefulness ?? "-"}/4</div></div>
      <div class="score-box"><div class="k">Feasibility</div><div class="v">${s.feasibility ?? "-"}/4</div></div>
      <div class="score-box"><div class="k">Contradiction</div><div class="v">${s.contradictory_value ?? "-"}/4</div></div>
    </div>

    <h3>Research Opportunity Card</h3>
    <p><strong>Scientific Problem:</strong> ${escapeHtml(p.scientific_problem)}</p>
    <p><strong>Method:</strong> ${escapeHtml(p.method)}</p>
    <p><strong>Reported Contribution:</strong> ${escapeHtml(p.reported_contribution)}</p>
    <p><strong>Connection to EPISTEMIC:</strong> ${escapeHtml(p.connection_to_our_research)}</p>
    <p><strong>Transfer Hypothesis (Speculative):</strong> ${escapeHtml(p.transfer_hypothesis)}</p>
    <p><strong>Proposed Minimal Experiment (Unexecuted):</strong> ${escapeHtml(p.proposed_minimal_experiment)}</p>
    <p><strong>Alternative Interpretation / Failure Mode:</strong> ${escapeHtml(p.alternative_interpretation)}</p>

    ${relVerified.length ? `<h3>Verified Citation / Authorship Edges (${relVerified.length}) — Solid Cyan</h3>` + relVerified.map(e => `
      <div class="edge-verified">
        <strong>[${escapeHtml(e.provenance)}]</strong> ${escapeHtml(e.relation_type)}: <code>${escapeHtml(e.source_paper_id)}</code> → <code>${escapeHtml(e.target_paper_id)}</code><br>
        ${escapeHtml(e.explanation)}
      </div>`).join("") : ""}

    ${relBridges.length ? `<h3>Speculative Transfer-Hypothesis Bridges (${relBridges.length}) — Dashed Green</h3>` + relBridges.map(b => `
      <div class="edge-spec">
        <strong>[agent_inferred_conceptual]</strong> ${escapeHtml(b.source_domain)} ↔ ${escapeHtml(b.target_domain)}<br>
        <em>${escapeHtml(b.structural_isomorphism)}</em><br>
        ${escapeHtml(b.explanation)}
      </div>`).join("") : ""}

    <h3>Multidimensional Representation</h3>
    <p><strong>Measurement Model:</strong> Observed: ${escapeHtml(rep.measurement_observed || "—")} | Latent: ${escapeHtml(rep.measurement_latent || "—")}</p>
    <p><strong>Failure Mechanism:</strong> ${escapeHtml(rep.failure_mechanism || "—")}</p>

    <h3>Scholarly Timeline</h3>
    ${events.length ? events.map(ev => `<div class="timeline-row"><code>${escapeHtml(ev.event_timestamp)}</code> [${escapeHtml(ev.timestamp_precision)}] <strong>${escapeHtml(ev.event_type)}</strong> — ${escapeHtml(ev.source_id)}</div>`).join("") : `<div style="color:#94a3b8;font-size:11px">Indexed in Research Radar.</div>`}

    <h3>Human Review Feedback (Unfilled — Awaiting PI)</h3>
    <div class="fb-row">
      ${fbLabels.map(lb => `<button class="fb-btn ${curFb.includes(lb) ? "marked" : ""}" onclick="toggleFb('${escapeAttr(p.paper_id)}','${lb}')">${lb.replace(/_/g," ")}</button>`).join("")}
    </div>
  `;
}

window.toggleFb = function(pid, label) {
  userFeedback[pid] = userFeedback[pid] || [];
  const i = userFeedback[pid].indexOf(label);
  if (i >= 0) userFeedback[pid].splice(i, 1); else userFeedback[pid].push(label);
  renderDetail();
};
function escapeHtml(s) { return String(s || "").replace(/[&<>"']/g, m => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[m])); }
function escapeAttr(s) { return escapeHtml(s); }
function renderAll() { renderList(); renderMap(); renderDetail(); }

document.getElementById("view-select").onchange = (e) => { currentView = e.target.value; renderMap(); };
document.getElementById("toggle-verified").onclick = (e) => {
  showVerified = !showVerified;
  e.target.textContent = `Verified Citations: ${showVerified ? "ON" : "OFF"}`;
  e.target.classList.toggle("active-verified", showVerified);
  renderMap();
};
document.getElementById("toggle-bridges").onclick = (e) => {
  showBridges = !showBridges;
  e.target.textContent = `Speculative Bridges: ${showBridges ? "ON" : "OFF"}`;
  e.target.classList.toggle("active-spec", showBridges);
  renderMap();
};
document.getElementById("search-box").oninput = (e) => { searchQuery = e.target.value; renderAll(); };
document.querySelectorAll(".sidebar .tab").forEach(tab => {
  tab.onclick = () => {
    document.querySelectorAll(".sidebar .tab").forEach(t => t.classList.remove("active"));
    tab.classList.add("active");
    currentFilter = tab.dataset.filter;
    renderAll();
  };
});
document.getElementById("export-fb").onclick = () => {
  const blob = new Blob([JSON.stringify({ campaign: "RADAR-003", exported_at: new Date().toISOString(), feedback: userFeedback }, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = "radar003_human_feedback.json"; a.click();
};
renderAll();
</script>
</body>
</html>
"""


def render_radar003_research_map_html(payload: dict[str, Any], output_path: str | Path) -> Path:
    """Write RADAR-003 standalone interactive research landscape HTML.

    Includes all 9 RADAR-003 thematic filter views and visually separates verified
    citation/authorship edges (solid cyan) from speculative agent-inferred transfer
    bridges (dashed green). Preserves RADAR-001's render_research_map_html untouched.
    """
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</script>", "<\\/script>")
    html_text = RADAR003_HTML_TEMPLATE.replace("__DATA_JSON__", safe_json)
    out.write_text(html_text, encoding="utf-8")
    return out

