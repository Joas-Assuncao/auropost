"""Worker assíncrono — gera o calendário editorial mensal (texto apenas, sem imagens).

Invocado via `WorkerDispatcherPort`/`WorkerKey.editorial_plan`, a partir de:
- conclusão do onboarding (início do trial)
- webhook `customer.subscription.updated` (status active) do Stripe
- `cadenceOrchestrator` (replanejamento quando o plano ativo está perto de expirar)

Payload: {"workspace_id": "<uuid>"}
"""
from __future__ import annotations

import contextlib
import json
import logging
import os
import re
import uuid
from datetime import UTC, date, datetime, timedelta
from typing import Any

from sqlalchemy import or_

from src.application.contracts.worker_handler import WorkerHandler
from src.application.services.quota import get_usage, resolve_period
from src.infra.database.models.legacy.content import Content, ContentStatus
from src.infra.database.models.legacy.editorial import (
    CommemorativeDate,
    EditorialPlan,
    EditorialPlanItem,
)
from src.infra.database.models.legacy.organization import OnboardingProfile, Workspace
from src.infra.database.models.legacy.social import SocialAccount
from src.infra.database.session import session_scope
from src.infra.gateways.ai.factory import get_ai_provider
from src.infra.gateways.ai.prompts import (
    EDITORIAL_PLAN_SYSTEM,
    build_editorial_plan_prompt,
)
from src.infra.gateways.email.sender import send_plan_ready
from src.infra.gateways.insights.aggregator import build_performance_context
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

_PUBLISHABLE_PLATFORMS = ("instagram", "linkedin")


def _parse_plan_response(raw: str) -> dict | None:
    # Direct parse
    try:
        result = json.loads(raw)
        if isinstance(result, list):
            return {"items": result}
        return result
    except json.JSONDecodeError:
        pass
    # Strip markdown fences (greedy — handles large payloads)
    match = re.search(r"```(?:json)?\s*([\[{].*?[\]}])\s*```", raw, re.DOTALL)
    if match:
        try:
            result = json.loads(match.group(1))
            if isinstance(result, list):
                return {"items": result}
            return result
        except json.JSONDecodeError:
            pass
    # Bare object
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        with contextlib.suppress(json.JSONDecodeError):
            return json.loads(match.group(0))
    # Bare array
    match = re.search(r"\[.*\]", raw, re.DOTALL)
    if match:
        with contextlib.suppress(json.JSONDecodeError):
            return {"items": json.loads(match.group(0))}
    return None


def _get_commemorative_dates(
    session, month: int, day_start: int, day_end: int, niche_tag: str
) -> list[dict]:
    """Fetch dates for the planning period (global + niche-specific)."""
    dates = (
        session.query(CommemorativeDate)
        .filter(
            CommemorativeDate.month == month,
            CommemorativeDate.day >= day_start,
            CommemorativeDate.day <= day_end,
            or_(
                CommemorativeDate.scope == "global",
                CommemorativeDate.niche_tag.ilike(f"%{niche_tag}%"),
            ),
        )
        .all()
    )
    return [
        {
            "month": d.month,
            "day": d.day,
            "name": d.name,
            "description": d.description or "",
            "niche_tag": d.niche_tag,
        }
        for d in dates
    ]


def _enrich_niche_dates_with_llm(session, industry: str) -> list[dict]:
    """Ask LLM for niche-specific commemorative dates and cache them (source=llm)."""
    existing = (
        session.query(CommemorativeDate)
        .filter(
            CommemorativeDate.niche_tag.ilike(f"%{industry[:30]}%"),
            CommemorativeDate.source == "llm",
        )
        .count()
    )
    if existing > 0:
        return []

    prompt = (
        f"List up to 8 important commemorative dates or awareness months relevant to the "
        f"'{industry}' niche in Brazil. Focus on dates that brands in this niche can use "
        f"for relevant social media content. Respond with JSON: "
        f'[{{"month": 1, "day": 15, "name": "...", "description": "...", "niche_tag": "{industry[:30]}"}}]'
    )
    try:
        provider = get_ai_provider()
        raw = provider.generate_content(
            "You are a social media calendar expert. Return only valid JSON.",
            prompt,
        )
        parsed = json.loads(raw) if raw.strip().startswith("[") else None
        if not parsed:
            match = re.search(r"\[.*\]", raw, re.DOTALL)
            parsed = json.loads(match.group(0)) if match else []

        for item in parsed:
            if not all(k in item for k in ("month", "day", "name")):
                continue
            session.add(
                CommemorativeDate(
                    month=int(item["month"]),
                    day=int(item["day"]),
                    name=item["name"],
                    description=item.get("description", ""),
                    scope="niche",
                    niche_tag=industry[:100],
                    source="llm",
                )
            )
        session.flush()
        return parsed
    except Exception:
        logger.exception("Failed to enrich niche dates for industry=%s", industry)
        return []


