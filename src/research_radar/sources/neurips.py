"""Official NeurIPS 2026 bulk metadata loader and selective abstract fetcher."""

from __future__ import annotations

import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import requests

from ..normalization import canonical_paper_id, extract_openreview_id


NEURIPS_BULK_URL = "https://neurips.cc/static/virtual/data/neurips-2026-orals-posters.json"


def _infer_track(sourceurl: str, decision: str) -> str:
    su = (sourceurl or "").lower()
    if "evaluations_and_datasets" in su or "datasets_and_benchmarks" in su:
        return "Evaluations & Datasets Track"
    if "position_paper" in su:
        return "Position Paper Track"
    if "journal" in su:
        return "Journal Track"
    if "competition" in su:
        return "Competition Track"
    if "creative" in su:
        return "Creative AI Track"
    return "Main Conference"


def load_neurips_2026_bulk(cache_path: str | Path = "data/cache/neurips-2026-orals-posters.json") -> list[dict[str, Any]]:
    """Load and normalize the official NeurIPS 2026 virtual orals/posters feed."""
    p = Path(cache_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        resp = requests.get(NEURIPS_BULK_URL, headers={"User-Agent": "ResearchRadar/0.1"}, timeout=45)
        resp.raise_for_status()
        p.write_bytes(resp.content)

    with p.open("r", encoding="utf-8") as f:
        data = json.load(f)
    rows = data["results"] if isinstance(data, dict) and "results" in data else data
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    normalized: list[dict[str, Any]] = []
    for r in rows:
        title = (r.get("name") or "").strip()
        if not title:
            continue
        authors = [a.get("fullname", "").strip() for a in (r.get("authors") or []) if a.get("fullname")]
        affils = list(dict.fromkeys(
            a.get("institution", "").strip() for a in (r.get("authors") or []) if a.get("institution")
        ))
        nid = str(r.get("id", ""))
        paper_url = r.get("paper_url") or (f"https://neurips.cc{r.get('virtualsite_url')}" if r.get("virtualsite_url") else "")
        openreview_id = extract_openreview_id(paper_url)
        ext_url = (r.get("url") or "").strip()
        code_url = ext_url if any(h in ext_url.lower() for h in ("github.com", "gitlab.com", "huggingface.co")) else ""
        dataset_url = ext_url if "huggingface.co/datasets" in ext_url.lower() else ""
        topic = (r.get("topic") or "").strip()
        track = _infer_track(r.get("sourceurl") or "", r.get("decision") or "")
        cid = canonical_paper_id(
            title=title,
            openreview_id=openreview_id,
            neurips_id=nid,
            first_author=authors[0] if authors else "",
            year=2026,
        )
        normalized.append(
            {
                "paper_id": cid,
                "title": title,
                "authors": authors,
                "affiliations": affils,
                "year": 2026,
                "venue": "NeurIPS 2026",
                "track": track,
                "decision": r.get("decision") or r.get("eventtype") or "",
                "domain": topic or track,
                "abstract": (r.get("abstract") or "").strip(),
                "openreview_id": openreview_id,
                "neurips_id": nid,
                "paper_url": f"https://neurips.cc{r['virtualsite_url']}" if r.get("virtualsite_url") else paper_url,
                "code_url": code_url,
                "dataset_url": dataset_url,
                "discovery_source": "neurips_2026_official_json",
                "acquired_at": now_iso,
                "evidence_level": "title_and_metadata_only",
                "raw_metadata": {
                    "openreview_url": paper_url if "openreview.net" in paper_url else "",
                    "external_url": ext_url,
                    "session": r.get("session") or "",
                    "starttime": r.get("starttime") or "",
                    "poster_position": r.get("poster_position") or "",
                },
            }
        )
    return normalized


def fetch_neurips_abstract(virtual_url: str, session: Optional[requests.Session] = None, timeout: int = 15) -> str:
    """Politely fetch the author abstract from an official neurips.cc virtual poster/oral page."""
    if not virtual_url.startswith("http"):
        virtual_url = f"https://neurips.cc{virtual_url}"
    s = session or requests.Session()
    resp = s.get(virtual_url, headers={"User-Agent": "ResearchRadar/0.1"}, timeout=timeout)
    resp.raise_for_status()
    text = resp.text
    # NeurIPS 2026 virtual pages embed abstract inside <div class="abstract-text-inner">...</div>
    patterns = [
        r'<div[^>]*class="abstract-text-inner"[^>]*>(.*?)</div>',
        r'<div[^>]*id="abstractText"[^>]*>(.*?)</div>\s*<button',
        r'<div[^>]*id="abstractExample"[^>]*>(.*?)</div>',
        r'<h[345][^>]*>\s*Abstract\s*</h[345]>\s*<div[^>]*>(.*?)</div>',
    ]
    for pat in patterns:
        m = re.search(pat, text, flags=re.S | re.I)
        if m:
            cleaned = re.sub(r"<[^>]+>", " ", m.group(1))
            cleaned = html.unescape(cleaned)
            cleaned = re.sub(r"\s+", " ", cleaned).strip()
            if len(cleaned) > 40:
                return cleaned
    return ""
