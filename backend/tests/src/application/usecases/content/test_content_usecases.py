from __future__ import annotations

import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.coded_error import CodedError
from src.application.errors.application.conflict import Conflict
from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.errors.error_code import ErrorCode
from src.application.errors.http.bad_request import BadRequest
from src.application.usecases.content.generate_content_usecase import (
    GenerateContentInput,
    GenerateContentUseCase,
)
from src.application.usecases.content.mutate_content_usecases import (
    ContentActionInput,
    CreateImageVariantInput,
    CreateImageVariantUseCase,
    DeleteContentUseCase,
    MarkContentReadyUseCase,
    RegenerateImagesInput,
    RegenerateImagesUseCase,
    RetryImagesUseCase,
    UpdateContentInput,
    UpdateContentUseCase,
    UpdateImageSelectionInput,
    UpdateImageSelectionUseCase,
    build_regeneration_prompt,
)
from src.application.usecases.content.read_content_usecases import (
    ExportContentInput,
    ExportContentUseCase,
    GetContentInput,
    GetContentUseCase,
    ListContentsInput,
    ListContentsUseCase,
    ListImageModelsInput,
    ListImageModelsUseCase,
)
from src.infra.database.models.legacy.content import ContentStatus, ContentType
from src.infra.gateways.jobs.base import FunctionKey, WorkerKey

_GEN = "src.application.usecases.content.generate_content_usecase"
_READ = "src.application.usecases.content.read_content_usecases"
_MUT = "src.application.usecases.content.mutate_content_usecases"
_GATE = "src.application.services.image_model_gate"
_ACCOUNT = str(uuid.uuid4())
_ADMIN = "admin@auropost.com"


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _image(selected=False, slide_index=0, prompt=None):
    img = MagicMock()
    img.id = uuid.uuid4()
    img.image_url = f"https://cdn/{img.id}.png"
    img.model = "m"
    img.selected = selected
    img.slide_index = slide_index
    img.slide_text = None
    img.generation_prompt = prompt
    return img


def _content(status=ContentStatus.draft, content_type="single", images=None, **overrides):
    content = MagicMock()
    content.id = uuid.uuid4()
    content.workspace_id = uuid.uuid4()
    content.status = status
    content.content_type = content_type
    content.title = "Title"
    content.caption = "c" * 200
    content.slide_count = None
    content.body = None
    content.doc_metadata = None
    content.failure_code = None
    content.concept_embedding = None
    content.generation_payload = None
    content.images = images or []
    content.created_at = datetime(2026, 1, 1, tzinfo=UTC)
    content.updated_at = datetime(2026, 1, 2, tzinfo=UTC)
    for key, value in overrides.items():
        setattr(content, key, value)
    return content


def _gen_input(**overrides) -> GenerateContentInput:
    base = dict(
        workspace_id=str(uuid.uuid4()),
        account_id=_ACCOUNT,
        email="user@example.com",
        topic="t",
        content_type="single",
        slide_count=None,
        with_text=True,
        target_keywords=None,
        word_count=None,
        objective=None,
        include_hero_image=False,
        duration_s=None,
        storyboard=False,
        image_model=None,
    )
    base.update(overrides)
    return GenerateContentInput(**base)


