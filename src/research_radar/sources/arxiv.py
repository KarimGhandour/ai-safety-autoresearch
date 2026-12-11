"""arXiv Atom XML API connector with version tracking and polite delays."""

from __future__ import annotations

import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Any, Optional

import requests

from ..normalization import canonical_paper_id, extract_arxiv_id


ARXIV_API_URL = "https://export.arxiv.org/api/query"
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def _parse_feed(xml_text: str, source_tag: str) -> list[dict[str, Any]]:
    root = ET.fromstring(xml_text)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out: list[dict[str, Any]] = []
    for entry in root.findall("atom:entry", ATOM_NS):
        entry_id = (entry.findtext("atom:id", "", ATOM_NS) or "").strip()
        base_id, ver = extract_arxiv_id(entry_id)
        title = re.sub(r"\s+", " ", (entry.findtext("atom:title", "", ATOM_NS) or "")).strip()
        abstract = re.sub(r"\s+", " ", (entry.findtext("atom:summary", "", ATOM_NS) or "")).strip()
        if not title or not base_id:
            continue
        published = (entry.findtext("atom:published", "", ATOM_NS) or "").strip()
        updated = (entry.findtext("atom:updated", "", ATOM_NS) or "").strip()
        year = int(published[:4]) if len(published) >= 4 and published[:4].isdigit() else None
        authors = [
            (a.findtext("atom:name", "", ATOM_NS) or "").strip()
            for a in entry.findall("atom:author", ATOM_NS)
        ]
        comment = (entry.findtext("arxiv:comment", "", ATOM_NS) or "").strip()
        primary_cat_el = entry.find("arxiv:primary_category", ATOM_NS)
        primary_cat = primary_cat_el.attrib.get("term", "") if primary_cat_el is not None else ""
        cats = [c.attrib.get("term", "") for c in entry.findall("atom:category", ATOM_NS) if c.attrib.get("term")]
        code_match = re.search(r"https?://(?:github\.com|gitlab\.com|huggingface\.co)/[^\s,;)\]]+", f"{comment} {abstract}")
        code_url = code_match.group(0).rstrip(".") if code_match else ""
        cid = canonical_paper_id(title=title, arxiv_id=base_id, first_author=authors[0] if authors else "", year=year)
        out.append(
            {
                "paper_id": cid,
                "title": title,
                "authors": authors,
                "affiliations": [],
                "year": year,
                "venue": comment[:90] if comment else f"arXiv ({primary_cat})",
                "track": primary_cat,
                "decision": "",
                "domain": primary_cat,
                "abstract": abstract,
                "doi": f"10.48550/arxiv.{base_id}",
                "arxiv_id": base_id,
                "arxiv_version": ver,
                "paper_url": f"https://arxiv.org/abs/{base_id}",
                "code_url": code_url,
                "dataset_url": "",
                "discovery_source": source_tag,
                "acquired_at": now_iso,
                "evidence_level": "abstract_inspected",
                "citation_count": None,
                "keywords": cats,
                "raw_metadata": {
                    "published": published,
                    "updated": updated,
                    "comment": comment,
                    "categories": cats,
                },
            }
        )
    return out


def fetch_arxiv_by_ids(arxiv_ids: list[str], session: Optional[requests.Session] = None) -> list[dict[str, Any]]:
    """Fetch exact arXiv metadata and abstracts in batch by arXiv ID."""
    if not arxiv_ids:
        return []
    s = session or requests.Session()
    results: list[dict[str, Any]] = []
    batch_size = 25
    for i in range(0, len(arxiv_ids), batch_size):
        batch = arxiv_ids[i : i + batch_size]
        resp = s.get(
            ARXIV_API_URL,
            params={"id_list": ",".join(batch), "max_results": len(batch)},
            headers={"User-Agent": "ResearchRadar/0.1"},
            timeout=25,
        )
        resp.raise_for_status()
        results.extend(_parse_feed(resp.text, source_tag="arxiv_id_batch"))
        if i + batch_size < len(arxiv_ids):
            time.sleep(1.5)
    return results


def search_arxiv(query: str, max_results: int = 12, sort_by: str = "relevance", session: Optional[requests.Session] = None) -> list[dict[str, Any]]:
    """Query arXiv Atom API politely."""
    s = session or requests.Session()
    resp = s.get(
        ARXIV_API_URL,
        params={"search_query": query, "start": 0, "max_results": max_results, "sortBy": sort_by},
        headers={"User-Agent": "ResearchRadar/0.1"},
        timeout=25,
    )
    resp.raise_for_status()
    return _parse_feed(resp.text, source_tag=f"arxiv:{query[:40]}")
