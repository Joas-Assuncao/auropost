from __future__ import annotations

import logging
import os
import uuid

import boto3

logger = logging.getLogger(__name__)

_s3_client = None


def _get_s3_client():
    global _s3_client
    if _s3_client is None:
        _s3_client = boto3.client("s3")
    return _s3_client


def delete_images_for_content(
    workspace_id: str | uuid.UUID,
    content_id: str | uuid.UUID,
) -> None:
    bucket = os.environ.get("S3_IMAGES_BUCKET", "")
    prefix = f"workspaces/{workspace_id}/contents/{content_id}/"
    s3 = _get_s3_client()

    paginator = s3.get_paginator("list_objects_v2")
    objects_to_delete: list[dict] = []

    for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
        for obj in page.get("Contents", []):
            objects_to_delete.append({"Key": obj["Key"]})

    if not objects_to_delete:
        return

    try:
        s3.delete_objects(
            Bucket=bucket,
            Delete={"Objects": objects_to_delete, "Quiet": True},
        )
    except Exception:
        logger.exception(
            "Failed to delete S3 objects for content_id=%s workspace_id=%s",
            content_id,
            workspace_id,
        )


def upload_image(
    data: bytes,
    workspace_id: str | uuid.UUID,
    content_id: str | uuid.UUID,
    image_id: str | uuid.UUID,
    mime: str = "image/png",
) -> str:
    bucket = os.environ.get("S3_IMAGES_BUCKET", "")
    ext = mime.split("/")[-1] if "/" in mime else "png"
    key = f"workspaces/{workspace_id}/contents/{content_id}/{image_id}.{ext}"
    _get_s3_client().put_object(
        Bucket=bucket,
        Key=key,
        Body=data,
        ContentType=mime,
    )
    region = os.environ.get("AWS_REGION", "sa-east-1")
    return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"
