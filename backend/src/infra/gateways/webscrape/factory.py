from __future__ import annotations

import os

from .base import SiteScraper
from .httpx_scraper import HttpxSiteScraper

_PROVIDER_MAP = {
    "httpx": HttpxSiteScraper,
}


def get_site_scraper() -> SiteScraper:
    name = os.environ.get("SITE_SCRAPER_PROVIDER", "httpx").strip().lower()
    provider_cls = _PROVIDER_MAP.get(name)
    if not provider_cls:
        raise ValueError(f"Unknown SITE_SCRAPER_PROVIDER: '{name}'. Valid values: {list(_PROVIDER_MAP)}")
    return provider_cls()
