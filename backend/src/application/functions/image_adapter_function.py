"""Função síncrona — adapta uma ContentImage pro aspect ratio da plataforma (Pillow isolado aqui).

Invocada via `FunctionInvokerPort`/`FunctionKey.image_adapter` (RequestResponse), chamada pelos
workers de publicação (ex.: Instagram) e pelo usecase de criação de variante sob demanda.
"""

from __future__ import annotations

import urllib.request
import uuid
from typing import Any

from src.application.contracts.function_handler import FunctionHandler
from src.infra.gateways.image.adapter_service import adapt
from src.infra.gateways.storage.s3_object_store import upload_bytes
from src.kernel.di.injectable import injectable
from src.shared.config.env import AWS_REGION, S3_IMAGES_BUCKET


@injectable
class ImageAdapterFunction(FunctionHandler):
    def handle(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Adapt a ContentImage to the target platform aspect ratio.

        Input payload:
            content_image_id (str uuid)
            content_id       (str uuid)
            workspace_id     (str uuid)
            source_url       (str) — S3 public URL of the base image
            platform         (str) — e.g. "instagram"
            crop_box         (dict | None) — manual crop override

        Returns:
            image_url (str) — S3 URL of the variant
            method    (str) — "smartcrop" | "outpaint" | "manual"
            crop_box  (dict | None)
            model     (str | None) — modelo de IA usado (só quando method="outpaint")
        """
        content_image_id = payload["content_image_id"]
        content_id = payload["content_id"]
        workspace_id = payload["workspace_id"]
        source_url: str = payload["source_url"]
        platform: str = payload["platform"]
        crop_box: dict | None = payload.get("crop_box")

        # Download source image
        with urllib.request.urlopen(source_url) as resp:
            image_bytes = resp.read()

        result = adapt(image_bytes, platform, crop_box)

        # Upload variant to S3
        variant_id = uuid.uuid4()
        key = f"workspaces/{workspace_id}/contents/{content_id}/variants/{content_image_id}_{platform}_{variant_id}.jpg"
        upload_bytes(S3_IMAGES_BUCKET, key, result["image_bytes"], "image/jpeg")

        image_url = f"https://{S3_IMAGES_BUCKET}.s3.{AWS_REGION}.amazonaws.com/{key}"

        return {
            "image_url": image_url,
            "method": result["method"],
            "crop_box": result["crop_box"],
            "model": result.get("model"),
        }
