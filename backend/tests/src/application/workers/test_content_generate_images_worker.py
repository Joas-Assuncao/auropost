import uuid
from unittest.mock import MagicMock, patch

from src.application.workers.content_generate_images_worker import (
    ContentGenerateImagesWorkerHandler,
)
from src.infra.database.models.legacy.content import ContentStatus
from src.infra.gateways.image.base import GeneratedImage
from src.infra.gateways.image.fallback_provider import AllImageProvidersFailedError

_MODULE = "src.application.workers.content_generate_images_worker"


def _make_event(content_id=None, workspace_id=None, image_prompt="a beautiful scene", n=4):
    return {
        "content_id": str(content_id or uuid.uuid4()),
        "workspace_id": str(workspace_id or uuid.uuid4()),
        "image_prompt": image_prompt,
        "n": n,
    }


def _make_mock_session(content=None, existing_indexes=(), workspace=None):
    session = MagicMock()
    filtered = session.query.return_value.filter.return_value
    filtered.first.return_value = content
    filtered.__iter__ = lambda _self: iter([(i,) for i in existing_indexes])

    if workspace is not None:
        from src.infra.database.models.legacy.organization import Workspace

        def query(model):
            result = MagicMock()
            result.filter.return_value.first.return_value = (
                workspace if model is Workspace else content
            )
            result.filter.return_value.__iter__ = lambda _self: iter(
                [(i,) for i in existing_indexes]
            )
            return result

        session.query.side_effect = query
    return session


def _scope(session):
    ctx = MagicMock()
    ctx.__enter__ = MagicMock(return_value=session)
    ctx.__exit__ = MagicMock(return_value=False)
    return ctx


def _make_carousel_event(content_id=None, workspace_id=None, slides=None):
    return {
        "content_id": str(content_id or uuid.uuid4()),
        "workspace_id": str(workspace_id or uuid.uuid4()),
        "slides": slides
        or [
            {"slide_index": 0, "image_prompt": "p0", "overlay_text": "t0"},
            {"slide_index": 1, "image_prompt": "p1", "overlay_text": "t1"},
        ],
    }