class TestGenerateContentUseCase:
    def _run(self, input, dispatch_ok=True):
        repo, uow = MagicMock(), _make_uow()
        created = MagicMock()
        created.id = uuid.uuid4()
        repo.add.return_value = created
        workspace = MagicMock()
        workspace.organization_id = uuid.uuid4()
        dispatcher = MagicMock()
        dispatcher.dispatch.return_value = dispatch_ok
        with (
            patch(f"{_GEN}.assert_workspace_access", return_value=workspace),
            patch(f"{_GEN}.assert_can_generate") as quota,
            patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher),
        ):
            result = GenerateContentUseCase(repo, uow).execute(input)
        return result, repo, created, dispatcher, quota, workspace

    def test_creates_generating_content_and_dispatches_worker(self):
        input = _gen_input(content_type="carousel", slide_count=5)

        result, repo, created, dispatcher, quota, workspace = self._run(input)

        assert result == {"content_id": str(created.id), "status": "generating"}
        quota.assert_called_once()
        added = repo.add.call_args.args[0]
        assert (added.status, added.content_type, added.slide_count) == (ContentStatus.generating, "carousel", 5)
        assert added.user_prompt == input.topic
        key, payload = dispatcher.dispatch.call_args.args
        assert key == WorkerKey.content_generate
        assert payload["content_id"] == str(created.id)
        assert payload["debit_quota"] is True
        assert payload["slide_count"] == 5

    def test_carousel_requires_one_quota_unit_per_slide(self):
        input = _gen_input(content_type="carousel", slide_count=5)

        _, _, _, _, quota, workspace = self._run(input)

        quota.assert_called_once_with(quota.call_args.args[0], workspace.organization_id, units=5)

    def test_single_requires_one_quota_unit(self):
        input = _gen_input(content_type="single")

        _, _, _, _, quota, workspace = self._run(input)

        quota.assert_called_once_with(quota.call_args.args[0], workspace.organization_id, units=1)

    def test_raises_502_when_dispatch_fails(self):
        with pytest.raises(CodedError) as exc:
            self._run(_gen_input(), dispatch_ok=False)

        assert (exc.value.status_code, exc.value.code) == (502, ErrorCode.GENERATION_DISPATCH_FAILED)

    def test_non_admin_choosing_image_model_gets_403(self):
        with pytest.raises(CodedError) as exc:
            GenerateContentUseCase(MagicMock(), _make_uow()).execute(_gen_input(image_model="x"))

        assert (exc.value.status_code, exc.value.code) == (403, ErrorCode.IMAGE_MODEL_FORBIDDEN)

    def test_admin_with_unknown_image_model_gets_422(self):
        with patch(f"{_GATE}.is_internal_admin", return_value=True), pytest.raises(CodedError) as exc:
            GenerateContentUseCase(MagicMock(), _make_uow()).execute(_gen_input(email=_ADMIN, image_model="nope"))

        assert (exc.value.status_code, exc.value.code) == (422, ErrorCode.IMAGE_MODEL_INVALID)

    def test_admin_with_valid_image_model_forwards_it(self):
        with patch(f"{_GATE}.is_internal_admin", return_value=True), patch(f"{_GATE}.resolve_image_model"):
            _, _, _, dispatcher, _, _ = self._run(_gen_input(email=_ADMIN, image_model="gpt-image"))

        assert dispatcher.dispatch.call_args.args[1]["image_model"] == "gpt-image"

    def test_quota_error_propagates_before_dispatch(self):
        repo, uow = MagicMock(), _make_uow()
        with (
            patch(f"{_GEN}.assert_workspace_access", return_value=MagicMock()),
            patch(f"{_GEN}.assert_can_generate", side_effect=CodedError(402, ErrorCode.QUOTA_EXCEEDED, "quota")),
            pytest.raises(CodedError) as exc,
        ):
            GenerateContentUseCase(repo, uow).execute(_gen_input())

        assert exc.value.status_code == 402
        repo.add.assert_not_called()


class TestGetContentUseCase:
    def test_returns_detail_with_sorted_images_and_similar(self):
        first, second = _image(slide_index=1), _image(selected=True, slide_index=0)
        content = _content(images=[first, second], concept_embedding=[0.1], slide_count=2)
        repo = MagicMock()
        repo.find_by_id.return_value = content
        similar = MagicMock(id=uuid.uuid4(), title="s", created_at=content.created_at, thumbnail_url=None, distance=0.1, content_type="single")
        with (
            patch(f"{_READ}.assert_workspace_access"),
            patch(f"{_READ}.find_similar_contents", return_value=[similar]) as find,
            patch(f"{_READ}.content_detail", wraps=lambda c, s: {"ids": [str(i.id) for i in sorted(c.images, key=lambda i: i.slide_index)], "similar": s}) as detail,
        ):
            result = GetContentUseCase(repo, _make_uow()).execute(GetContentInput(str(content.id), _ACCOUNT))

        assert result["ids"] == [str(second.id), str(first.id)]
        assert result["similar"] == [similar]
        find.assert_called_once()
        detail.assert_called_once()
        repo.find_by_id.assert_called_once_with(content.id, with_images=True)

    def test_skips_similarity_without_embedding(self):
        content = _content()
        repo = MagicMock()
        repo.find_by_id.return_value = content
        with patch(f"{_READ}.assert_workspace_access"), patch(f"{_READ}.find_similar_contents") as find:
            result = GetContentUseCase(repo, _make_uow()).execute(GetContentInput(str(content.id), _ACCOUNT))

        find.assert_not_called()
        assert result["similar_contents"] == []
        assert result["status"] == "draft"
        assert result["id"] == str(content.id)

    def test_raises_404_when_missing(self):
        repo = MagicMock()
        repo.find_by_id.return_value = None
        with pytest.raises(ResourceNotFound):
            GetContentUseCase(repo, _make_uow()).execute(GetContentInput(str(uuid.uuid4()), _ACCOUNT))

    def test_propagates_forbidden(self):
        repo = MagicMock()
        repo.find_by_id.return_value = _content()
        with patch(f"{_READ}.assert_workspace_access", side_effect=Forbidden("no")), pytest.raises(Forbidden):
            GetContentUseCase(repo, _make_uow()).execute(GetContentInput(str(uuid.uuid4()), _ACCOUNT))


