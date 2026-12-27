"""Utilitários compartilhados pelo pipeline de geração de conteúdo.

Centraliza o que hoje está duplicado entre os handlers de `single`,
`carousel` e (a partir dos steps seguintes) os formatos textuais:
parsing da resposta da IA e carregamento do contexto de geração
(profile + workspace + content + identidade visual).
"""
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass

from sqlalchemy.orm import Session

from src.application.errors.error_code import ErrorCode
from src.infra.database.models.legacy.content import Content, ContentStatus
from src.infra.database.models.legacy.organization import OnboardingProfile, Workspace
from src.infra.database.queries.content_history import get_recent_brand_history
from src.infra.gateways.ai.base import AIProvider
from src.infra.gateways.ai.prompts import (
    VISUAL_IDENTITY_SYSTEM,
    build_visual_identity_prompt,
)
from src.infra.gateways.insights.aggregator import build_performance_context

logger = logging.getLogger(__name__)


def parse_ai_response(raw: str) -> dict | None:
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


@dataclass
class GenerationContext:
    profile: OnboardingProfile
    workspace: Workspace
    content: Content
    effective_positioning: str
    recent_history: str
    anchor_description: str
    logo_description: str
    performance: dict | None = None


def load_generation_context(
    session: Session,
    workspace_id,
    content_id,
    provider: AIProvider,
) -> GenerationContext | None:
    """Carrega e valida profile/workspace/content; garante visual_identity.

    Retorna `None` (e marca `content.status = failed`, se houver content)
    quando algum dado obrigatório está faltando.
    """
    profile = session.query(OnboardingProfile).filter(
        OnboardingProfile.workspace_id == workspace_id
    ).first()
    workspace = session.query(Workspace).filter(Workspace.id == workspace_id).first()
    content = session.query(Content).filter(Content.id == content_id).first()

    if not profile or not workspace or not content:
        logger.error(
            "Missing data for content generation: profile=%s workspace=%s content=%s",
            profile,
            workspace,
            content,
        )
        if content:
            content.status = ContentStatus.failed
            content.failure_code = ErrorCode.GENERATION_PROFILE_MISSING.value
        return None

    if not profile.visual_identity:
        raw_identity = provider.generate_content(
            VISUAL_IDENTITY_SYSTEM,
            build_visual_identity_prompt(
                industry=workspace.industry,
                voice_tones=profile.voice_tones,
                positioning=profile.positioning or "",
                visual_style=profile.visual_style or "",
            ),
        )
        profile.visual_identity = raw_identity.strip()

    context_parts = []
    if profile.business_description:
        context_parts.append(profile.business_description)
    if profile.products_services:
        context_parts.append(f"Produtos/Serviços: {profile.products_services}")
    if profile.positioning:
        context_parts.append(f"Posicionamento: {profile.positioning}")
    effective_positioning = " | ".join(context_parts) if context_parts else ""

    recent_history = get_recent_brand_history(session, workspace_id)
    performance = build_performance_context(session, workspace_id)

    anchor_description = ""
    if (
        getattr(profile, "anchor_status", None) == "done"
        and getattr(profile, "anchor_description", None)
    ):
        anchor_description = profile.anchor_description or ""

    logo_description = ""
    if (
        getattr(profile, "logo_status", None) == "done"
        and getattr(profile, "logo_description", None)
    ):
        logo_description = profile.logo_description or ""

    return GenerationContext(
        profile=profile,
        workspace=workspace,
        content=content,
        effective_positioning=effective_positioning,
        recent_history=recent_history,
        anchor_description=anchor_description,
        logo_description=logo_description,
        performance=performance,
    )
