"""CreateReferenceUploadUrlUseCase — POST /ideas/{idea_id}/reference-files/presigned-url."""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.http.bad_request import BadRequest
from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.infra.database.models.legacy.idea import IdeaReferenceFile
from src.infra.database.repositories.idea_repository import IdeaRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable
from src.shared.config.env import IDEA_REFERENCES_BUCKET

ALLOWED_FILE_TYPES = {"image/png", "image/jpeg", "application/pdf"}
MAX_FILE_SIZE = 10_485_760
MAX_FILES_PER_IDEA = 5
PRESIGNED_URL_EXPIRES = 300


def _sanitize_filename(filename: str) -> str:
    return re.sub(r"[^\w\-.]", "", filename.replace(" ", "_"))


@dataclass
class CreateReferenceUploadUrlInput:
    idea_id: str
    account_id: str
    file_name: str
    file_type: str
    file_size: int


@dataclass
class ReferenceUploadUrl:
    upload_url: str
    s3_key: str
    s3_bucket: str
    file_id: uuid.UUID
    expires_in: int


@injectable
class CreateReferenceUploadUrlUseCase:
    def __init__(self, idea_repository: IdeaRepository, uow: UnitOfWork) -> None:
        self.repo = idea_repository
        self.uow = uow

    def execute(self, input: CreateReferenceUploadUrlInput) -> ReferenceUploadUrl:
        user_id = require_user_id(input.account_id)
        if input.file_type not in ALLOWED_FILE_TYPES:
            raise BadRequest(f"file_type must be one of: {', '.join(sorted(ALLOWED_FILE_TYPES))}")
        if input.file_size > MAX_FILE_SIZE:
            raise BadRequest("file_size exceeds maximum of 10 MB")

        idea_id = uuid.UUID(input.idea_id)
        with self.uow as session:
            idea = self.repo.find_by_id(idea_id)
            if idea is None:
                raise ResourceNotFound("idea not found")
            assert_workspace_access(session, idea.workspace_id, user_id)

            if self.repo.count_reference_files(idea_id) >= MAX_FILES_PER_IDEA:
                raise BadRequest(f"idea already has the maximum of {MAX_FILES_PER_IDEA} reference files")

            file_id = uuid.uuid4()
            s3_key = f"{idea.workspace_id}/{idea_id}/{file_id}/{_sanitize_filename(input.file_name)}"
            self.repo.add_reference_file(
                IdeaReferenceFile(
                    id=file_id,
                    idea_id=idea_id,
                    file_name=input.file_name,
                    file_type=input.file_type,
                    file_size=input.file_size,
                    s3_key=s3_key,
                    s3_bucket=IDEA_REFERENCES_BUCKET,
                )
            )

            from src.infra.gateways.storage.s3_object_store import (
                generate_presigned_put_url,  # noqa: PLC0415
            )

            upload_url = generate_presigned_put_url(
                IDEA_REFERENCES_BUCKET, s3_key, input.file_type, PRESIGNED_URL_EXPIRES
            )
            return ReferenceUploadUrl(
                upload_url=upload_url,
                s3_key=s3_key,
                s3_bucket=IDEA_REFERENCES_BUCKET,
                file_id=file_id,
                expires_in=PRESIGNED_URL_EXPIRES,
            )
