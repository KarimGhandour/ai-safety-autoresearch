"""OpenAlex REST API connector for historical, cross-domain, and citation discovery."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

import requests

from ..normalization import canonical_paper_id, extract_arxiv_id, extract_doi


OPENALEX_WORKS_URL = "https://api.openalex.org/works"


def reconstruct_abstract(inverted_index: Optional[dict[str, list[int]]]) -> str:
    """Reconstruct plain-text abstract from OpenAlex abstract_inverted_index."""
    if not inverted_index:
        return ""
    pos_map: dict[int, str] = {}
    for word, positions in inverted_index.items():
        for pos in positions:
            pos_map[pos] = word
    return " ".join(pos_map[i] for i in sorted(pos_map))


def _normalize_work(w: dict[str, Any], source_tag: str = "openalex_api") -> dict[str, Any]:
    title = (w.get("display_name") or w.get("title") or "").strip()
    authors = [
        (au.get("author") or {}).get("display_name", "").strip()
        for au in (w.get("authorships") or [])
        if (au.get("author") or {}).get("display_name")
    ]
    affils = list(dict.fromkeys(
        inst.get("display_name", "").strip()
        for au in (w.get("authorships") or [])
        for inst in (au.get("institutions") or [])
        if inst.get("display_name")
    ))
    doi = extract_doi(w.get("doi") or "")
    oa_id = (w.get("id") or "").rstrip("/").split("/")[-1]
    primary_loc = w.get("primary_location") or {}
    source_obj = primary_loc.get("source") or {}
    venue = source_obj.get("display_name") or ""
    landing = primary_loc.get("landing_page_url") or w.get("doi") or w.get("id") or ""
    arxiv_id, arxiv_ver = extract_arxiv_id(landing)
    if not arxiv_id and doi and "10.48550/arxiv." in doi:
        arxiv_id = doi.split("10.48550/arxiv.", 1)[1]
    abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
    primary_topic = w.get("primary_topic") or {}
    domain = (primary_topic.get("field") or {}).get("display_name") or (primary_topic.get("domain") or {}).get("display_name") or ""
    subfield = (primary_topic.get("subfield") or {}).get("display_name") or ""
    if subfield and domain:
        domain = f"{domain} -> {subfield}"
    year = w.get("publication_year")
    cid = canonical_paper_id(
        title=title,
        doi=doi,
        arxiv_id=arxiv_id,
        openalex_id=oa_id,
        first_author=authors[0] if authors else "",
        year=year,
    )
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "paper_id": cid,
        "title": title,
        "authors": authors,
        "affiliations": affils[:6],
        "year": year,
        "venue": venue,
        "track": w.get("type") or "",
        "decision": "",
        "domain": domain,
        "abstract": abstract,
        "doi": doi,
        "arxiv_id": arxiv_id,
        "arxiv_version": arxiv_ver,
        "openalex_id": oa_id,
        "paper_url": landing,
        "code_url": "",
        "dataset_url": "",
        "discovery_source": source_tag,
        "acquired_at": now_iso,
        "evidence_level": "abstract_inspected" if abstract else "title_and_metadata_only",
        "citation_count": w.get("cited_by_count"),
        "keywords": [kw.get("display_name", "") for kw in (w.get("keywords") or [])[:8] if kw.get("display_name")],
        "raw_metadata": {
            "publication_date": w.get("publication_date") or "",
            "referenced_works_count": len(w.get("referenced_works") or []),
            "referenced_works_sample": (w.get("referenced_works") or [])[:15],
            "cited_by_api_url": w.get("cited_by_api_url") or "",
        },
    }


def search_openalex_works(
    query: str,
    per_page: int = 15,
    filter_expr: Optional[str] = None,
    sort: Optional[str] = None,
    session: Optional[requests.Session] = None,
) -> list[dict[str, Any]]:
    """Query OpenAlex works with polite User-Agent and return normalized paper dicts."""
    params: dict[str, Any] = {"search": query, "per-page": min(per_page, 50)}
    if filter_expr:
        params["filter"] = filter_expr
    if sort:
        params["sort"] = sort
    s = session or requests.Session()
    resp = s.get(
        OPENALEX_WORKS_URL,
        params=params,
        headers={"User-Agent": "ResearchRadar/0.1 (mailto:research-radar@example.org)"},
        timeout=20,
    )
    resp.raise_for_status()
    results = resp.json().get("results", [])
    return [_normalize_work(w, source_tag=f"openalex:{query[:40]}") for w in results if w.get("display_name")]


def fetch_openalex_citations(openalex_id: str, per_page: int = 10, session: Optional[requests.Session] = None) -> list[dict[str, Any]]:
    """Fetch top papers citing a given OpenAlex work ID (bounded citation expansion)."""
    short_id = openalex_id.rstrip("/").split("/")[-1]
    params = {
        "filter": f"cites:{short_id}",
        "sort": "cited_by_count:desc",
        "per-page": min(per_page, 25),
    }
    s = session or requests.Session()
    resp = s.get(
        OPENALEX_WORKS_URL,
        params=params,
        headers={"User-Agent": "ResearchRadar/0.1 (mailto:research-radar@example.org)"},
        timeout=20,
    )
    resp.raise_for_status()
    results = resp.json().get("results", [])
    return [_normalize_work(w, source_tag=f"openalex_cites:{short_id}") for w in results if w.get("display_name")]