class TestListContentsUseCase:
    def test_returns_items_with_thumbnail_fallback_and_cursor(self):
        selected = _image(selected=True)
        with_selected = _content(images=[_image(), selected])
        without_selected = _content(images=[_image()])
        repo = MagicMock()
        with (
            patch(f"{_READ}.assert_workspace_access"),
            patch(f"{_READ}.apply_cursor_to_query", return_value=([with_selected, without_selected], "next", True)) as apply,
        ):
            result = ListContentsUseCase(repo, _make_uow()).execute(
                ListContentsInput(str(uuid.uuid4()), _ACCOUNT, limit=2, cursor="c")
            )

        assert (result["next_cursor"], result["has_more"]) == ("next", True)
        assert result["items"][0]["thumbnail_url"] == selected.image_url
        assert result["items"][1]["thumbnail_url"] == without_selected.images[0].image_url
        assert len(result["items"][0]["caption_preview"]) == 120
        assert apply.call_args.args[2].limit == 2
        assert apply.call_args.args[2].cursor == "c"

    def test_workspace_not_found_propagates(self):
        with patch(f"{_READ}.assert_workspace_access", side_effect=ResourceNotFound("ws")), pytest.raises(ResourceNotFound):
            ListContentsUseCase(MagicMock(), _make_uow()).execute(ListContentsInput(str(uuid.uuid4()), _ACCOUNT))


class TestListImageModelsUseCase:
    def test_non_admin_gets_403(self):
        with pytest.raises(CodedError) as exc:
            ListImageModelsUseCase().execute(ListImageModelsInput(email="user@example.com"))

        assert exc.value.code == ErrorCode.IMAGE_MODEL_FORBIDDEN

    def test_admin_gets_catalog(self):
        with patch(f"{_READ}.is_internal_admin", return_value=True):
            result = ListImageModelsUseCase().execute(ListImageModelsInput(email=_ADMIN))

        assert result["options"]
        assert set(result["options"][0]) == {"id", "provider", "label", "supports_reference"}


class TestExportContentUseCase:
    def _run(self, content, fmt="md"):
        repo = MagicMock()
        repo.find_by_id.return_value = content
        with patch(f"{_READ}.assert_workspace_access"):
            return ExportContentUseCase(repo, _make_uow()).execute(ExportContentInput(str(content.id), _ACCOUNT, fmt))

    def test_exports_markdown_with_sanitized_slug_filename(self):
        content = _content(content_type="blog_article", body="# Hi", doc_metadata={"slug": "my slug/x!"})

        exported = self._run(content)

        assert exported.filename == "myslugx.md"
        assert exported.mime_type.startswith("text/markdown")
        assert "Hi" in exported.text

    def test_falls_back_to_content_id_filename(self):
        content = _content(content_type="blog_article", body="b")

        exported = self._run(content, "txt")

        assert exported.filename == f"{content.id}.txt"

    def test_uses_prerendered_html_for_email(self):
        content = _content(content_type=ContentType.email_campaign, body="b", doc_metadata={"html": "<b>x</b>"})

        exported = self._run(content, "html")

        assert (exported.text, exported.mime_type) == ("<b>x</b>", "text/html; charset=utf-8")

    def test_invalid_format_is_422(self):
        with pytest.raises(Unprocessable):
            ExportContentUseCase(MagicMock(), _make_uow()).execute(ExportContentInput(str(uuid.uuid4()), _ACCOUNT, "pdf"))

    def test_not_exportable_type_is_422(self):
        with pytest.raises(Unprocessable):
            self._run(_content(content_type="single", body="b"))

    def test_empty_body_is_409(self):
        with pytest.raises(Conflict):
            self._run(_content(content_type="blog_article", body=""))

    def test_missing_content_is_404(self):
        repo = MagicMock()
        repo.find_by_id.return_value = None
        with pytest.raises(ResourceNotFound):
            ExportContentUseCase(repo, _make_uow()).execute(ExportContentInput(str(uuid.uuid4()), _ACCOUNT, "md"))