def _has_publishable_social_account(session, workspace_id: uuid.UUID) -> bool:
    return (
        session.query(SocialAccount)
        .filter(
            SocialAccount.workspace_id == workspace_id,
            SocialAccount.platform.in_(_PUBLISHABLE_PLATFORMS),
            SocialAccount.deleted_at.is_(None),
        )
        .count()
        > 0
    )


def _has_active_plan(session, workspace_id: uuid.UUID) -> bool:
    """Return True if workspace has a generating/ready plan whose period has not yet expired."""
    today = datetime.now(UTC).date()
    return (
        session.query(EditorialPlan)
        .filter(
            EditorialPlan.workspace_id == workspace_id,
            EditorialPlan.status.in_(["generating", "ready"]),
            EditorialPlan.period_end >= today,
        )
        .count()
        > 0
    )


def _get_or_create_system_user(session) -> uuid.UUID:
    """Return the system user ID used for AI-generated content records."""
    from src.infra.database.models.legacy.user import User  # noqa: PLC0415

    SYSTEM_EMAIL = "system@auropost.internal"
    user = session.query(User).filter(User.email == SYSTEM_EMAIL).first()
    if not user:
        user = User(email=SYSTEM_EMAIL, name="Auropost System")
        session.add(user)
        session.flush()
    return user.id


