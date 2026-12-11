"""Source registry loader and polite HTTP client with local caching."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any, Optional

import requests
import yaml


DEFAULT_USER_AGENT = "ResearchRadar/0.1 (Scientific Discovery; mailto:research-radar@example.org)"


class SourceRegistry:
    def __init__(self, config_path: str | Path = "configs/sources.yaml", cache_dir: str | Path = "data/cache") -> None:
        self.config_path = Path(config_path)
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        with self.config_path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        self.sources: dict[str, dict[str, Any]] = {s["id"]: s for s in data.get("sources", [])}
        self._last_call: dict[str, float] = {}
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": DEFAULT_USER_AGENT})

    def list_sources(self, active_only: bool = False) -> list[dict[str, Any]]:
        items = list(self.sources.values())
        if active_only:
            return [s for s in items if s.get("status") == "active"]
        return items

    def get(self, source_id: str, url: str, params: Optional[dict[str, Any]] = None, timeout: int = 20, use_cache: bool = True) -> str:
        key_raw = json.dumps({"url": url, "params": params or {}}, sort_keys=True)
        cache_file = self.cache_dir / f"{source_id}_{hashlib.sha1(key_raw.encode()).hexdigest()[:16]}.cache"
        if use_cache and cache_file.exists():
            return cache_file.read_text(encoding="utf-8")

        rps = float(self.sources.get(source_id, {}).get("rate_limit_rps", 1.0))
        min_gap = 1.0 / max(rps, 0.1)
        last = self._last_call.get(source_id, 0.0)
        elapsed = time.time() - last
        if elapsed < min_gap:
            time.sleep(min_gap - elapsed)

        resp = self.session.get(url, params=params, timeout=timeout)
        self._last_call[source_id] = time.time()
        resp.raise_for_status()
        text = resp.text
        if use_cache:
            cache_file.write_text(text, encoding="utf-8")
        return text