def _repo_with(content, images=None):
    repo = MagicMock()
    repo.find_active.return_value = content
    repo.find_by_id.return_value = content
    repo.images_for_content.return_value = images or []
    repo.has_active_publication.return_value = False
    repo.next_version_number.return_value = 3
    return repo


class TestUpdateContentUseCase:
    def test_snapshots_version_and_updates_fields(self):
        content = _content(doc_metadata={"subject": "old", "subject_variants": ["a"], "html": "h"})
        repo = _repo_with(content)
        with patch(f"{_MUT}.assert_workspace_access"):
            result = UpdateContentUseCase(repo, _make_uow()).execute(
                UpdateContentInput(str(content.id), _ACCOUNT, title="New", subject="Subj")
            )

        repo.add_version.assert_called_once_with(content, 3)
        assert (content.title, content.caption) == ("New", "c" * 200)
        assert content.doc_metadata == {"subject": "Subj", "subject_variants": [], "html": "h"}
        assert result["title"] == "New"

    def test_no_fields_is_422(self):
        with pytest.raises(Unprocessable):
            UpdateContentUseCase(MagicMock(), _make_uow()).execute(UpdateContentInput(str(uuid.uuid4()), _ACCOUNT))

    def test_generating_is_409(self):
        with patch(f"{_MUT}.assert_workspace_access"), pytest.raises(Conflict):
            UpdateContentUseCase(_repo_with(_content(status=ContentStatus.generating)), _make_uow()).execute(
                UpdateContentInput(str(uuid.uuid4()), _ACCOUNT, title="x")
            )

    def test_active_publication_is_409(self):
        repo = _repo_with(_content())
        repo.has_active_publication.return_value = True
        with patch(f"{_MUT}.assert_workspace_access"), pytest.raises(Conflict):
            UpdateContentUseCase(repo, _make_uow()).execute(UpdateContentInput(str(uuid.uuid4()), _ACCOUNT, title="x"))

    def test_missing_is_404(self):
        with pytest.raises(ResourceNotFound):
            UpdateContentUseCase(_repo_with(None), _make_uow()).execute(UpdateContentInput(str(uuid.uuid4()), _ACCOUNT, title="x"))


class TestMarkContentReadyUseCase:
    def test_marks_ready(self):
        content = _content(status=ContentStatus.approved)
        with patch(f"{_MUT}.assert_workspace_access"):
            result = MarkContentReadyUseCase(_repo_with(content), _make_uow()).execute(ContentActionInput(str(content.id), _ACCOUNT))

        assert content.status == ContentStatus.ready
        assert result["status"] == "ready"

    @pytest.mark.parametrize("status", [ContentStatus.ready, ContentStatus.generating, ContentStatus.failed, ContentStatus.archived])
    def test_non_ready_statuses_are_409(self, status):
        with patch(f"{_MUT}.assert_workspace_access"), pytest.raises(Conflict):
            MarkContentReadyUseCase(_repo_with(_content(status=status)), _make_uow()).execute(ContentActionInput(str(uuid.uuid4()), _ACCOUNT))


class TestDeleteContentUseCase:
    def test_soft_deletes_and_removes_images(self):
        content = _content(status=ContentStatus.failed)
        with (
            patch(f"{_MUT}.assert_workspace_access"),
            patch("src.infra.gateways.storage.s3_image_uploader.delete_images_for_content") as delete,
        ):
            result = DeleteContentUseCase(_repo_with(content), _make_uow()).execute(ContentActionInput(str(content.id), _ACCOUNT))

        delete.assert_called_once_with(content.workspace_id, content.id)
        assert content.deleted_at is not None
        assert result == {"id": str(content.id)}

    def test_non_deletable_status_is_422(self):
        with patch(f"{_MUT}.assert_workspace_access"), pytest.raises(Unprocessable):
            DeleteContentUseCase(_repo_with(_content(status=ContentStatus.ready)), _make_uow()).execute(ContentActionInput(str(uuid.uuid4()), _ACCOUNT))

    def test_missing_is_404(self):
        with pytest.raises(ResourceNotFound):
            DeleteContentUseCase(_repo_with(None), _make_uow()).execute(ContentActionInput(str(uuid.uuid4()), _ACCOUNT))


