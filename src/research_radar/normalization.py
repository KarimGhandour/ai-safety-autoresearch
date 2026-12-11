"""Canonical identifier extraction, metadata normalization, and deduplication."""

from __future__ import annotations

import calendar
import hashlib
import re
import unicodedata
from typing import Optional


ARXIV_RE = re.compile(r"(?:arxiv\.org/(?:abs|pdf|html)/|arXiv:)?(\d{4}\.\d{4,5})(v\d+)?", re.I)
DOI_RE = re.compile(r"(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)")
OPENREVIEW_RE = re.compile(r"openreview\.net/(?:forum|pdf)\?id=([A-Za-z0-9_-]+)")


def normalize_title(title: str) -> str:
    """Lowercase, strip accents and punctuation, collapse whitespace."""
    if not title:
        return ""
    text = unicodedata.normalize("NFKD", title)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_author_surname(author: str) -> str:
    if not author:
        return ""
    cleaned = re.sub(r"[^a-zA-Z\s-]", "", unicodedata.normalize("NFKD", author)).strip().lower()
    parts = cleaned.split()
    return parts[-1] if parts else ""


def extract_arxiv_id(text: str) -> tuple[Optional[str], Optional[str]]:
    """Return (base_arxiv_id, version_or_none)."""
    if not text:
        return None, None
    m = ARXIV_RE.search(text)
    if not m:
        return None, None
    return m.group(1), m.group(2)


def extract_doi(text: str) -> Optional[str]:
    if not text:
        return None
    m = DOI_RE.search(text.strip())
    if not m:
        return None
    doi = m.group(1).rstrip(".,);]")
    return doi.lower()


def extract_openreview_id(text: str) -> Optional[str]:
    if not text:
        return None
    m = OPENREVIEW_RE.search(text)
    return m.group(1) if m else None


def canonical_paper_id(
    title: str,
    doi: Optional[str] = None,
    arxiv_id: Optional[str] = None,
    openreview_id: Optional[str] = None,
    openalex_id: Optional[str] = None,
    neurips_id: Optional[str] = None,
    first_author: str = "",
    year: Optional[int] = None,
) -> str:
    """Compute a deterministic canonical paper_id preferring stable persistent IDs.

    Note: arXiv version suffixes (v1, v2) are stripped from canonical ID so multiple
    versions map to the same canonical work while versions are recorded as PaperEvents.
    """
    if arxiv_id:
        base, _ = extract_arxiv_id(arxiv_id)
        if base:
            return f"arxiv:{base}"
    if doi:
        clean_doi = extract_doi(doi)
        if clean_doi:
            # Map DataCite arXiv DOIs to canonical arXiv IDs to avoid dupes
            if clean_doi.startswith("10.48550/arxiv."):
                return f"arxiv:{clean_doi.split('10.48550/arxiv.', 1)[1]}"
            return f"doi:{clean_doi}"
    if openreview_id:
        return f"openreview:{openreview_id}"
    if neurips_id:
        return f"neurips2026:{neurips_id}"
    if openalex_id:
        short = openalex_id.rstrip("/").split("/")[-1]
        return f"openalex:{short}"
    norm = normalize_title(title)
    surname = normalize_author_surname(first_author)
    key = f"{norm}|{surname}|{year or ''}"
    digest = hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]
    return f"title:{digest}"


def precision_interval_end(timestamp: str, precision: str) -> str:
    """Compute upper bound of a timestamp's precision interval (Williams et al., 2026).

    Ensures a month-granular date like '2026-06' cannot satisfy a mid-month boundary
    such as '2026-06-15' (its interval ends '2026-06-30T23:59:59Z').
    """
    ts = timestamp.strip()
    if precision == "exact":
        return ts
    if precision == "day":
        day_part = ts[:10]
        return f"{day_part}T23:59:59Z"
    if precision == "month":
        parts = ts[:7].split("-")
        year, month = int(parts[0]), int(parts[1])
        last_day = calendar.monthrange(year, month)[1]
        return f"{year:04d}-{month:02d}-{last_day:02d}T23:59:59Z"
    if precision == "year":
        year = int(ts[:4])
        return f"{year:04d}-12-31T23:59:59Z"
    return ts


def deduplicate_papers(records: list[dict]) -> tuple[list[dict], dict[str, int]]:
    """Deduplicate raw paper dicts by canonical ID and normalized title+first_author.

    Merges complementary fields (e.g. abstract from OpenAlex + NeurIPS venue + GitHub link)
    and returns (unique_records, stats).
    """
    by_id: dict[str, dict] = {}
    title_index: dict[str, str] = {}
    merged_count = 0

    for rec in records:
        cid = rec.get("paper_id") or canonical_paper_id(
            title=rec.get("title", ""),
            doi=rec.get("doi"),
            arxiv_id=rec.get("arxiv_id"),
            openreview_id=rec.get("openreview_id"),
            openalex_id=rec.get("openalex_id"),
            neurips_id=rec.get("neurips_id"),
            first_author=(rec.get("authors") or [""])[0],
            year=rec.get("year"),
        )
        norm_title = normalize_title(rec.get("title", ""))
        existing_id = cid if cid in by_id else title_index.get(norm_title)

        if existing_id and existing_id in by_id:
            merged_count += 1
            base = by_id[existing_id]
            # Prefer richer non-empty metadata without losing primary provenance
            for fld in ("abstract", "doi", "arxiv_id", "arxiv_version", "openreview_id", "openalex_id", "neurips_id", "code_url", "dataset_url", "paper_url", "venue", "track", "decision", "domain"):
                val = rec.get(fld)
                if val and (not base.get(fld) or (fld == "abstract" and len(str(val)) > len(str(base.get(fld, ""))))):
                    base[fld] = val
            if rec.get("citation_count") is not None:
                if base.get("citation_count") is None or rec["citation_count"] > base["citation_count"]:
                    base["citation_count"] = rec["citation_count"]
            for list_fld in ("authors", "affiliations", "keywords", "themes"):
                if rec.get(list_fld):
                    merged_list = list(dict.fromkeys((base.get(list_fld) or []) + list(rec[list_fld])))
                    base[list_fld] = merged_list
            # Track merged sources
            sources = set((base.get("discovery_source") or "").split(";"))
            if rec.get("discovery_source"):
                sources.add(rec["discovery_source"])
            base["discovery_source"] = ";".join(sorted(s for s in sources if s))
        else:
            rec_copy = dict(rec)
            rec_copy["paper_id"] = cid
            by_id[cid] = rec_copy
            if norm_title:
                title_index[norm_title] = cid

    stats = {
        "input_records": len(records),
        "unique_papers": len(by_id),
        "duplicates_merged": merged_count,
    }
    return list(by_id.values()), stats
