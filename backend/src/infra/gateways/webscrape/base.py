from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class SiteSnapshot:
    title: str | None = None
    description: str | None = None
    site_name: str | None = None
    text_excerpt: str = ""
    colors: list[str] = field(default_factory=list)
    fonts: list[str] = field(default_factory=list)
    logo_candidate_url: str | None = None


class SiteScraper(ABC):
    @abstractmethod
    def fetch(self, url: str) -> SiteSnapshot: ...

    @abstractmethod
    def fetch_binary(self, url: str) -> tuple[bytes, str] | None:
        """Fetch raw bytes + content-type for an image URL discovered during fetch().

        Returns None if the URL cannot be safely/successfully fetched.
        """
