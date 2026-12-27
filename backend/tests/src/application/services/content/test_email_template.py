from src.application.services.content.email_template import (
    render_email_html,
    render_email_markdown,
)

_BLOCKS = [
    {"type": "heading", "text": "Novidades da semana"},
    {"type": "paragraph", "text": "Confira o que preparamos para você."},
    {"type": "bullets", "items": ["Item um", "Item dois"]},
]
_CTA = {"label": "Saiba mais", "url_placeholder": "https://example.com/promo"}


class TestRenderEmailHtml:
    def test_includes_subject_and_preheader(self):
        html = render_email_html("Minha Marca", "#123456", "Assunto do e-mail", "Preheader aqui", _BLOCKS, _CTA)
        assert "Assunto do e-mail" in html
        assert "Preheader aqui" in html

    def test_renders_all_block_types(self):
        html = render_email_html("Minha Marca", "#123456", "Assunto", "Pre", _BLOCKS, _CTA)
        assert "<h2" in html
        assert "Novidades da semana" in html
        assert "Confira o que preparamos" in html
        assert "<ul" in html
        assert "Item um" in html
        assert "Item dois" in html

    def test_renders_cta_with_url(self):
        html = render_email_html("Minha Marca", "#123456", "Assunto", "Pre", _BLOCKS, _CTA)
        assert "Saiba mais" in html
        assert 'href="https://example.com/promo"' in html

    def test_omits_cta_block_when_no_cta(self):
        html = render_email_html("Minha Marca", "#123456", "Assunto", "Pre", _BLOCKS, None)
        assert "Saiba mais" not in html

    def test_uses_inline_css_no_style_tag_dependency(self):
        html = render_email_html("Minha Marca", "#123456", "Assunto", "Pre", _BLOCKS, _CTA)
        assert 'style="' in html
        assert "<style>" not in html

    def test_never_includes_script_tag(self):
        html = render_email_html("Minha Marca", "#123456", "Assunto", "Pre", _BLOCKS, _CTA)
        assert "<script" not in html

    def test_escapes_html_in_block_text(self):
        malicious_blocks = [{"type": "paragraph", "text": "<script>alert(1)</script>"}]
        html = render_email_html("Marca", "#123456", "Assunto", "Pre", malicious_blocks, None)
        assert "<script>alert(1)</script>" not in html
        assert "&lt;script&gt;" in html

    def test_falls_back_to_default_color_when_none(self):
        html = render_email_html("Marca", None, "Assunto", "Pre", _BLOCKS, _CTA)
        assert "#111827" in html

    def test_includes_brand_name(self):
        html = render_email_html("Café Aroma", "#123456", "Assunto", "Pre", _BLOCKS, _CTA)
        assert "Café Aroma" in html


class TestRenderEmailMarkdown:
    def test_includes_subject_as_h1(self):
        md = render_email_markdown("Assunto do e-mail", "Preheader", _BLOCKS, _CTA)
        assert md.startswith("# Assunto do e-mail")

    def test_renders_blocks_as_markdown(self):
        md = render_email_markdown("Assunto", "Pre", _BLOCKS, _CTA)
        assert "## Novidades da semana" in md
        assert "Confira o que preparamos para você." in md
        assert "- Item um" in md
        assert "- Item dois" in md

    def test_renders_cta_as_link(self):
        md = render_email_markdown("Assunto", "Pre", _BLOCKS, _CTA)
        assert "[Saiba mais](https://example.com/promo)" in md

    def test_omits_cta_when_absent(self):
        md = render_email_markdown("Assunto", "Pre", _BLOCKS, None)
        assert "Saiba mais" not in md
