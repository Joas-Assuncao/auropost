"""Publishes a single image post to LinkedIn via the Posts API (versioned gateway).

Flow:
  1. POST /rest/images?action=initializeUpload  → uploadUrl + image URN
  2. PUT  <uploadUrl>                            → upload raw image bytes
  3. POST /rest/posts                            → returns post URN in x-restli-id header
"""
from __future__ import annotations

import logging

import httpx

logging.getLogger().setLevel(logging.INFO)
logger = logging.getLogger(__name__)

_API_BASE = "https://api.linkedin.com"
_LINKEDIN_VERSION = "202505"
_SUPPORTED_MIME_TYPES = {"image/jpeg", "image/jpg", "image/gif", "image/png"}
_SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".gif", ".png"}


class LinkedInPublishError(RuntimeError):
    pass


class ImageUploadInitError(LinkedInPublishError):
    pass


class ImageUploadError(LinkedInPublishError):
    pass


class PostCreateError(LinkedInPublishError):
    pass


def _li_headers(access_token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {access_token}",
        "LinkedIn-Version": _LINKEDIN_VERSION,
        "X-Restli-Protocol-Version": "2.0.0",
        "Content-Type": "application/json",
    }


def _validate_image_url(image_url: str) -> None:
    lower = image_url.lower().split("?")[0]
    if not any(lower.endswith(ext) for ext in _SUPPORTED_EXTENSIONS):
        raise LinkedInPublishError(
            f"unsupported image format — LinkedIn accepts JPG, GIF, PNG only: {image_url}"
        )


async def publish_image(
    author_urn: str,
    access_token: str,
    image_url: str,
    caption: str,
) -> str:
    logger.info("linkedin publish_image start author=%s image_url=%s", author_urn, image_url)
    _validate_image_url(image_url)

    async with httpx.AsyncClient(timeout=30.0) as client:
        upload_url, image_urn = await _initialize_image_upload(client, access_token, author_urn)
        logger.info("linkedin image upload initialized: image_urn=%s", image_urn)
        await _upload_image_bytes(client, upload_url, image_url)
        logger.info("linkedin image bytes uploaded successfully")
        post_urn = await _create_post(client, access_token, author_urn, image_urn, caption)
        logger.info("linkedin post created: post_urn=%s", post_urn)
        return post_urn


async def _initialize_image_upload(
    client: httpx.AsyncClient,
    access_token: str,
    owner_urn: str,
) -> tuple[str, str]:
    resp = await client.post(
        f"{_API_BASE}/rest/images",
        params={"action": "initializeUpload"},
        headers=_li_headers(access_token),
        json={"initializeUploadRequest": {"owner": owner_urn}},
    )
    if resp.status_code != 200:
        raise ImageUploadInitError(
            f"initializeUpload failed ({resp.status_code}): {resp.text}"
        )
    body = resp.json()
    value = body.get("value", {})
    upload_url = value.get("uploadUrl")
    image_urn = value.get("image")
    if not upload_url or not image_urn:
        raise ImageUploadInitError(f"initializeUpload missing uploadUrl or image URN: {body}")
    return upload_url, image_urn


async def _upload_image_bytes(
    client: httpx.AsyncClient,
    upload_url: str,
    image_url: str,
) -> None:
    download = await client.get(image_url)
    if download.status_code != 200:
        raise ImageUploadError(
            f"failed to download image from S3 ({download.status_code}): {image_url}"
        )
    upload = await client.put(
        upload_url,
        content=download.content,
        headers={"Content-Type": "application/octet-stream"},
    )
    if upload.status_code not in (200, 201):
        raise ImageUploadError(
            f"PUT image upload failed ({upload.status_code}): {upload.text}"
        )


async def _create_post(
    client: httpx.AsyncClient,
    access_token: str,
    author_urn: str,
    image_urn: str,
    caption: str,
) -> str:
    resp = await client.post(
        f"{_API_BASE}/rest/posts",
        headers=_li_headers(access_token),
        json={
            "author": author_urn,
            "commentary": caption,
            "visibility": "PUBLIC",
            "distribution": {
                "feedDistribution": "MAIN_FEED",
                "targetEntities": [],
                "thirdPartyDistributionChannels": [],
            },
            "content": {
                "media": {
                    "altText": caption[:200],
                    "id": image_urn,
                }
            },
            "lifecycleState": "PUBLISHED",
            "isReshareDisabledByAuthor": False,
        },
    )
    if resp.status_code not in (200, 201):
        raise PostCreateError(
            f"POST /rest/posts failed ({resp.status_code}): {resp.text}"
        )
    post_urn = resp.headers.get("x-restli-id") or resp.headers.get("x-linkedin-id")
    if not post_urn:
        raise PostCreateError(f"POST /rest/posts returned no post URN in headers: {dict(resp.headers)}")
    return post_urn