class TestContentGenerateImagesWorkerHandler:
    def test_creates_content_images_and_marks_draft_on_success(self):
        content_id = uuid.uuid4()
        workspace_id = uuid.uuid4()
        event = _make_event(content_id, workspace_id, n=2)

        mock_content = MagicMock()
        mock_session = _make_mock_session(mock_content)

        generated = [
            GeneratedImage(data=b"img1", model="higgsfield/seedream"),
            GeneratedImage(data=b"img2", model="higgsfield/seedream"),
        ]
        mock_provider = MagicMock()
        mock_provider.generate_batch.return_value = generated

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}.upload_image", return_value="https://s3.example.com/img.png"):
            ContentGenerateImagesWorkerHandler().handle(event)

        assert mock_content.status == ContentStatus.draft
        assert mock_session.add.call_count == 2

    def test_marks_content_failed_when_all_providers_fail(self):
        mock_content = MagicMock()
        mock_session = _make_mock_session(mock_content)

        mock_provider = MagicMock()
        mock_provider.generate_batch.side_effect = AllImageProvidersFailedError("all failed")

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)):
            ContentGenerateImagesWorkerHandler().handle(_make_event())

        assert mock_content.status == ContentStatus.failed

    def test_marks_content_failed_on_unexpected_exception(self):
        mock_content = MagicMock()
        mock_session = _make_mock_session(mock_content)

        mock_provider = MagicMock()
        mock_provider.generate_batch.side_effect = RuntimeError("unexpected")

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)):
            ContentGenerateImagesWorkerHandler().handle(_make_event())

        assert mock_content.status == ContentStatus.failed

    def test_carousel_marks_only_first_slide_selected(self):
        mock_content = MagicMock()
        mock_session = _make_mock_session(mock_content)

        mock_provider = MagicMock()
        mock_provider.generate_batch.side_effect = lambda prompt, n, **_: [
            GeneratedImage(data=b"img", model="gpt-image-2")
        ]

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}.upload_image", return_value="https://s3.example.com/img.png"):
            ContentGenerateImagesWorkerHandler().handle(_make_carousel_event())

        added = [call.args[0] for call in mock_session.add.call_args_list]
        assert len(added) == 2
        selected_flags = {img.slide_index: img.selected for img in added}
        assert selected_flags == {0: True, 1: False}
        assert mock_content.status == ContentStatus.draft

    def test_carousel_resumes_only_missing_slides(self):
        mock_content = MagicMock()
        mock_session = _make_mock_session(mock_content, existing_indexes=(0,))

        mock_provider = MagicMock()
        mock_provider.generate_batch.return_value = [GeneratedImage(data=b"img", model="gpt-image-2")]

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}.upload_image", return_value="https://s3.example.com/img.png"):
            ContentGenerateImagesWorkerHandler().handle(_make_carousel_event())

        assert mock_provider.generate_batch.call_count == 1
        added = [call.args[0] for call in mock_session.add.call_args_list]
        assert len(added) == 1
        assert added[0].slide_index == 1
        assert added[0].selected is False

    def test_single_content_debits_one_unit_regardless_of_n(self):
        mock_content = MagicMock()
        mock_workspace = MagicMock()
        mock_session = _make_mock_session(mock_content, workspace=mock_workspace)

        generated = [
            GeneratedImage(data=b"img1", model="gpt-image-1"),
            GeneratedImage(data=b"img2", model="gpt-image-1"),
        ]
        mock_provider = MagicMock()
        mock_provider.generate_batch.return_value = generated

        event = _make_event(n=2)
        event["debit_quota"] = True

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}.upload_image", return_value="https://s3.example.com/img.png"), \
             patch(f"{_MODULE}.increment_usage") as mock_increment:
            ContentGenerateImagesWorkerHandler().handle(event)

        mock_increment.assert_called_once_with(mock_session, mock_workspace.organization_id, by=1)

    def test_carousel_debits_one_unit_per_slide(self):
        mock_content = MagicMock()
        mock_workspace = MagicMock()
        mock_session = _make_mock_session(mock_content, workspace=mock_workspace)

        mock_provider = MagicMock()
        mock_provider.generate_batch.side_effect = lambda prompt, n, **_: [
            GeneratedImage(data=b"img", model="gpt-image-1")
        ]

        event = _make_carousel_event()
        event["debit_quota"] = True

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}.upload_image", return_value="https://s3.example.com/img.png"), \
             patch(f"{_MODULE}.increment_usage") as mock_increment:
            ContentGenerateImagesWorkerHandler().handle(event)

        mock_increment.assert_called_once_with(mock_session, mock_workspace.organization_id, by=2)

    def test_does_nothing_when_content_not_found(self):
        mock_session = _make_mock_session(content=None)

        generated = [GeneratedImage(data=b"img", model="model")]
        mock_provider = MagicMock()
        mock_provider.generate_batch.return_value = generated

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}.upload_image", return_value="https://s3.example.com/x.png"):
            ContentGenerateImagesWorkerHandler().handle(_make_event())

        mock_session.add.assert_not_called()

    def test_auto_schedule_creates_pending_publication_on_success(self):
        mock_content = MagicMock()
        mock_session = _make_mock_session(mock_content)

        generated = [GeneratedImage(data=b"img", model="model")]
        mock_provider = MagicMock()
        mock_provider.generate_batch.return_value = generated

        event = _make_event(n=1)
        event["auto_schedule"] = {"platforms": ["instagram", "facebook"], "planned_date": "2026-06-01"}

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}.upload_image", return_value="https://s3.example.com/img.png"), \
             patch(f"{_MODULE}.create_pending_schedule") as mock_create_schedule:
            ContentGenerateImagesWorkerHandler().handle(event)

        mock_create_schedule.assert_called_once()
        args = mock_create_schedule.call_args.args
        assert args[3] == "instagram"

    def test_auto_schedule_tries_next_platform_when_first_ineligible(self):
        from src.application.services.schedule_creation import ScheduleCreationError

        mock_content = MagicMock()
        mock_session = _make_mock_session(mock_content)

        generated = [GeneratedImage(data=b"img", model="model")]
        mock_provider = MagicMock()
        mock_provider.generate_batch.return_value = generated

        event = _make_event(n=1)
        event["auto_schedule"] = {"platforms": ["instagram", "facebook"], "planned_date": "2026-06-01"}

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}.upload_image", return_value="https://s3.example.com/img.png"), \
             patch(
                 f"{_MODULE}.create_pending_schedule",
                 side_effect=[ScheduleCreationError(422, "no account"), MagicMock()],
             ) as mock_create_schedule:
            ContentGenerateImagesWorkerHandler().handle(event)

        assert mock_create_schedule.call_count == 2
        assert mock_content.status == ContentStatus.draft

    def test_auto_schedule_failure_does_not_fail_generation(self):
        from src.application.services.schedule_creation import ScheduleCreationError

        mock_content = MagicMock()
        mock_session = _make_mock_session(mock_content)

        generated = [GeneratedImage(data=b"img", model="model")]
        mock_provider = MagicMock()
        mock_provider.generate_batch.return_value = generated

        event = _make_event(n=1)
        event["auto_schedule"] = {"platforms": ["instagram"], "planned_date": "2026-06-01"}

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}.upload_image", return_value="https://s3.example.com/img.png"), \
             patch(
                 f"{_MODULE}.create_pending_schedule",
                 side_effect=ScheduleCreationError(422, "no account"),
             ):
            ContentGenerateImagesWorkerHandler().handle(event)

        assert mock_content.status == ContentStatus.draft

    def test_image_model_override_is_forwarded_to_get_image_provider(self):
        mock_content = MagicMock()
        mock_session = _make_mock_session(mock_content)

        generated = [GeneratedImage(data=b"img", model="gemini-2.5-flash-image")]
        mock_provider = MagicMock()
        mock_provider.generate_batch.return_value = generated

        event = _make_event(n=1)
        event["image_model"] = "gemini:gemini-2.5-flash-image"

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider) as mock_get_provider, \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}.upload_image", return_value="https://s3.example.com/img.png"):
            ContentGenerateImagesWorkerHandler().handle(event)

        mock_get_provider.assert_called_once_with("gemini:gemini-2.5-flash-image")

    def test_provider_cache_does_not_leak_override_across_invocations(self):
        import src.application.workers.content_generate_images_worker as worker_module

        worker_module._image_providers.clear()

        default_provider = MagicMock()
        default_provider.generate_batch.return_value = [GeneratedImage(data=b"x", model="default")]
        override_provider = MagicMock()
        override_provider.generate_batch.return_value = [GeneratedImage(data=b"y", model="gpt-image-2")]

        def fake_get_image_provider(image_model=None):
            return override_provider if image_model else default_provider

        with patch(f"{_MODULE}.get_image_provider", side_effect=fake_get_image_provider):
            provider_override = worker_module._get_image_provider("gpt:gpt-image-2")
            provider_default = worker_module._get_image_provider(None)

        assert provider_override is override_provider
        assert provider_default is default_provider
        assert provider_override is not provider_default

        worker_module._image_providers.clear()

    def test_no_auto_schedule_when_field_absent(self):
        mock_content = MagicMock()
        mock_session = _make_mock_session(mock_content)

        generated = [GeneratedImage(data=b"img", model="model")]
        mock_provider = MagicMock()
        mock_provider.generate_batch.return_value = generated

        with patch(f"{_MODULE}._get_image_provider", return_value=mock_provider), \
             patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}.upload_image", return_value="https://s3.example.com/img.png"), \
             patch(f"{_MODULE}.create_pending_schedule") as mock_create_schedule:
            ContentGenerateImagesWorkerHandler().handle(_make_event(n=1))

        mock_create_schedule.assert_not_called()


