"""Operações genéricas de objeto S3 (presigned PUT, delete em lote)."""

from __future__ import annotations

import logging

from src.infra.gateways.storage.s3_image_uploader import _get_s3_client

logger = logging.getLogger(__name__)


def generate_presigned_put_url(bucket: str, key: str, content_type: str, expires_in: int) -> str:
    return _get_s3_client().generate_presigned_url(
        "put_object",
        Params={"Bucket": bucket, "Key": key, "ContentType": content_type},
        ExpiresIn=expires_in,
    )


def upload_bytes(bucket: str, key: str, data: bytes, content_type: str) -> None:
    _get_s3_client().put_object(Bucket=bucket, Key=key, Body=data, ContentType=content_type)


def delete_objects(bucket: str, keys: list[str]) -> None:
    if not keys:
        return
    _get_s3_client().delete_objects(
        Bucket=bucket,
        Delete={"Objects": [{"Key": k} for k in keys]},
    )