@injectable
class EditorialPlanWorkerHandler(WorkerHandler):
    def handle(self, payload: dict[str, Any]) -> None:
        workspace_id = uuid.UUID(payload["workspace_id"])
        plan_id: uuid.UUID | None = None

        try:
            with session_scope() as session:
                workspace = session.query(Workspace).filter(Workspace.id == workspace_id).first()
                if not workspace or workspace.deleted_at:
                    logger.warning("Workspace not found or deleted: %s", workspace_id)
                    return

                profile = (
                    session.query(OnboardingProfile)
                    .filter(OnboardingProfile.workspace_id == workspace_id)
                    .first()
                )
                if not profile:
                    logger.warning("No onboarding profile for workspace %s", workspace_id)
                    return

                if not _has_publishable_social_account(session, workspace_id):
                    logger.info(
                        "No publishable social account for workspace %s — skipping editorial plan",
                        workspace_id,
                    )
                    return

                org_id = workspace.organization_id

                # Resolve billing period
                period = resolve_period(session, org_id)
                if not period or period.quota == 0:
                    logger.info("No active period/quota for org %s — skipping editorial plan", org_id)
                    return

                period_start = period.start
                period_end = period.end

                # Shared org pool: no per-workspace split — whoever generates first consumes
                workspace_quota = period.quota - get_usage(session, org_id, period.start)
                if workspace_quota <= 0:
                    logger.info("Org %s quota exhausted — skipping editorial plan", org_id)
                    return

                # Idempotency: skip if active plan (not failed/expired) already exists
                if _has_active_plan(session, workspace_id):
                    logger.info(
                        "Active editorial plan already exists for workspace %s — skipping",
                        workspace_id,
                    )
                    return

                # Create plan record
                plan = EditorialPlan(
                    workspace_id=workspace_id,
                    organization_id=org_id,
                    period_start=period_start,
                    period_end=period_end,
                    status="generating",
                    is_trial=period.is_trial,
                )
                session.add(plan)
                session.flush()
                plan_id = plan.id

                # Hybrid commemorative dates: seed + LLM cache
                _enrich_niche_dates_with_llm(session, workspace.industry)

                # Collect dates for the period month(s)
                comm_dates: list[dict] = []
                current = period_start
                while current <= period_end:
                    day_start = current.day if current.month == period_start.month else 1
                    day_end = (
                        period_end.day
                        if current.month == period_end.month
                        else 31
                    )
                    comm_dates.extend(
                        _get_commemorative_dates(
                            session, current.month, day_start, day_end, workspace.industry
                        )
                    )
                    # Move to next month
                    if current.month == 12:
                        current = date(current.year + 1, 1, 1)
                    else:
                        current = date(current.year, current.month + 1, 1)

                # Build brand context
                context_parts = []
                if profile.business_description:
                    context_parts.append(profile.business_description)
                if profile.products_services:
                    context_parts.append(f"Produtos/Serviços: {profile.products_services}")
                if profile.positioning:
                    context_parts.append(f"Posicionamento: {profile.positioning}")
                effective_positioning = " | ".join(context_parts) if context_parts else workspace.industry

                performance_dict = build_performance_context(session, workspace_id)

                user_prompt = build_editorial_plan_prompt(
                    industry=workspace.industry,
                    positioning=effective_positioning,
                    voice_tones=profile.voice_tones,
                    visual_style=profile.visual_style or "",
                    approved_vocabulary=profile.approved_vocabulary,
                    forbidden_terms=profile.forbidden_terms,
                    visual_identity=profile.visual_identity or "",
                    period_start=str(period_start),
                    period_end=str(period_end),
                    max_posts=workspace_quota,
                    commemorative_dates=comm_dates or None,
                    performance=performance_dict,
                )

                # Call LLM for editorial plan (text only)
                logger.info(
                    "Calling LLM for workspace %s | quota=%s | period=%s→%s | comm_dates=%s",
                    workspace_id, period.quota, period_start, period_end, len(comm_dates or []),
                )
                provider = get_ai_provider()
                raw = provider.generate_content(EDITORIAL_PLAN_SYSTEM, user_prompt, max_tokens=12000, json_mode=True)
                logger.info(
                    "LLM raw response for workspace %s (len=%s, first 800): %s",
                    workspace_id, len(raw) if raw else 0, (raw or "")[:800],
                )
                parsed = _parse_plan_response(raw)

                if not parsed or "items" not in parsed:
                    logger.error(
                        "Failed to parse editorial plan for workspace %s. parsed=%s keys=%s",
                        workspace_id, type(parsed).__name__, list(parsed.keys()) if isinstance(parsed, dict) else "n/a",
                    )
                    plan.status = "failed"
                    return

                items_data = parsed.get("items", [])
                if not items_data:
                    logger.warning("LLM returned 0 items for workspace %s", workspace_id)
                    plan.status = "failed"
                    return

                # Create Content records (status=concept, no image, no quota debit)
                system_user_id = _get_or_create_system_user(session)

                plan.title = parsed.get("title", f"Editorial {period_start.strftime('%B %Y')}")
                plan.summary = parsed.get("summary", "")
                plan.planned_count = len(items_data)

                for position, item_data in enumerate(items_data):
                    planned_date_str = item_data.get("planned_date", str(period_start + timedelta(days=position)))
                    try:
                        planned_date = date.fromisoformat(planned_date_str)
                    except ValueError:
                        planned_date = period_start + timedelta(days=position)

                    # Clamp to period boundaries
                    planned_date = max(period_start, min(period_end, planned_date))

                    content = Content(
                        workspace_id=workspace_id,
                        title=item_data.get("concept", "")[:100] or "Post planejado",
                        caption=item_data.get("caption", ""),
                        status=ContentStatus.concept,
                        created_by=system_user_id,
                        concept=item_data.get("concept", ""),
                        visual_format=item_data.get("visual_format", "editorial_photo"),
                        post_type=item_data.get("post_type"),
                        creative_brief=item_data.get("creative_brief", ""),
                    )
                    session.add(content)
                    session.flush()

                    plan_item = EditorialPlanItem(
                        plan_id=plan_id,
                        content_id=content.id,
                        planned_date=planned_date,
                        position=position,
                        rationale=item_data.get("rationale", ""),
                        approval_status="pending",
                    )
                    session.add(plan_item)

                plan.status = "ready"
                plan.seen_at = None  # triggers toast + email

            # Notify user after session commit
            self._notify_plan_ready(str(workspace_id), str(plan_id))

        except Exception:
            logger.exception("Unhandled error generating editorial plan for workspace %s", workspace_id)
            try:
                with session_scope() as session:
                    plan = session.query(EditorialPlan).filter(
                        EditorialPlan.workspace_id == workspace_id,
                        EditorialPlan.status == "generating",
                    ).first()
                    if plan:
                        plan.status = "failed"
            except Exception:
                logger.exception("Failed to mark editorial plan as failed")

    def _notify_plan_ready(self, workspace_id: str, plan_id: str) -> None:
        """Send email notification after plan is ready. Errors are logged, not raised."""
        try:
            with session_scope() as session:
                from src.infra.database.models.legacy.user import (  # noqa: PLC0415
                    OrganizationUser,
                    User,
                )

                plan = session.query(EditorialPlan).filter(
                    EditorialPlan.id == uuid.UUID(plan_id)
                ).first()
                if not plan:
                    return
                is_trial = plan.is_trial
                planned_count = plan.planned_count

                workspace = session.query(Workspace).filter(
                    Workspace.id == uuid.UUID(workspace_id)
                ).first()
                if not workspace:
                    return

                # Notify all org owners/managers
                members = (
                    session.query(OrganizationUser)
                    .filter(
                        OrganizationUser.organization_id == workspace.organization_id,
                        OrganizationUser.role.in_(["owner", "manager"]),
                    )
                    .all()
                )
                frontend_url = os.environ.get("FRONTEND_URL", "https://app.auropost.com")
                # A tela de planejamento carrega o plano ativo mais recente automaticamente
                # (não existe rota com plan_id na URL).
                plan_url = f"{frontend_url}/workspaces/{workspace_id}/planning"

                for member in members:
                    user = session.query(User).filter(User.id == member.user_id).first()
                    if user and user.email and "@auropost.internal" not in user.email:
                        send_plan_ready(
                            to_email=user.email,
                            workspace_name=workspace.name,
                            plan_url=plan_url,
                            is_trial=is_trial,
                            planned_count=planned_count,
                        )
        except Exception:
            logger.exception("Failed to send plan-ready email for plan %s", plan_id)
