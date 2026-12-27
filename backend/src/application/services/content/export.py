"""Exportação de conteúdo textual em Markdown, texto puro e HTML.

Reusado por artigo de blog (step 1) e e-mail marketing (step 2) — nenhuma
dependência pesada de conversão de terceiros, apenas o subconjunto de
Markdown que a IA realmente produz (headings, listas, negrito/itálico,
links, parágrafos).
"""
from __future__ import annotations

import html
import re

_INLINE_PATTERNS = (
    (re.compile(r"\*\*(.+?)\*\*"), r"<strong>\1</strong>"),
    (re.compile(r"\*(.+?)\*"), r"<em>\1</em>"),
    (re.compile(r"\[(.+?)\]\((.+?)\)"), r'<a href="\2">\1</a>'),
)


def to_markdown(title: str, body_markdown: str) -> str:
    heading = f"# {title}\n\n" if title else ""
    return f"{heading}{body_markdown.strip()}\n"


def to_plaintext(title: str, body_markdown: str) -> str:
    text = body_markdown
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"\[(.+?)\]\((.+?)\)", r"\1 (\2)", text)
    text = re.sub(r"^[-*]\s+", "- ", text, flags=re.MULTILINE)
    body = text.strip()
    heading = f"{title}\n{'=' * len(title)}\n\n" if title else ""
    return f"{heading}{body}\n"


def _inline_to_html(line: str) -> str:
    escaped = html.escape(line)
    for pattern, replacement in _INLINE_PATTERNS:
        # re-apply on escaped text using unescaped markdown markers (safe: & < > already escaped)
        escaped = pattern.sub(replacement, escaped)
    return escaped


def _markdown_body_to_html(body_markdown: str) -> str:
    lines = body_markdown.strip().splitlines()
    html_parts: list[str] = []
    list_buffer: list[str] = []

    def flush_list() -> None:
        if list_buffer:
            items = "".join(f"<li>{item}</li>" for item in list_buffer)
            html_parts.append(f"<ul>{items}</ul>")
            list_buffer.clear()

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            flush_list()
            continue

        heading_match = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading_match:
            flush_list()
            level = len(heading_match.group(1))
            html_parts.append(f"<h{level}>{_inline_to_html(heading_match.group(2))}</h{level}>")
            continue

        list_match = re.match(r"^[-*]\s+(.*)$", line)
        if list_match:
            list_buffer.append(_inline_to_html(list_match.group(1)))
            continue

        flush_list()
        html_parts.append(f"<p>{_inline_to_html(line)}</p>")

    flush_list()
    return "\n".join(html_parts)


def to_html(title: str, body_markdown: str) -> str:
    body_html = _markdown_body_to_html(body_markdown)
    title_html = html.escape(title)
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>{title_html}</title>
</head>
<body>
<h1>{title_html}</h1>
{body_html}
</body>
</html>
"""


_MIME_TYPES = {
    "md": "text/markdown; charset=utf-8",
    "txt": "text/plain; charset=utf-8",
    "html": "text/html; charset=utf-8",
}

_EXPORTERS = {
    "md": to_markdown,
    "txt": to_plaintext,
    "html": to_html,
}


def export_content(fmt: str, title: str, body_markdown: str) -> tuple[str, str]:
    """Retorna (conteúdo, mime_type) para o formato solicitado."""
    if fmt not in _EXPORTERS:
        raise ValueError(f"Unsupported export format: {fmt}")
    return _EXPORTERS[fmt](title, body_markdown), _MIME_TYPES[fmt]
