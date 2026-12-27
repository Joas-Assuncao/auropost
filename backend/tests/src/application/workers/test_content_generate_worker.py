import uuid
from unittest.mock import MagicMock, patch

from src.application.workers.content_generate_worker import (
    ContentGenerateWorkerHandler,
    _parse_ai_response,
)
from src.infra.database.models.legacy.content import ContentStatus

_MODULE = "src.application.workers.content_generate_worker"

VISUAL_IDENTITY = "Editorial lifestyle photography, soft natural daylight, warm earthy tones, shallow depth of field, cozy mood."

_NEW_AI_RESPONSE = (
    '{"concept": "Empty wardrobe with a price tag still attached.", '
    '"title": "Summer Sale!", '
    '"caption": "Shop now! #fashion #summer", '
    '"post_type": "offer", '
    '"visual_format": "editorial_photo", '
    '"scene_description": "Bright summer clothes on a wooden table, soft daylight", '
    '"overlay_text": null, '
    '"design_direction": "50mm lens, top-down, soft window light, warm tones"}'
)

_LEGACY_AI_RESPONSE = (
    '{"concept": "Idea.", "title": "T", "caption": "C #tag", '
    '"post_type": "educational", "image_subject": "Person reading a book"}'
)


def _make_event(content_id: str | None = None, workspace_id: str | None = None) -> dict:
    return {
        "content_id": content_id or str(uuid.uuid4()),
        "workspace_id": workspace_id or str(uuid.uuid4()),
        "topic": "Summer collection launch",
    }


def _make_mock_profile(visual_identity: str = VISUAL_IDENTITY) -> MagicMock:
    profile = MagicMock()
    profile.business_description = "A fashion brand"
    profile.visual_identity = visual_identity
    profile.visual_preference = "auto"
    return profile


def _make_mock_workspace() -> MagicMock:
    workspace = MagicMock()
    workspace.industry = "Fashion"
    return workspace


def _make_mock_session_with_side_effects(profile, workspace, content):
    mock_session = MagicMock()
    mock_session.query.return_value.filter.return_value.first.side_effect = [
        profile,
        workspace,
        content,
    ]
    return mock_session


def _scope(session):
    ctx = MagicMock()
    ctx.__enter__ = MagicMock(return_value=session)
    ctx.__exit__ = MagicMock(return_value=False)
    return ctx


class TestParseAiResponse:
    def test_parses_clean_json(self):
        raw = '{"title": "Test Title", "caption": "Test caption #hashtag"}'
        result = _parse_ai_response(raw)
        assert result == {"title": "Test Title", "caption": "Test caption #hashtag"}

    def test_parses_json_in_markdown_code_block(self):
        raw = '```json\n{"title": "Test", "caption": "Caption #tag"}\n```'
        result = _parse_ai_response(raw)
        assert result == {"title": "Test", "caption": "Caption #tag"}

    def test_returns_none_for_invalid_json(self):
        result = _parse_ai_response("This is not JSON at all")
        assert result is None

    def test_extracts_json_embedded_in_text(self):
        raw = 'Here is your content:\n{"title": "T", "caption": "C"}\nHope you like it!'
        result = _parse_ai_response(raw)
        assert result == {"title": "T", "caption": "C"}


