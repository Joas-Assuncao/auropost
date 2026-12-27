import os

import openai

from src.infra.gateways.ai.base import AIProvider
from src.infra.gateways.secrets.ssm import SecretGroup, get_secret

_DEFAULT_MODEL = "gpt-4o-mini"

_client: openai.OpenAI | None = None


def _get_client() -> openai.OpenAI:
    global _client
    if _client is None:
        _client = openai.OpenAI(api_key=get_secret(SecretGroup.LLM, "openai-api-key"))
    return _client


class OpenAIProvider(AIProvider):
    def __init__(self) -> None:
        self._client = _get_client()
        self._model = os.environ.get("OPENAI_MODEL", _DEFAULT_MODEL)

    def generate_content(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 1024,
        json_mode: bool = False,
    ) -> str:
        kwargs: dict = {
            "model": self._model,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        response = self._client.chat.completions.create(**kwargs)
        choice = response.choices[0]
        if choice.finish_reason != "stop":
            import logging  # noqa: PLC0415
            logging.getLogger(__name__).warning(
                "OpenAI generate_content finish_reason=%s (model=%s, max_tokens=%s)",
                choice.finish_reason, self._model, max_tokens,
            )
        return choice.message.content

    def describe_image(self, image_url: str, prompt: str) -> str:
        response = self._client.chat.completions.create(
            model="gpt-4o",
            max_tokens=512,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": image_url}},
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
        )
        return response.choices[0].message.content
