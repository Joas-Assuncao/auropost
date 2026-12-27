"""Resolve a Provider implementation from a platform string."""
from __future__ import annotations

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.infra.gateways.social.providers.base import Provider
from src.infra.gateways.social.providers.instagram import instagram_provider
from src.infra.gateways.social.providers.linkedin import linkedin_provider
from src.infra.gateways.social.providers.meta import facebook_provider
from src.infra.gateways.social.providers.twitter import twitter_provider

SUPPORTED_PLATFORMS = ("instagram", "facebook", "linkedin", "twitter")


def get_provider(platform: str) -> Provider:
    match platform:
        case "instagram":
            return instagram_provider()
        case "facebook":
            return facebook_provider()
        case "linkedin":
            return linkedin_provider()
        case "twitter":
            return twitter_provider()
        case _:
            raise ResourceNotFound(f"unsupported platform: {platform}",
            )