class TestWorkerHandler:
    def test_updates_content_and_dispatches_image_on_success(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = _make_event(content_id, workspace_id)

        mock_profile = _make_mock_profile()
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()
        mock_content.id = uuid.UUID(content_id)

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)

        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _NEW_AI_RESPONSE

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker") as mock_dispatch, \
             patch(f"{_MODULE}.generate_embedding", return_value=None):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.title == "Summer Sale!"
        assert mock_content.caption == "Shop now! #fashion #summer"
        assert mock_content.visual_format == "editorial_photo"
        mock_dispatch.assert_called_once()
        dispatched_prompt = mock_dispatch.call_args.kwargs["image_prompt"]
        assert "[SCENE]" in dispatched_prompt
        assert "Bright summer clothes on a wooden table" in dispatched_prompt
        assert VISUAL_IDENTITY in dispatched_prompt

    def test_visual_identity_generated_when_empty(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = _make_event(content_id, workspace_id)

        mock_profile = _make_mock_profile(visual_identity="")
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)

        generated_identity = "Editorial photography, warm tones, lifestyle mood."
        mock_provider = MagicMock()
        mock_provider.generate_content.side_effect = [generated_identity, _NEW_AI_RESPONSE]

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker"), \
             patch(f"{_MODULE}.generate_embedding", return_value=None):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_profile.visual_identity == generated_identity
        assert mock_provider.generate_content.call_count == 2

    def test_visual_identity_reused_when_present(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = _make_event(content_id, workspace_id)

        mock_profile = _make_mock_profile(visual_identity=VISUAL_IDENTITY)
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _NEW_AI_RESPONSE

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker"), \
             patch(f"{_MODULE}.generate_embedding", return_value=None):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_provider.generate_content.call_count == 1

    def test_recent_history_injected_into_prompt(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = _make_event(content_id, workspace_id)

        mock_profile = _make_mock_profile()
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()

        recent = [
            {"concept": "Previous coffee concept", "visual_format": "editorial_photo"},
        ]

        captured_prompts = []

        def capture_generate(system, user):
            captured_prompts.append(user)
            return _NEW_AI_RESPONSE

        mock_provider.generate_content.side_effect = capture_generate

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=recent), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker"), \
             patch(f"{_MODULE}.generate_embedding", return_value=None):
            ContentGenerateWorkerHandler().handle(event)

        assert any("Previous coffee concept" in p for p in captured_prompts)
        assert any("Recent posts" in p for p in captured_prompts)

    def test_legacy_image_subject_fallback_accepted(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = _make_event(content_id, workspace_id)

        mock_profile = _make_mock_profile()
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _LEGACY_AI_RESPONSE

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker") as mock_dispatch, \
             patch(f"{_MODULE}.generate_embedding", return_value=None):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.title == "T"
        mock_dispatch.assert_called_once()

    def test_marks_content_draft_when_no_scene(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = _make_event(content_id, workspace_id)

        mock_profile = _make_mock_profile()
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)

        ai_response = (
            '{"concept": "Idea", "title": "Sale!", "caption": "Buy now! #fashion", '
            '"post_type": "offer", "visual_format": "editorial_photo", '
            '"scene_description": "", "overlay_text": null, "design_direction": "..."}'
        )
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = ai_response

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker") as mock_dispatch, \
             patch(f"{_MODULE}.generate_embedding", return_value=None):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.status == ContentStatus.draft
        mock_dispatch.assert_not_called()

    def test_marks_content_failed_when_parse_fails_after_retries(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = _make_event(content_id, workspace_id)

        mock_profile = _make_mock_profile()
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = "This is not valid JSON at all"

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.status == ContentStatus.failed
        assert mock_content.failure_code == "GENERATION_AI_PARSE_FAILED"
        assert mock_provider.generate_content.call_count == 2

    def test_marks_content_failed_when_profile_not_found(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = _make_event(content_id, workspace_id)

        mock_content = MagicMock()

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            None,
            MagicMock(),
            mock_content,
        ]

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.status == ContentStatus.failed
        assert mock_content.failure_code == "GENERATION_PROFILE_MISSING"

    def test_marks_content_failed_on_unhandled_exception(self):
        content_id = str(uuid.uuid4())
        event = _make_event(content_id)

        mock_content = MagicMock()

        first_scope = MagicMock()
        first_scope.__enter__ = MagicMock(side_effect=RuntimeError("DB down"))
        first_scope.__exit__ = MagicMock(return_value=False)

        second_session = MagicMock()
        second_session.query.return_value.filter.return_value.first.return_value = mock_content

        with patch(
            f"{_MODULE}.session_scope",
            side_effect=[first_scope, _scope(second_session)],
        ):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.status == ContentStatus.failed
        assert mock_content.failure_code == "GENERATION_INTERNAL"


_BLOG_AI_RESPONSE = (
    '{"title": "Como escolher o café certo", '
    '"slug": "como-escolher-o-cafe-certo", '
    '"meta_description": "Aprenda como escolher o café certo com dicas práticas sobre torra, moagem e origem para melhorar sua rotina.", '
    '"excerpt": "Dicas práticas para escolher o café ideal.", '
    '"keywords": ["café certo", "torra"], '
    '"outline": [{"h2": "Como escolher", "h3": []}], '
    '"body_markdown": "## Como escolher\\n\\nEscolha o café certo considerando torra e origem para uma experiência melhor todos os dias, com atenção à moagem ideal para cada método de preparo.", '
    '"reading_time_min": 3}'
)


class TestBlogArticleHandler:
    def test_generates_blog_article_without_dispatching_image_worker(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = {
            "content_id": content_id,
            "workspace_id": workspace_id,
            "topic": "Café especial",
            "content_type": "blog_article",
            "target_keywords": ["café certo"],
            "word_count": 600,
        }

        mock_profile = _make_mock_profile()
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _BLOG_AI_RESPONSE

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker") as mock_dispatch, \
             patch(f"{_MODULE}.generate_embedding", return_value=None):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.title == "Como escolher o café certo"
        assert mock_content.caption == "Dicas práticas para escolher o café ideal."
        assert "## Como escolher" in mock_content.body
        assert mock_content.doc_metadata["slug"] == "como-escolher-o-cafe-certo"
        assert mock_content.doc_metadata["keywords"] == ["café certo", "torra"]
        assert "seo" in mock_content.doc_metadata
        assert mock_content.status == ContentStatus.draft
        mock_dispatch.assert_not_called()

    def test_marks_failed_when_ai_response_missing_required_keys(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = {
            "content_id": content_id,
            "workspace_id": workspace_id,
            "topic": "Café especial",
            "content_type": "blog_article",
        }

        mock_profile = _make_mock_profile()
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = '{"title": "Sem os outros campos"}'

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker") as mock_dispatch:
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.status == ContentStatus.failed
        assert mock_content.failure_code == "GENERATION_AI_PARSE_FAILED"
        mock_dispatch.assert_not_called()

    def test_marks_failed_for_unknown_content_type(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = {
            "content_id": content_id,
            "workspace_id": workspace_id,
            "topic": "Algo",
            "content_type": "not_a_real_format",
        }
        mock_content = MagicMock()
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_content

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.status == ContentStatus.failed
        assert mock_content.failure_code == "GENERATION_UNKNOWN_FORMAT"


_EMAIL_AI_RESPONSE = (
    '{"subject": "Novidades da semana", '
    '"subject_variants": ["Vem conferir!", "Não perca essa"], '
    '"preheader": "Coisas boas te esperam.", '
    '"blocks": [{"type": "heading", "text": "Oi!"}, {"type": "paragraph", "text": "Confira as novidades."}], '
    '"cta": {"label": "Ver agora", "url_placeholder": "https://example.com"}, '
    '"plain_text": "Oi! Confira as novidades."}'
)


class TestEmailCampaignHandler:
    def test_generates_email_without_hero_image(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = {
            "content_id": content_id,
            "workspace_id": workspace_id,
            "topic": "Lançamento de coleção",
            "content_type": "email_campaign",
            "objective": "promotion",
        }

        mock_profile = _make_mock_profile()
        mock_profile.color_palette = ["#123456"]
        mock_workspace = _make_mock_workspace()
        mock_workspace.name = "Café Aroma"
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _EMAIL_AI_RESPONSE

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker") as mock_dispatch, \
             patch(f"{_MODULE}.generate_embedding", return_value=None):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.title == "Novidades da semana"
        assert mock_content.caption == "Coisas boas te esperam."
        assert mock_content.doc_metadata["subject"] == "Novidades da semana"
        assert mock_content.doc_metadata["subject_variants"] == ["Vem conferir!", "Não perca essa"]
        assert "Café Aroma" in mock_content.doc_metadata["html"]
        assert "Ver agora" in mock_content.doc_metadata["html"]
        assert mock_content.status == ContentStatus.draft
        mock_dispatch.assert_not_called()

    def test_dispatches_hero_image_worker_when_requested(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = {
            "content_id": content_id,
            "workspace_id": workspace_id,
            "topic": "Lançamento de coleção",
            "content_type": "email_campaign",
            "include_hero_image": True,
        }

        mock_profile = _make_mock_profile()
        mock_profile.color_palette = ["#123456"]
        mock_workspace = _make_mock_workspace()
        mock_workspace.name = "Café Aroma"
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _EMAIL_AI_RESPONSE

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker") as mock_dispatch, \
             patch(f"{_MODULE}.generate_embedding", return_value=None):
            ContentGenerateWorkerHandler().handle(event)

        mock_dispatch.assert_called_once()
        assert mock_dispatch.call_args.kwargs["image_prompt"]

    def test_marks_failed_when_ai_response_missing_required_keys(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = {
            "content_id": content_id,
            "workspace_id": workspace_id,
            "topic": "Lançamento",
            "content_type": "email_campaign",
        }

        mock_profile = _make_mock_profile()
        mock_profile.color_palette = ["#123456"]
        mock_workspace = _make_mock_workspace()
        mock_workspace.name = "Café Aroma"
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = '{"subject": "Só isso"}'

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker") as mock_dispatch:
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.status == ContentStatus.failed
        assert mock_content.failure_code == "GENERATION_AI_PARSE_FAILED"
        mock_dispatch.assert_not_called()


_VIDEO_SCRIPT_AI_RESPONSE = (
    '{"hook": "Você está fazendo café errado.", '
    '"concept": "Mostrar o erro mais comum ao preparar café coado.", '
    '"duration_s": 30, '
    '"beats": ['
    '{"index": 0, "start_s": 0, "end_s": 15, "voiceover": "A maioria erra na moagem.", '
    '"on_screen_text": "Erro #1", "shot_direction": "Close-up no moedor de café", "b_roll": "Grãos caindo"}, '
    '{"index": 1, "start_s": 15, "end_s": 30, "voiceover": "Ajuste a moagem pro seu método.", '
    '"on_screen_text": "A solução", "shot_direction": "Mãos ajustando o moedor", "b_roll": ""}'
    '], '
    '"cta": {"label": "Salva esse vídeo", "url_placeholder": "https://example.com"}, '
    '"caption": "Você está fazendo café errado — salva esse vídeo!", '
    '"hashtags": ["cafe", "coffeetips"], '
    '"audio_suggestion": "Beat eletrônico suave e crescente"}'
)


class TestVideoScriptHandler:
    def test_generates_script_without_storyboard(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = {
            "content_id": content_id,
            "workspace_id": workspace_id,
            "topic": "Erro comum ao coar café",
            "content_type": "video_script",
            "duration_s": 30,
        }

        mock_profile = _make_mock_profile()
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _VIDEO_SCRIPT_AI_RESPONSE

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker") as mock_dispatch, \
             patch(f"{_MODULE}.generate_embedding", return_value=None):
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.title == "Você está fazendo café errado."
        assert mock_content.doc_metadata["duration_s"] == 30
        assert len(mock_content.doc_metadata["beats"]) == 2
        assert "Erro #1" in mock_content.body
        assert mock_content.status == ContentStatus.draft
        mock_dispatch.assert_not_called()

    def test_dispatches_storyboard_worker_with_one_slide_per_beat(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = {
            "content_id": content_id,
            "workspace_id": workspace_id,
            "topic": "Erro comum ao coar café",
            "content_type": "video_script",
            "duration_s": 30,
            "storyboard": True,
        }

        mock_profile = _make_mock_profile()
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _VIDEO_SCRIPT_AI_RESPONSE

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker") as mock_dispatch, \
             patch(f"{_MODULE}.generate_embedding", return_value=None):
            ContentGenerateWorkerHandler().handle(event)

        mock_dispatch.assert_called_once()
        slides = mock_dispatch.call_args.kwargs["slides"]
        assert len(slides) == 2
        assert slides[0]["slide_index"] == 0
        assert slides[0]["overlay_text"] == "Erro #1"
        assert slides[1]["overlay_text"] == "A solução"

    def test_marks_failed_when_ai_response_missing_required_keys(self):
        content_id = str(uuid.uuid4())
        workspace_id = str(uuid.uuid4())
        event = {
            "content_id": content_id,
            "workspace_id": workspace_id,
            "topic": "Erro comum ao coar café",
            "content_type": "video_script",
        }

        mock_profile = _make_mock_profile()
        mock_workspace = _make_mock_workspace()
        mock_content = MagicMock()

        mock_session = _make_mock_session_with_side_effects(mock_profile, mock_workspace, mock_content)
        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = '{"hook": "Só isso"}'

        with patch(f"{_MODULE}.session_scope", return_value=_scope(mock_session)), \
             patch(f"{_MODULE}._get_provider", return_value=mock_provider), \
             patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch.object(ContentGenerateWorkerHandler, "_dispatch_image_worker") as mock_dispatch:
            ContentGenerateWorkerHandler().handle(event)

        assert mock_content.status == ContentStatus.failed
        assert mock_content.failure_code == "GENERATION_AI_PARSE_FAILED"
        mock_dispatch.assert_not_called()
