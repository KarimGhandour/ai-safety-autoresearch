"""Modular research source connectors for Research Radar."""

from .registry import SourceRegistry
from .neurips import load_neurips_2026_bulk, fetch_neurips_abstract
from .openalex import search_openalex_works, reconstruct_abstract, fetch_openalex_citations
from .arxiv import search_arxiv, fetch_arxiv_by_ids

__all__ = [
    "SourceRegistry",
    "load_neurips_2026_bulk",
    "fetch_neurips_abstract",
    "search_openalex_works",
    "reconstruct_abstract",
    "fetch_openalex_citations",
    "search_arxiv",
    "fetch_arxiv_by_ids",
]