class TestUpdateImageSelectionUseCase:
    def test_selects_only_requested_image(self):
        chosen, other = _image(), _image(selected=True)
        content = _content(images=[chosen, other])
        repo = _repo_with(content, [chosen, other])

        result = UpdateImageSelectionUseCase(repo, _make_uow()).execute(UpdateImageSelectionInput(str(content.id), [str(chosen.id)]))

        assert (chosen.selected, other.selected) == (True, False)
        repo.flush.assert_called_once()
        assert result == {"updated": 2}

    def test_unknown_image_is_400(self):
        content = _content()
        with pytest.raises(BadRequest):
            UpdateImageSelectionUseCase(_repo_with(content, [_image()]), _make_uow()).execute(
                UpdateImageSelectionInput(str(content.id), [str(uuid.uuid4())])
            )

    def test_missing_content_is_404(self):
        with pytest.raises(ResourceNotFound):
            UpdateImageSelectionUseCase(_repo_with(None), _make_uow()).execute(UpdateImageSelectionInput(str(uuid.uuid4()), []))


class TestBuildRegenerationPrompt:
    def test_appends_and_replaces_previous_adjustment(self):
        prompt = build_regeneration_prompt("base\n\n[USER ADJUSTMENT] old", "  new ")

        assert prompt == "base\n\n[USER ADJUSTMENT] new"

    def test_without_instructions_returns_stripped_base(self):
        assert build_regeneration_prompt("base\n[USER ADJUSTMENT] x", "  ") == "base"

    def test_truncates_to_max_chars(self):
        assert len(build_regeneration_prompt("a" * 5000, None)) == 3000


class TestRegenerateImagesUseCase:
    def _run(self, content, images, input=None, admin=False, repo_content="same"):
        repo = _repo_with(content if repo_content == "same" else repo_content, images)
        dispatcher = MagicMock()
        with (
            patch(f"{_MUT}.assert_workspace_access"),
            patch("src.infra.gateways.storage.s3_image_uploader.delete_images_for_content") as delete,
            patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher),
            patch(f"{_GATE}.is_internal_admin", return_value=admin),
            patch(f"{_GATE}.resolve_image_model"),
        ):
            result = RegenerateImagesUseCase(repo, _make_uow()).execute(
                input or RegenerateImagesInput(str(content.id), _ACCOUNT, "u@x.com")
            )
        return result, repo, dispatcher, delete

    def test_replaces_images_sets_generating_and_dispatches(self):
        content = _content(status="draft")

        result, repo, dispatcher, delete = self._run(content, [_image(prompt="base")])

        delete.assert_called_once_with(content.workspace_id, content.id)
        repo.delete_images.assert_called_once_with(content.id)
        assert content.status == "generating"
        key, payload = dispatcher.dispatch.call_args.args
        assert key == WorkerKey.content_generate_images
        assert payload["image_prompt"] == "base"
        assert "image_model" not in payload
        assert result == {"content_id": str(content.id), "status": "generating"}

    def test_forwards_instructions_and_admin_image_model(self):
        content = _content(status="review")
        input = RegenerateImagesInput(str(content.id), _ACCOUNT, _ADMIN, instructions="more blue", image_model="gpt-image")

        _, _, dispatcher, _ = self._run(content, [_image(prompt="base")], input, admin=True)

        payload = dispatcher.dispatch.call_args.args[1]
        assert payload["image_prompt"] == "base\n\n[USER ADJUSTMENT] more blue"
        assert payload["image_model"] == "gpt-image"

    def test_non_admin_image_model_is_403(self):
        with pytest.raises(CodedError) as exc:
            RegenerateImagesUseCase(MagicMock(), _make_uow()).execute(
                RegenerateImagesInput(str(uuid.uuid4()), _ACCOUNT, "u@x.com", image_model="x")
            )

        assert exc.value.status_code == 403

    def test_non_regenerable_status_is_422(self):
        with pytest.raises(Unprocessable):
            self._run(_content(status="ready"), [_image(prompt="p")])

    def test_no_base_prompt_is_422(self):
        with pytest.raises(Unprocessable):
            self._run(_content(status="draft"), [_image()])

    def test_missing_is_404(self):
        with pytest.raises(ResourceNotFound):
            self._run(_content(), [], RegenerateImagesInput(str(uuid.uuid4()), _ACCOUNT, "u@x.com"), repo_content=None)


