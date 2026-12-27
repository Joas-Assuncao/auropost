"""Renderização de campanhas de e-mail marketing.

O HTML gerado aqui é a única fonte de verdade do e-mail — persistido em
`Content.doc_metadata["html"]` no momento da geração e reusado tanto no
preview do frontend quanto na exportação (`GET /content/{id}/export`).
Isso evita renderizar duas vezes (preview vs export) e garante que o
usuário sempre baixa exatamente o que viu.

Tabelas + CSS inline são a única combinação que sobrevive de forma
confiável a Outlook (motor Word) e Gmail (remove `<style>` em alguns
contextos) — por isso não reusamos `shared/content/export.py` aqui.
"""
from __future__ import annotations

import html

_FALLBACK_COLOR = "#111827"
_TEXT_COLOR = "#1f2937"
_MUTED_COLOR = "#6b7280"
_BORDER_COLOR = "#e5e7eb"
_BG_COLOR = "#f3f4f6"


def _escape(text: str) -> str:
    return html.escape(text, quote=False)


def _render_block_html(block: dict) -> str:
    block_type = block.get("type")
    if block_type == "heading":
        text = _escape(block.get("text", ""))
        return (
            f'<tr><td style="padding:0 32px 12px;">'
            f'<h2 style="margin:0;font-family:Arial,Helvetica,sans-serif;font-size:20px;'
            f'line-height:1.3;color:{_TEXT_COLOR};">{text}</h2></td></tr>'
        )
    if block_type == "paragraph":
        text = _escape(block.get("text", ""))
        return (
            f'<tr><td style="padding:0 32px 16px;">'
            f'<p style="margin:0;font-family:Arial,Helvetica,sans-serif;font-size:15px;'
            f'line-height:1.6;color:{_TEXT_COLOR};">{text}</p></td></tr>'
        )
    if block_type == "bullets":
        items = block.get("items") or []
        items_html = "".join(
            f'<li style="margin:0 0 8px;font-family:Arial,Helvetica,sans-serif;'
            f'font-size:15px;line-height:1.5;color:{_TEXT_COLOR};">{_escape(item)}</li>'
            for item in items
        )
        return (
            f'<tr><td style="padding:0 32px 16px;">'
            f'<ul style="margin:0;padding-left:20px;">{items_html}</ul></td></tr>'
        )
    return ""


def render_email_html(
    brand_name: str,
    primary_color: str | None,
    subject: str,
    preheader: str,
    blocks: list[dict],
    cta: dict | None,
) -> str:
    color = primary_color or _FALLBACK_COLOR
    brand_name_html = _escape(brand_name)
    subject_html = _escape(subject)
    preheader_html = _escape(preheader)

    blocks_html = "".join(_render_block_html(b) for b in blocks)

    cta_html = ""
    if cta and cta.get("label"):
        label = _escape(cta["label"])
        url = html.escape(cta.get("url_placeholder", "#"), quote=True)
        cta_html = f"""
        <tr>
          <td style="padding:8px 32px 32px;">
            <table role="presentation" cellpadding="0" cellspacing="0" border="0">
              <tr>
                <td style="border-radius:6px;background-color:{color};">
                  <a href="{url}" target="_blank" style="display:inline-block;padding:12px 28px;
                    font-family:Arial,Helvetica,sans-serif;font-size:15px;font-weight:bold;
                    color:#ffffff;text-decoration:none;border-radius:6px;">{label}</a>
                </td>
              </tr>
            </table>
          </td>
        </tr>"""

    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{subject_html}</title>
</head>
<body style="margin:0;padding:0;background-color:{_BG_COLOR};">
<div style="display:none;max-height:0;overflow:hidden;">{preheader_html}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:{_BG_COLOR};">
  <tr>
    <td align="center" style="padding:32px 16px;">
      <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"
        style="max-width:600px;width:100%;background-color:#ffffff;border-radius:8px;
        border:1px solid {_BORDER_COLOR};overflow:hidden;">
        <tr>
          <td style="padding:24px 32px;border-bottom:1px solid {_BORDER_COLOR};">
            <span style="font-family:Arial,Helvetica,sans-serif;font-size:14px;font-weight:bold;
              color:{color};text-transform:uppercase;letter-spacing:0.05em;">{brand_name_html}</span>
          </td>
        </tr>
        <tr><td style="height:24px;line-height:24px;font-size:0;">&nbsp;</td></tr>
        {blocks_html}
        {cta_html}
        <tr>
          <td style="padding:20px 32px;border-top:1px solid {_BORDER_COLOR};">
            <p style="margin:0;font-family:Arial,Helvetica,sans-serif;font-size:12px;
              color:{_MUTED_COLOR};">{brand_name_html}</p>
          </td>
        </tr>
      </table>
    </td>
  </tr>
</table>
</body>
</html>
"""


def _render_block_markdown(block: dict) -> str:
    block_type = block.get("type")
    if block_type == "heading":
        return f"## {block.get('text', '')}"
    if block_type == "paragraph":
        return block.get("text", "")
    if block_type == "bullets":
        items = block.get("items") or []
        return "\n".join(f"- {item}" for item in items)
    return ""


def render_email_markdown(
    subject: str,
    preheader: str,
    blocks: list[dict],
    cta: dict | None,
) -> str:
    parts = [f"# {subject}", f"*{preheader}*", ""]
    for block in blocks:
        rendered = _render_block_markdown(block)
        if rendered:
            parts.append(rendered)
            parts.append("")
    if cta and cta.get("label"):
        parts.append(f"[{cta['label']}]({cta.get('url_placeholder', '#')})")
    return "\n".join(parts).strip() + "\n"
