"""Builds a performance digest from recent publication metric snapshots.

Deliberately returns None below a minimum sample size — with too few
measured posts, any ranking is noise, and feeding noise into the editorial
planning prompt makes the plan worse, not better.
"""
from __future__ import annotations

import logging
import uuid
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from src.infra.database.models.legacy.content import Content, ContentPublication
from src.infra.database.models.legacy.editorial import EditorialPlanItem
from src.infra.database.models.legacy.external_post import (
    ExternalPost,
    ExternalPostCollectionStatus,
    ExternalPostMetricSnapshot,
)
from src.infra.database.models.legacy.insights import (
    MetricCollectionStatus,
    PublicationMetricSnapshot,
)

logger = logging.getLogger(__name__)

_MIN_SAMPLE_SIZE = 5
_PREFERRED_WINDOW = "d7"
_FALLBACK_WINDOW = "d1"


@dataclass
class PerformanceDigest:
    sample_size: int
    window_used: str
    avg_engagement_rate: float
    avg_reach: float
    top_performers: list[dict] = field(default_factory=list)
    bottom_performers: list[dict] = field(default_factory=list)
    by_visual_format: dict[str, dict] = field(default_factory=dict)
    by_post_type: dict[str, dict] = field(default_factory=dict)
    by_weekday: dict[str, float] = field(default_factory=dict)


def _fetch_measured_posts(session: Session, workspace_id: uuid.UUID, lookback_days: int, window_key: str) -> list[dict]:
    cutoff = datetime.now(UTC) - timedelta(days=lookback_days)
    rows = (
        session.query(PublicationMetricSnapshot, ContentPublication, Content, EditorialPlanItem)
        .join(ContentPublication, ContentPublication.id == PublicationMetricSnapshot.publication_id)
        .join(Content, Content.id == ContentPublication.content_id)
        .outerjoin(EditorialPlanItem, EditorialPlanItem.content_id == Content.id)
        .filter(
            PublicationMetricSnapshot.workspace_id == workspace_id,
            PublicationMetricSnapshot.window_key == window_key,
            PublicationMetricSnapshot.collection_status == MetricCollectionStatus.ok,
            PublicationMetricSnapshot.engagement_rate.isnot(None),
            ContentPublication.published_at >= cutoff,
        )
        .all()
    )
    return [
        {
            "concept": content.concept or content.title,
            "visual_format": content.visual_format,
            "post_type": content.post_type,
            "engagement_rate": float(snapshot.engagement_rate),
            "reach": snapshot.reach or 0,
            "weekday": publication.published_at.strftime("%A") if publication.published_at else None,
        }
        for snapshot, publication, content, _plan_item in rows
    ]


def _fetch_external_measured_posts(session: Session, workspace_id: uuid.UUID, lookback_days: int) -> list[dict]:
    """Posts publicados fora do Auropost, com o mesmo formato de dict usado
    pelos posts medidos da ferramenta — sem `concept`/`visual_format`/
    `post_type` (não existe `Content` associado), tratados como falsy nos
    agrupamentos de `build_performance_digest`.
    """
    cutoff = datetime.now(UTC) - timedelta(days=lookback_days)
    rows = (
        session.query(ExternalPostMetricSnapshot, ExternalPost)
        .join(ExternalPost, ExternalPost.id == ExternalPostMetricSnapshot.external_post_id)
        .filter(
            ExternalPostMetricSnapshot.workspace_id == workspace_id,
            ExternalPostMetricSnapshot.collection_status == ExternalPostCollectionStatus.ok,
            ExternalPostMetricSnapshot.engagement_rate.isnot(None),
            ExternalPost.posted_at >= cutoff,
        )
        .all()
    )
    return [
        {
            "concept": post.caption,
            "visual_format": None,
            "post_type": None,
            "engagement_rate": float(snapshot.engagement_rate),
            "reach": snapshot.reach or 0,
            "weekday": post.posted_at.strftime("%A") if post.posted_at else None,
        }
        for snapshot, post in rows
    ]


def list_top_posts(
    session: Session, workspace_id: uuid.UUID, lookback_days: int = 30, limit: int = 5
) -> list[dict]:
    """Top posts by engagement rate for the UI overview (not the planning prompt)."""
    posts = _fetch_measured_posts(session, workspace_id, lookback_days, _PREFERRED_WINDOW)
    if not posts:
        posts = _fetch_measured_posts(session, workspace_id, lookback_days, _FALLBACK_WINDOW)
    ranked = sorted(posts, key=lambda p: p["engagement_rate"], reverse=True)
    return ranked[:limit]


def build_performance_digest(
    session: Session, workspace_id: uuid.UUID, lookback_days: int = 60
) -> PerformanceDigest | None:
    posts = _fetch_measured_posts(session, workspace_id, lookback_days, _PREFERRED_WINDOW)
    window_used = _PREFERRED_WINDOW
    if len(posts) < _MIN_SAMPLE_SIZE:
        posts = _fetch_measured_posts(session, workspace_id, lookback_days, _FALLBACK_WINDOW)
        window_used = _FALLBACK_WINDOW

    posts = posts + _fetch_external_measured_posts(session, workspace_id, lookback_days)

    if len(posts) < _MIN_SAMPLE_SIZE:
        return None

    avg_er = sum(p["engagement_rate"] for p in posts) / len(posts)
    avg_reach = sum(p["reach"] for p in posts) / len(posts)

    ranked = sorted(posts, key=lambda p: p["engagement_rate"], reverse=True)
    top = ranked[:3]
    bottom = ranked[-2:] if len(ranked) >= 5 else []

    by_format: dict[str, list[float]] = defaultdict(list)
    by_type: dict[str, list[float]] = defaultdict(list)
    by_weekday: dict[str, list[float]] = defaultdict(list)
    for p in posts:
        if p["visual_format"]:
            by_format[p["visual_format"]].append(p["engagement_rate"])
        if p["post_type"]:
            by_type[p["post_type"]].append(p["engagement_rate"])
        if p["weekday"]:
            by_weekday[p["weekday"]].append(p["engagement_rate"])

    return PerformanceDigest(
        sample_size=len(posts),
        window_used=window_used,
        avg_engagement_rate=round(avg_er, 4),
        avg_reach=round(avg_reach, 1),
        top_performers=[
            {"concept": p["concept"], "visual_format": p["visual_format"], "post_type": p["post_type"],
             "engagement_rate": p["engagement_rate"], "reach": p["reach"]}
            for p in top
        ],
        bottom_performers=[
            {"concept": p["concept"], "visual_format": p["visual_format"], "post_type": p["post_type"],
             "engagement_rate": p["engagement_rate"], "reach": p["reach"]}
            for p in bottom
        ],
        by_visual_format={k: {"n": len(v), "avg_er": round(sum(v) / len(v), 4)} for k, v in by_format.items()},
        by_post_type={k: {"n": len(v), "avg_er": round(sum(v) / len(v), 4)} for k, v in by_type.items()},
        by_weekday={k: round(sum(v) / len(v), 4) for k, v in by_weekday.items()},
    )


def build_performance_context(
    session: Session, workspace_id: uuid.UUID, lookback_days: int = 60
) -> dict | None:
    """Serializes the performance digest for prompt injection.

    Any failure degrades to None rather than propagating — a broken metrics
    query must never block content generation.
    """
    try:
        digest = build_performance_digest(session, workspace_id, lookback_days)
        if digest is None:
            return None
        return {**asdict(digest), "lookback_days": lookback_days}
    except Exception:
        logger.warning("Failed to build performance context for workspace %s", workspace_id, exc_info=True)
        return None
