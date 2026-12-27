"""Publishes single-image or carousel posts to Instagram via the Instagram Graph API.

Single image flow:
  1. POST /{ig_user_id}/media   → creation_id
  2. GET  /{creation_id}?fields=status_code  (poll until FINISHED)
  3. POST /{ig_user_id}/media_publish  → external_post_id

Carousel flow (2-10 images):
  1. POST /{ig_user_id}/media  (is_carousel_item=true) per slide → child_id[]
  2. POST /{ig_user_id}/media  (media_type=CAROUSEL, children=ids, caption) → parent_id
  3. GET  /{parent_id}?fields=status_code  (poll until FINISHED)
  4. POST /{ig_user_id}/media_publish  → external_post_id
"""
from __future__ import annotations

import asyncio
import logging

import httpx

from src.infra.gateways.social.config import INSTAGRAM_GRAPH_BASE as _GRAPH_BASE

logging.getLogger().setLevel(logging.INFO)
logger = logging.getLogger(__name__)

_POLL_INTERVAL = 2
_POLL_TIMEOUT = 30


class InstagramPublishError(RuntimeError):
    pass


class MediaCreationError(InstagramPublishError):
    pass


class MediaProcessingError(InstagramPublishError):
    pass


class MediaPublishError(InstagramPublishError):
    pass


async def publish_carousel(
    ig_user_id: str,
    access_token: str,
    image_urls: list[str],
    caption: str,
) -> str:
    if len(image_urls) < 2 or len(image_urls) > 10:
        raise MediaCreationError(
            f"Carousel requires 2-10 images, got {len(image_urls)}"
        )
    logger.info(
        "instagram publish_carousel start ig_user_id=%s slides=%d",
        ig_user_id,
        len(image_urls),
    )
    async with httpx.AsyncClient(timeout=15.0) as client:
        child_ids: list[str] = []
        for idx, url in enumerate(image_urls):
            child_id = await _create_carousel_item(client, ig_user_id, access_token, url)
            logger.info("carousel child %d created: child_id=%s", idx, child_id)
            child_ids.append(child_id)
        parent_id = await _create_carousel_parent(
            client, ig_user_id, access_token, child_ids, caption
        )
        logger.info("carousel parent container created: parent_id=%s", parent_id)
        await _wait_for_finished(client, parent_id, access_token)
        logger.info("carousel parent container FINISHED: parent_id=%s", parent_id)
        post_id = await _publish_media(client, ig_user_id, access_token, parent_id)
        logger.info("instagram carousel published: post_id=%s", post_id)
        return post_id


async def publish_image(
    ig_user_id: str,
    access_token: str,
    image_url: str,
    caption: str,
) -> str:
    logger.info("instagram publish_image start ig_user_id=%s image_url=%s", ig_user_id, image_url)
    async with httpx.AsyncClient(timeout=15.0) as client:
        creation_id = await _create_media(client, ig_user_id, access_token, image_url, caption)
        logger.info("instagram media container created: creation_id=%s", creation_id)
        await _wait_for_finished(client, creation_id, access_token)
        logger.info("instagram media container FINISHED: creation_id=%s", creation_id)
        post_id = await _publish_media(client, ig_user_id, access_token, creation_id)
        logger.info("instagram post published: post_id=%s", post_id)
        return post_id


async def _create_carousel_item(
    client: httpx.AsyncClient,
    ig_user_id: str,
    token: str,
    image_url: str,
) -> str:
    resp = await client.post(
        f"{_GRAPH_BASE}/{ig_user_id}/media",
        params={"image_url": image_url, "is_carousel_item": "true", "access_token": token},
    )
    if resp.status_code != 200:
        raise MediaCreationError(
            f"POST /media (carousel item) failed ({resp.status_code}): {resp.text}"
        )
    data = resp.json()
    child_id = data.get("id")
    if not child_id:
        raise MediaCreationError(f"POST /media (carousel item) returned no id: {data}")
    return child_id


async def _create_carousel_parent(
    client: httpx.AsyncClient,
    ig_user_id: str,
    token: str,
    child_ids: list[str],
    caption: str,
) -> str:
    resp = await client.post(
        f"{_GRAPH_BASE}/{ig_user_id}/media",
        params={
            "media_type": "CAROUSEL",
            "children": ",".join(child_ids),
            "caption": caption,
            "access_token": token,
        },
    )
    if resp.status_code != 200:
        raise MediaCreationError(
            f"POST /media (carousel parent) failed ({resp.status_code}): {resp.text}"
        )
    data = resp.json()
    parent_id = data.get("id")
    if not parent_id:
        raise MediaCreationError(f"POST /media (carousel parent) returned no id: {data}")
    return parent_id


async def _create_media(
    client: httpx.AsyncClient,
    ig_user_id: str,
    token: str,
    image_url: str,
    caption: str,
) -> str:
    resp = await client.post(
        f"{_GRAPH_BASE}/{ig_user_id}/media",
        params={"image_url": image_url, "caption": caption, "access_token": token},
    )
    if resp.status_code != 200:
        raise MediaCreationError(
            f"POST /media failed ({resp.status_code}): {resp.text}"
        )
    data = resp.json()
    creation_id = data.get("id")
    if not creation_id:
        raise MediaCreationError(f"POST /media returned no id: {data}")
    return creation_id


async def _wait_for_finished(
    client: httpx.AsyncClient,
    creation_id: str,
    token: str,
) -> None:
    elapsed = 0
    while elapsed < _POLL_TIMEOUT:
        resp = await client.get(
            f"{_GRAPH_BASE}/{creation_id}",
            params={"fields": "status_code", "access_token": token},
        )
        if resp.status_code != 200:
            raise MediaProcessingError(
                f"GET status_code failed ({resp.status_code}): {resp.text}"
            )
        status_code = resp.json().get("status_code", "")
        if status_code == "FINISHED":
            return
        if status_code in ("ERROR", "EXPIRED"):
            raise MediaProcessingError(f"Media container status: {status_code}")
        await asyncio.sleep(_POLL_INTERVAL)
        elapsed += _POLL_INTERVAL

    raise MediaProcessingError(
        f"Media container {creation_id} did not reach FINISHED in {_POLL_TIMEOUT}s"
    )


async def _publish_media(
    client: httpx.AsyncClient,
    ig_user_id: str,
    token: str,
    creation_id: str,
) -> str:
    resp = await client.post(
        f"{_GRAPH_BASE}/{ig_user_id}/media_publish",
        params={"creation_id": creation_id, "access_token": token},
    )
    if resp.status_code != 200:
        raise MediaPublishError(
            f"POST /media_publish failed ({resp.status_code}): {resp.text}"
        )
    data = resp.json()
    post_id = data.get("id")
    if not post_id:
        raise MediaPublishError(f"POST /media_publish returned no id: {data}")
    return post_id
