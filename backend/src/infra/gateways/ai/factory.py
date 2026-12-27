import os

from src.infra.gateways.ai.base import AIProvider


def get_ai_provider() -> AIProvider:
    provider = os.environ.get("LLM_TEXT_PROVIDER", "openai").lower()
    if provider == "openai":
        from src.infra.gateways.ai.openai_provider import OpenAIProvider
        return OpenAIProvider()
    raise ValueError(f"Unknown LLM_TEXT_PROVIDER: '{provider}'. Valid values: openai")