def _make_profile_workspace_session(profile=None, workspace=None):
    session = MagicMock()
    query_results = {}

    def query(model):
        result = MagicMock()
        result.filter.return_value.first.return_value = query_results.get(model)
        return result

    from src.infra.database.models.legacy.organization import (
        OnboardingProfile,
        Workspace,
    )

    query_results[OnboardingProfile] = profile
    query_results[Workspace] = workspace
    session.query.side_effect = query
    return session


class TestLoadReferences:
    def test_returns_anchor_and_logo_when_both_present(self):
        from src.application.workers.content_generate_images_worker import (
            _load_references,
        )

        profile = MagicMock(anchor_status="done", anchor_image_url="https://cdn.example.com/anchor.png")
        workspace = MagicMock(logo_url="https://cdn.example.com/logo.png")
        session = _make_profile_workspace_session(profile, workspace)

        mock_anchor_response = MagicMock(content=b"anchor-bytes", headers={"content-type": "image/png"})
        mock_anchor_response.raise_for_status.return_value = None
        mock_logo_response = MagicMock(content=b"logo-bytes", headers={"content-type": "image/png"})
        mock_logo_response.raise_for_status.return_value = None

        mock_client = MagicMock()
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_client.get.side_effect = [mock_anchor_response, mock_logo_response]

        with patch(f"{_MODULE}.httpx.Client", return_value=mock_client):
            references = _load_references(session, uuid.uuid4())

        assert len(references) == 2
        assert references[0].data == b"anchor-bytes"
        assert references[0].label == "brand visual anchor"
        assert references[1].data == b"logo-bytes"
        assert references[1].label == "real brand logo"

    def test_returns_only_anchor_when_workspace_has_no_logo(self):
        from src.application.workers.content_generate_images_worker import (
            _load_references,
        )

        profile = MagicMock(anchor_status="done", anchor_image_url="https://cdn.example.com/anchor.png")
        workspace = MagicMock(logo_url=None)
        session = _make_profile_workspace_session(profile, workspace)

        mock_anchor_response = MagicMock(content=b"anchor-bytes", headers={"content-type": "image/png"})
        mock_anchor_response.raise_for_status.return_value = None

        mock_client = MagicMock()
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_client.get.return_value = mock_anchor_response

        with patch(f"{_MODULE}.httpx.Client", return_value=mock_client):
            references = _load_references(session, uuid.uuid4())

        assert len(references) == 1
        assert references[0].label == "brand visual anchor"

    def test_returns_empty_list_when_neither_anchor_nor_logo_exist(self):
        from src.application.workers.content_generate_images_worker import (
            _load_references,
        )

        profile = MagicMock(anchor_status="pending", anchor_image_url=None)
        workspace = MagicMock(logo_url=None)
        session = _make_profile_workspace_session(profile, workspace)

        references = _load_references(session, uuid.uuid4())

        assert references == []

    def test_logo_download_failure_still_returns_anchor(self):
        from src.application.workers.content_generate_images_worker import (
            _load_references,
        )

        profile = MagicMock(anchor_status="done", anchor_image_url="https://cdn.example.com/anchor.png")
        workspace = MagicMock(logo_url="https://cdn.example.com/logo.png")
        session = _make_profile_workspace_session(profile, workspace)

        mock_anchor_response = MagicMock(content=b"anchor-bytes", headers={"content-type": "image/png"})
        mock_anchor_response.raise_for_status.return_value = None

        mock_client = MagicMock()
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_client.get.side_effect = [mock_anchor_response, RuntimeError("network down")]

        with patch(f"{_MODULE}.httpx.Client", return_value=mock_client):
            references = _load_references(session, uuid.uuid4())

        assert len(references) == 1
        assert references[0].label == "brand visual anchor"

    def test_no_profile_no_workspace_returns_empty_list(self):
        from src.application.workers.content_generate_images_worker import (
            _load_references,
        )

        session = _make_profile_workspace_session(profile=None, workspace=None)

        references = _load_references(session, uuid.uuid4())

        assert references == []
