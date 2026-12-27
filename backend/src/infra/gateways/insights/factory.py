from __future__ import annotations

from src.infra.gateways.insights.base import InsightsProviderPort
from src.infra.gateways.social.config import instagram_insights_scope_enabled

_PROVIDERS_BY_PLATFORM: dict[str, InsightsProviderPort] = {}


def get_insights_provider(platform: str) -> InsightsProviderPort | None:
    # instagram_business_manage_insights não é pedido fora de dev (Meta ainda
    # não aprovou o escopo para o app de produção) — sem provider, contas em
    # outros stages não ficam sinalizadas como "reconexão necessária" e o
    # worker de coleta marca as métricas como "unsupported" em vez de tentar.
    if platform == "instagram" and not instagram_insights_scope_enabled():
        return None

    provider = _PROVIDERS_BY_PLATFORM.get(platform)
    if provider is not None:
        return provider
    if platform == "instagram":
        from src.infra.gateways.insights.instagram_adapter import (
            InstagramInsightsAdapter,
        )
        provider = InstagramInsightsAdapter()
        _PROVIDERS_BY_PLATFORM[platform] = provider
        return provider
    return None
