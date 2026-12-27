"""Renderização de roteiros de vídeo em Markdown.

`Content.body` recebe este Markdown para leitura fora da UI (export MD/TXT);
`Content.doc_metadata["beats"]` guarda os beats estruturados, reusados pela
timeline do frontend e pelo storyboard (`_dispatch_image_worker`).
"""
from __future__ import annotations


def _format_timecode(seconds: int) -> str:
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def render_script_markdown(
    hook: str,
    concept: str,
    duration_s: int,
    beats: list[dict],
    cta: dict | None,
    caption: str,
    hashtags: list[str],
    audio_suggestion: str,
) -> str:
    parts = [f"# {hook}", "", concept, "", f"**Duração:** {duration_s}s", ""]

    for beat in beats:
        start = _format_timecode(int(beat.get("start_s", 0)))
        end = _format_timecode(int(beat.get("end_s", 0)))
        parts.append(f"## [{start} – {end}] Beat {beat.get('index', 0) + 1}")
        if beat.get("shot_direction"):
            parts.append(f"**Direção:** {beat['shot_direction']}")
        if beat.get("voiceover"):
            parts.append(f"**Locução:** {beat['voiceover']}")
        if beat.get("on_screen_text"):
            parts.append(f"**Texto na tela:** {beat['on_screen_text']}")
        if beat.get("b_roll"):
            parts.append(f"**B-roll:** {beat['b_roll']}")
        parts.append("")

    if cta and cta.get("label"):
        parts.append(f"**CTA:** {cta['label']}")
        parts.append("")

    parts.append("---")
    parts.append("")
    parts.append("**Legenda:**")
    parts.append(caption)
    parts.append("")
    if hashtags:
        parts.append(" ".join(f"#{tag}" for tag in hashtags))
        parts.append("")
    if audio_suggestion:
        parts.append(f"**Sugestão de áudio:** {audio_suggestion}")

    return "\n".join(parts).strip() + "\n"
