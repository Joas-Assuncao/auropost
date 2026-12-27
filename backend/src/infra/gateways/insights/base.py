from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class MetricReading:
    reach: int | None = None
    views: int | None = None
    likes: int | None = None
    comments: int | None = None
    saves: int | None = None
    shares: int | None = None
    total_interactions: int | None = None
    raw: dict = field(default_factory=dict)
    status: str = "ok"  # ok | partial | unsupported | error
    error_code: str | None = None


class InsightsProviderPort(ABC):
    platform: str
    required_scopes: list[str]

    @abstractmethod
    async def fetch_post_metrics(self, external_post_id: str, access_token: str) -> MetricReading: ...

    @abstractmethod
    async def list_recent_media(self, ig_user_id: str, access_token: str, limit: int = 30) -> list[dict]: ...
