"""
Demo content generation via AI.

Calls the configured LLM provider (default: OpenAI GPT-4o-mini) to generate
brand-aligned social media content during onboarding step 5.
"""
import json
import logging
import re

from src.infra.gateways.ai.factory import get_ai_provider

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "Você é um especialista em marketing de conteúdo para redes sociais. "
    "Gere peças de conteúdo em português do Brasil, alinhadas à identidade da marca. "
    "Responda APENAS com JSON válido, sem texto adicional."
)


def _parse_response(raw: str) -> dict | None:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    return None


def _build_prompt(brand_name: str, profile_data: dict) -> str:
    lines = [f"Marca: {brand_name}"]
    if profile_data.get("positioning"):
        lines.append(f"Posicionamento: {profile_data['positioning']}")
    if profile_data.get("voice_tones"):
        lines.append(f"Tom de voz: {', '.join(profile_data['voice_tones'])}")
    if profile_data.get("visual_style"):
        lines.append(f"Estilo visual: {profile_data['visual_style']}")
    if profile_data.get("approved_vocabulary"):
        lines.append(f"Vocabulário aprovado: {', '.join(profile_data['approved_vocabulary'])}")
    if profile_data.get("forbidden_terms"):
        lines.append(f"Termos proibidos: {', '.join(profile_data['forbidden_terms'])}")

    lines += [
        "",
        "Gere as 3 peças abaixo para a marca:",
        '- "feed": post para feed (150–200 caracteres, inclua hashtags relevantes)',
        '- "story": legenda para story (80–120 caracteres, tom conversacional)',
        '- "copy": caption/copy persuasivo (100–150 caracteres)',
        "",
        'Responda APENAS com JSON: {"feed": "...", "story": "...", "copy": "..."}',
    ]
    return "\n".join(lines)


def generate_demo_content(brand_name: str, profile_data: dict) -> dict[str, str]:
    """
    Generate demo content pieces using AI.

    Returns a dict with keys: feed, story, copy.
    Raises RuntimeError if the AI fails to return parseable content after retries.
    """
    provider = get_ai_provider()
    prompt = _build_prompt(brand_name, profile_data)

    for attempt in range(2):
        raw = provider.generate_content(_SYSTEM_PROMPT, prompt)
        parsed = _parse_response(raw)
        if parsed and all(k in parsed for k in ("feed", "story", "copy")):
            logger.info("Demo content generated for brand=%s on attempt %d", brand_name, attempt + 1)
            return {"feed": parsed["feed"], "story": parsed["story"], "copy": parsed["copy"]}
        logger.warning("Demo content parse attempt %d failed for brand=%s", attempt + 1, brand_name)

    raise RuntimeError(f"Failed to generate demo content for brand '{brand_name}' after 2 attempts")