class TestRetryImagesUseCase:
    def test_resumes_from_stored_payload(self):
        content = _content(status="failed", generation_payload={"image_prompt": "p", "n": 2})
        dispatcher = MagicMock()
        with (
            patch(f"{_MUT}.assert_workspace_access"),
            patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher),
        ):
            result = RetryImagesUseCase(_repo_with(content), _make_uow()).execute(ContentActionInput(str(content.id), _ACCOUNT))

        assert content.status == "generating"
        key, payload = dispatcher.dispatch.call_args.args
        assert key == WorkerKey.content_generate_images
        assert payload == {"content_id": str(content.id), "workspace_id": str(content.workspace_id), "image_prompt": "p", "n": 2}
        assert result["status"] == "generating"

    def test_non_retryable_status_is_422(self):
        with patch(f"{_MUT}.assert_workspace_access"), pytest.raises(Unprocessable):
            RetryImagesUseCase(_repo_with(_content(status="draft")), _make_uow()).execute(ContentActionInput(str(uuid.uuid4()), _ACCOUNT))

    def test_missing_payload_is_422(self):
        with patch(f"{_MUT}.assert_workspace_access"), pytest.raises(Unprocessable):
            RetryImagesUseCase(_repo_with(_content(status="failed")), _make_uow()).execute(ContentActionInput(str(uuid.uuid4()), _ACCOUNT))


class TestCreateImageVariantUseCase:
    def _image_with_content(self):
        image = _image()
        image.content = MagicMock()
        image.content.id = uuid.uuid4()
        image.content.workspace_id = uuid.uuid4()
        return image

    def test_returns_cached_variant_without_invoking(self):
        image = self._image_with_content()
        repo = MagicMock()
        repo.find_image.return_value = image
        repo.find_variant.return_value = MagicMock(image_url="u", method="smartcrop", crop_box=None, model=None)
        invoker = MagicMock()
        with patch("src.infra.gateways.jobs.factory.get_function_invoker", return_value=invoker):
            result = CreateImageVariantUseCase(repo, _make_uow()).execute(CreateImageVariantInput(str(image.id), "instagram"))

        invoker.invoke_sync.assert_not_called()
        assert result == {"image_url": "u", "method": "smartcrop", "crop_box": None, "model": None}

    def test_invokes_adapter_and_persists_variant(self):
        image = self._image_with_content()
        repo = MagicMock()
        repo.find_image.return_value = image
        repo.find_variant.return_value = None
        invoker = MagicMock()
        invoker.invoke_sync.return_value = {
            "image_url": "new", "method": "outpaint", "crop_box": {"x": 1}, "model": "gpt-image-1",
        }
        with patch("src.infra.gateways.jobs.factory.get_function_invoker", return_value=invoker):
            result = CreateImageVariantUseCase(repo, _make_uow()).execute(
                CreateImageVariantInput(str(image.id), "instagram", crop_box={"x": 1})
            )

        key, payload = invoker.invoke_sync.call_args.args
        assert key == FunctionKey.image_adapter
        assert payload["source_url"] == image.image_url
        assert payload["crop_box"] == {"x": 1}
        repo.find_variant.assert_not_called()
        repo.replace_variant.assert_called_once_with(
            image.id, "instagram", "new", "outpaint", {"x": 1}, model="gpt-image-1"
        )
        assert result == {"image_url": "new", "method": "outpaint", "crop_box": {"x": 1}, "model": "gpt-image-1"}

    def test_smartcrop_variant_persists_no_model(self):
        image = self._image_with_content()
        repo = MagicMock()
        repo.find_image.return_value = image
        repo.find_variant.return_value = None
        invoker = MagicMock()
        invoker.invoke_sync.return_value = {
            "image_url": "new", "method": "smartcrop", "crop_box": {"x": 1}, "model": None,
        }
        with patch("src.infra.gateways.jobs.factory.get_function_invoker", return_value=invoker):
            result = CreateImageVariantUseCase(repo, _make_uow()).execute(
                CreateImageVariantInput(str(image.id), "instagram", crop_box={"x": 1})
            )

        repo.replace_variant.assert_called_once_with(
            image.id, "instagram", "new", "smartcrop", {"x": 1}, model=None
        )
        assert result["model"] is None

    def test_unsupported_platform_is_400(self):
        with pytest.raises(BadRequest):
            CreateImageVariantUseCase(MagicMock(), _make_uow()).execute(CreateImageVariantInput(str(uuid.uuid4()), "linkedin"))

    def test_missing_image_is_404(self):
        repo = MagicMock()
        repo.find_image.return_value = None
        with pytest.raises(ResourceNotFound):
            CreateImageVariantUseCase(repo, _make_uow()).execute(CreateImageVariantInput(str(uuid.uuid4()), "instagram"))
