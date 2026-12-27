import pytest

from src.application.services.content.export import (
    export_content,
    to_html,
    to_markdown,
    to_plaintext,
)

_BODY = """## Seção um

Parágrafo **importante** com *ênfase* e um [link](https://example.com).

- item um
- item dois

## Seção com acentuação

Café, ação, coração."""


class TestToMarkdown:
    def test_prepends_title_as_h1(self):
        result = to_markdown("Meu Título", _BODY)
        assert result.startswith("# Meu Título\n\n")
        assert "## Seção um" in result

    def test_no_title_omits_h1(self):
        result = to_markdown("", _BODY)
        assert result.startswith("## Seção um")


class TestToPlaintext:
    def test_strips_markdown_syntax(self):
        result = to_plaintext("Meu Título", _BODY)
        assert "**" not in result
        assert "##" not in result
        assert "Meu Título" in result

    def test_preserves_accented_characters(self):
        result = to_plaintext("Título", _BODY)
        assert "Café, ação, coração." in result

    def test_converts_link_to_readable_form(self):
        result = to_plaintext("Título", _BODY)
        assert "link (https://example.com)" in result


class TestToHtml:
    def test_produces_valid_html_document(self):
        result = to_html("Meu Título", _BODY)
        assert "<!doctype html>" in result
        assert "<h1>Meu Título</h1>" in result
        assert "<h2>Seção um</h2>" in result

    def test_escapes_html_special_characters_in_title(self):
        result = to_html("<script>alert(1)</script>", _BODY)
        assert "<script>alert(1)</script>" not in result
        assert "&lt;script&gt;" in result

    def test_converts_bold_and_italic(self):
        result = to_html("Título", _BODY)
        assert "<strong>importante</strong>" in result
        assert "<em>ênfase</em>" in result

    def test_converts_lists(self):
        result = to_html("Título", _BODY)
        assert "<ul>" in result
        assert "<li>item um</li>" in result

    def test_converts_link(self):
        result = to_html("Título", _BODY)
        assert '<a href="https://example.com">link</a>' in result


class TestExportContent:
    @pytest.mark.parametrize(
        ("fmt", "expected_mime"),
        [
            ("md", "text/markdown; charset=utf-8"),
            ("txt", "text/plain; charset=utf-8"),
            ("html", "text/html; charset=utf-8"),
        ],
    )
    def test_returns_content_and_mime_type(self, fmt, expected_mime):
        text, mime_type = export_content(fmt, "Título", _BODY)
        assert mime_type == expected_mime
        assert "Título" in text

    def test_raises_for_unsupported_format(self):
        with pytest.raises(ValueError):
            export_content("pdf", "Título", _BODY)
