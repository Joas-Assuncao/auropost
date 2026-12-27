"""Gate de escolha manual do modelo de imagem — só admins internos, só ids do catálogo."""

from __future__ import annotations

from src.application.errors.application.coded_error import CodedError
from src.application.errors.error_code import ErrorCode
from src.infra.gateways.image.catalog import resolve_image_model
from src.shared.config.internal_admins import is_internal_admin


def assert_image_model_allowed(image_model: str | None, email: str | None) -> None:
    if image_model is None:
        return
    if not is_internal_admin(email):
        raise CodedError(403, ErrorCode.IMAGE_MODEL_FORBIDDEN, "Only internal admins can choose the image model")
    try:
        resolve_image_model(image_model)
    except ValueError as exc:
        raise CodedError(422, ErrorCode.IMAGE_MODEL_INVALID, str(exc)) from exc
