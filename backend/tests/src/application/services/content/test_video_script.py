from src.application.services.content.video_script import render_script_markdown

_BEATS = [
    {
        "index": 0,
        "start_s": 0,
        "end_s": 15,
        "voiceover": "A maioria erra na moagem.",
        "on_screen_text": "Erro #1",
        "shot_direction": "Close-up no moedor de café",
        "b_roll": "Grãos caindo",
    },
    {
        "index": 1,
        "start_s": 15,
        "end_s": 30,
        "voiceover": "Ajuste a moagem pro seu método.",
        "on_screen_text": "A solução",
        "shot_direction": "Mãos ajustando o moedor",
        "b_roll": "",
    },
]

_CTA = {"label": "Salva esse vídeo", "url_placeholder": "https://example.com"}


class TestRenderScriptMarkdown:
    def test_includes_hook_as_title(self):
        result = render_script_markdown(
            hook="Você está fazendo café errado.",
            concept="Mostrar o erro mais comum.",
            duration_s=30,
            beats=_BEATS,
            cta=_CTA,
            caption="Legenda do vídeo",
            hashtags=["cafe", "coffeetips"],
            audio_suggestion="Beat eletrônico suave",
        )

        assert result.startswith("# Você está fazendo café errado.")

    def test_renders_timecodes_for_each_beat(self):
        result = render_script_markdown(
            hook="Hook",
            concept="Concept",
            duration_s=30,
            beats=_BEATS,
            cta=_CTA,
            caption="Legenda",
            hashtags=[],
            audio_suggestion="",
        )

        assert "[00:00 – 00:15]" in result
        assert "[00:15 – 00:30]" in result

    def test_includes_beat_fields(self):
        result = render_script_markdown(
            hook="Hook",
            concept="Concept",
            duration_s=30,
            beats=_BEATS,
            cta=_CTA,
            caption="Legenda",
            hashtags=[],
            audio_suggestion="",
        )

        assert "Close-up no moedor de café" in result
        assert "A maioria erra na moagem." in result
        assert "Erro #1" in result
        assert "Grãos caindo" in result

    def test_includes_cta_hashtags_and_audio_suggestion(self):
        result = render_script_markdown(
            hook="Hook",
            concept="Concept",
            duration_s=30,
            beats=_BEATS,
            cta=_CTA,
            caption="Legenda do vídeo",
            hashtags=["cafe", "coffeetips"],
            audio_suggestion="Beat eletrônico suave",
        )

        assert "Salva esse vídeo" in result
        assert "#cafe #coffeetips" in result
        assert "Beat eletrônico suave" in result

    def test_omits_cta_when_absent(self):
        result = render_script_markdown(
            hook="Hook",
            concept="Concept",
            duration_s=30,
            beats=_BEATS,
            cta=None,
            caption="Legenda",
            hashtags=[],
            audio_suggestion="",
        )

        assert "**CTA:**" not in result
