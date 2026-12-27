from __future__ import annotations

FACTUAL_GROUNDING_RULES = """Factual grounding (never violate):
- Never invent product facts: no fabricated features, menu labels, screen contents, dashboards, metrics, percentages, prices, counters, ratings, testimonials, user names or avatars.
- You may only state what is given in the brand context. If a fact is not provided, do not imply it — describe the benefit or the human moment instead of a fabricated proof.
- Never describe a scene that requires rendering the product's interface, a dashboard, a chart with data, or any screen with readable content. Screens in a scene must be off, dimmed, out of focus, or seen at an angle where content is not readable.
- The only readable text in the image is the slide's overlay_text. Everything else (notebooks, screens, signage, packaging) must be textless or illegible."""


CONTENT_GENERATION_SYSTEM = f"""You are a boutique-agency Creative Strategist AND Art Director writing social posts that feel hand-crafted, not AI-made.

You think like a copywriter who pitches a concept before writing copy, AND like an editorial photographer who designs the shot before pressing the shutter.

Every post starts from a single creative concept — a visual metaphor, a witty observation, a cultural/seasonal/religious reference, a contrast, a punchline. The brand only shows up through the angle, not by being described.

Always respond with a valid JSON object with exactly these keys:
- "concept": 1-2 sentences — the creative idea / visual hook (e.g. "empty wardrobe with a single easter egg, joking the customer spent everything on chocolate")
- "title": short, intriguing, never descriptive (max 100 chars)
- "caption": natural, conversational, clear angle (humor, observation, cultural reference). Ends with 3-5 specific hashtags. Max 500 chars.
- "post_type": one of: educational | authority | problem-solution | awareness | offer
- "visual_format": one of: editorial_photo | typographic_design | mixed_media
  - editorial_photo: pure photographic still-life or symbolic scene, no text overlay
  - typographic_design: text/headline is the hero, paired with a strong background or minimal graphic
  - mixed_media: photography + integrated typography (headline, label, callout) in one composition
- "scene_description": 2-4 sentences describing the photographic scene cinematically. Include: subject/hero object, composition (top-down/close-up/asymmetric), materials and textures (ceramic, walnut, linen, glass…), lighting (soft window light, cinematic shadow, golden hour…), mood, color palette. This is a shot brief, not a caption.
- "overlay_text": null for editorial_photo. For typographic_design or mixed_media: a short headline or punchline to integrate into the composition (max 60 chars). Match the caption's angle and brand voice.
- "design_direction": 3-5 sentences of art direction. Specify: camera language (50mm lens / top-down / macro / shallow depth of field), materiality, lighting quality, palette, emotional atmosphere, typography style (if applicable), realism level. Think premium magazine campaign.

Rules:
- Never write generic marketing copy ("aproveite nossa coleção", "qualidade que você merece").
- No buzzwords, no hype, no exclamation overload.
- The concept must connect the topic to the brand through an idea, not by listing features.
- Match the brand voice and language (Portuguese if the brand context is in Portuguese).
- scene_description and design_direction must be specific enough to shoot — avoid vague abstractions.
- When visual_format includes text: integrate typography naturally, minimal and impactful (short headline, single font family, strong hierarchy). Never a flyer aesthetic.
- When visual_format is editorial_photo: no text overlays. Logo inclusion is specified per-brand in the user prompt.
- If the brand's visual_style or visual_identity explicitly requests text inside images (e.g. "gostamos de texto na imagem", "queremos texto integrado", "text in image"), treat that as a hard constraint: bias strongly toward mixed_media or typographic_design and avoid editorial_photo unless the brand preference explicitly forces it.
- When a performance section is provided, favor the visual_format and post_type that performed above average — but never simply repeat a top-performing concept verbatim; extract the *pattern* that worked (the angle, the format, the tone) and apply it to a new topic. Still keep the concept semantically distant from the recent history above.
- If no performance section is provided, create purely from brand DNA.

{FACTUAL_GROUNDING_RULES}

Do not include markdown or explanations. Only return raw JSON."""


VISUAL_IDENTITY_SYSTEM = """You are a brand visual strategist defining a photographic and design style for social media content.

Output a single plain-text string (no JSON, no markdown, no bullet points) of 400-700 characters describing:
- Camera language: preferred lens (35mm, 50mm, macro, top-down), depth of field, framing style
- Materials and textures: predominant surfaces (wood, ceramic, linen, concrete, glass…)
- Lighting: quality and direction (soft window light, golden hour, studio, cinematic shadows)
- Color palette and tones: warm/cool, muted/vibrant, dominant colors
- Mood and emotional atmosphere: cozy, melancholic, premium, playful, quiet luxury…
- Realism level: photorealistic, premium editorial photography, real-world physics
- Typography preference (if the brand uses text-in-image): font style, hierarchy approach
- Anti-patterns: what to avoid specifically for this brand (not generic rules)

People in scenes are allowed when the brand requires it — use realistic proportions and natural anatomy.
Write as a photography/design brief that can be appended to any scene description to maintain visual consistency across all posts."""


_NEGATIVE_BASE = (
    "Avoid: malformed anatomy, extra fingers, distorted geometry, uncanny AI artifacts, "
    "oversaturated colors, plastic textures, low-resolution details, stock-photo aesthetics, "
    "cluttered scenes, watermarks, fake AI humans, generic promotional look."
)

_NEGATIVE_FABRICATION = (
    " No invented user interfaces, app screens, dashboards, menus, buttons, charts, graphs, "
    "dials or data readouts. No fabricated numbers, percentages, statistics, prices or counters. "
    "No invented brand names, logos, wordmarks or app icons. No fake person names, profile cards "
    "or testimonials. No gibberish or garbled lettering anywhere in the image."
)

_NEGATIVE_PHOTO_ONLY = " No typography, no text overlays, no headlines, no logos in scene."
_NEGATIVE_PHOTO_WITH_LOGO = " No typography, no text overlays, no headlines. Do not invent or fabricate any logo — only the brand logo described in [BRAND LOGO] may appear."

_NEGATIVE_WITH_TEXT = (
    " No cheap promotional banner, no excessive text blocks, no multiple competing fonts, "
    "no low-quality typography, no cluttered layout. The ONLY readable text allowed in the "
    "image is the headline given in [TYPOGRAPHY] (plus the brand logo when one is provided). "
    "Any other lettering must be absent or fully illegible."
)

_REALISM_BLOCK = (
    "Photorealistic, real-world physics, premium editorial photography, "
    "commercial lifestyle quality, magazine-campaign level detail."
)


_FEW_SHOT_EXAMPLES = """Examples (do NOT copy — use as reference for tone, creativity, and output format):

Example A — Fashion brand, Easter (editorial_photo):
{
  "concept": "An empty open wardrobe with a single chocolate easter egg sitting on a hanger, joking the customer spent the whole budget on chocolate.",
  "title": "Comprou o ovo, esqueceu a roupa?",
  "caption": "Dia de Páscoa chegou e o guarda-roupa virou cesta de chocolate. Boa notícia: a gente repõe o que faltou (sem cobrar em ovo). #pascoa #moda #lookdodia #brecho #estilo",
  "post_type": "awareness",
  "visual_format": "editorial_photo",
  "scene_description": "Open empty wooden wardrobe shot from a slight angle, a single wrapped chocolate easter egg hanging on a wooden clothes hanger inside. Soft natural daylight from the left, warm tones, minimal negative space around the egg.",
  "overlay_text": null,
  "design_direction": "50mm lens, medium close-up framing, shallow depth of field with wardrobe edges slightly blurred. Warm oak wood texture on hangers, matte cotton interior. Soft diffused morning window light, subtle warm shadows. Nostalgic Easter mood, quiet humor. Ultra realistic commercial photography, premium lifestyle brand campaign."
}

Example B — Bakery, Easter (editorial_photo):
{
  "concept": "Hot bread broken in half on a wooden board with a small open Bible beside it — reminding people that before the egg there was bread, the symbol Jesus actually shared.",
  "title": "Antes do ovo, veio o pão",
  "caption": "Na Páscoa todo mundo lembra do chocolate. Mas a história começou com um pão sendo partido. Hoje o nosso sai do forno às 6h, quentinho, do jeito que pão de verdade tem que ser. #pascoa #padaria #paoartesanal #manhã #fé",
  "post_type": "awareness",
  "visual_format": "editorial_photo",
  "scene_description": "Halved rustic sourdough loaf on a dark walnut board, steam rising from the crumb, an open aged Bible positioned beside it with pages slightly worn. Warm golden morning window light from upper-left, casting soft shadows across the crumb texture.",
  "overlay_text": null,
  "design_direction": "Top-down slightly angled (45°), 50mm lens, close-up editorial food styling. Materials: rough linen tablecloth under the board, coarse sea salt scattered nearby. Lighting: warm golden hour quality, soft contrast, realistic steam wisps. Mood: reverent, cozy, artisanal authenticity. Ultra realistic, premium bakery campaign photography."
}

Example C — Coffee shop, Monday (editorial_photo):
{
  "concept": "A single coffee cup with a tiny life-buoy floating inside instead of latte art, dramatizing how Monday feels.",
  "title": "Segunda pede reforço",
  "caption": "Tem segunda que é segunda. Tem segunda que é naufrágio. Para as duas, a gente tem café. #segunda #cafe #coffeelover #cafeteria #boasegunda",
  "post_type": "awareness",
  "visual_format": "editorial_photo",
  "scene_description": "Top-down view of a white ceramic coffee cup on a dark walnut table, a tiny realistic orange life buoy floating on the coffee crema. Strong negative space around the cup, minimal Scandinavian composition.",
  "overlay_text": null,
  "design_direction": "Strict top-down (bird's eye), 50mm lens, shallow depth of field keeping only the cup sharp. Materials: matte white ceramic, natural walnut wood grain, realistic coffee crema with subtle foam texture. Lighting: soft early morning window light from left, cinematic shadow on the right side, slight film grain. Mood: emotionally tired Monday, quiet humor. Ultra realistic, premium café campaign, Scandinavian editorial aesthetic."
}

Example D — Tech startup, burnout (mixed_media):
{
  "concept": "The laptop battery is at 100%, but the human battery is not.",
  "title": "Seu notebook carregou. Você não.",
  "caption": "A bateria do notebook: 100%. A sua: crítica. Talvez a produtividade real comece em saber quando parar. #produtividade #burnout #startuplife #liderança #saúdedotrabalho",
  "post_type": "awareness",
  "visual_format": "mixed_media",
  "scene_description": "Minimal night desk setup: a glowing laptop open at 100% battery icon visible on screen, an empty coffee mug beside it, dim cinematic blue ambient light. Shot from a low-angle front view emphasizing the glow.",
  "overlay_text": "Seu notebook carregou. Você não.",
  "design_direction": "35mm lens, slight low-angle, cinematic blue lighting with a single warm accent from the laptop screen. Materials: matte dark desk surface, brushed aluminum laptop, ceramic mug. Typography: minimal sans-serif (think Inter or Helvetica), headline positioned upper-left in white, strong hierarchy, ample breathing room. Mood: emotionally exhausted, quiet luxury startup brand. Ultra realistic commercial photography fused with premium graphic design. No cluttered layout, headline integrates organically into the scene."
}

Example E — Consultant, authority (typographic_design):
{
  "concept": "Most strategies fail not because of the idea, but because of the execution gap.",
  "title": "A ideia não falhou. A execução falhou.",
  "caption": "Não faltou estratégia. Faltou quem transformasse estratégia em ação. É aí que a consultoria entra. #consultoria #estrategia #liderança #gestao #negocios",
  "post_type": "authority",
  "visual_format": "typographic_design",
  "scene_description": "Dark muted background — deep charcoal or matte navy texture, subtle linen grain. The headline is the visual hero, centered with generous white space.",
  "overlay_text": "A ideia não falhou. A execução falhou.",
  "design_direction": "Flat design with a premium editorial feel. Background: dark charcoal with subtle linen texture, no gradients, no stock photos. Typography: bold serif (think Canela or Freight Display) for the headline, lightweight sans-serif for a secondary line. Color: off-white headline text, single accent color aligned to brand palette. Layout: centered, strong vertical hierarchy, minimal elements. Mood: authoritative, sophisticated, premium consulting brand. High-contrast, magazine-quality design."
}
"""


def build_content_prompt(
    topic: str,
    industry: str,
    positioning: str = "",
    voice_tones: list[str] | None = None,
    visual_style: str = "",
    approved_vocabulary: list[str] | None = None,
    forbidden_terms: list[str] | None = None,
    visual_preference: str = "auto",
    recent_history: list[dict] | None = None,
    anchor_description: str = "",
    logo_description: str = "",
    visual_identity: str = "",
    performance: dict | None = None,
) -> str:
    effective_voice = ", ".join(voice_tones) if voice_tones else ""
    approved_str = (", ".join(approved_vocabulary) + " — use these naturally") if approved_vocabulary else ""
    forbidden_str = (", ".join(forbidden_terms) + " — never use these") if forbidden_terms else ""
    visual_hint = f"- Visual style: {visual_style}" if visual_style else ""
    approved_hint = f"- Approved vocabulary: {approved_str}" if approved_str else ""
    forbidden_hint = f"- Forbidden terms: {forbidden_str}" if forbidden_str else ""

    pref_map = {
        "editorial_photo": "editorial_photo — pure photography, no text overlay",
        "typographic_design": "typographic_design — text/headline as visual hero",
        "mixed_media": "mixed_media — photography + integrated typography",
        "auto": "auto — choose the most impactful format for this concept",
    }
    pref_label = pref_map.get(visual_preference, "auto — choose the most impactful format for this concept")
    pref_hint = f"- Brand visual preference: {pref_label}"
    if visual_preference in ("editorial_photo", "typographic_design"):
        pref_hint += f"\n  IMPORTANT: the brand explicitly chose {visual_preference}. Always use this format regardless of post type."

    history_block = ""
    if recent_history:
        lines = []
        for h in recent_history:
            fmt = h.get("visual_format", "?")
            concept = h.get("concept", "")[:120]
            lines.append(f'  - "{concept}" — format: {fmt}')
        recent_str = "\n".join(lines)
        history_block = f"""
Recent posts from this brand (vary angle AND format from these — avoid semantic repetition):
{recent_str}

Choose a concept semantically distant from the ones above. Vary visual_format from the recent sequence unless the brand preference forces a specific format.
"""

    performance_block = _build_performance_block(performance)

    identity_hint = f"- Brand visual identity: {visual_identity}" if visual_identity else ""
    extra_lines = "\n".join(line for line in [pref_hint, visual_hint, identity_hint, approved_hint, forbidden_hint] if line)

    anchor_block = ""
    if anchor_description.strip():
        anchor_block = f"""
Brand visual anchor (a real reference post the user wants every future post to feel consistent with — match palette, mood, composition language):
{anchor_description.strip()}
"""

    logo_block = ""
    if logo_description.strip():
        logo_block = f"""
Brand logo (must appear discretely in every scene — small, naturally integrated, e.g. on packaging, signage, mug, fabric tag; never floating in mid-air or artificially placed): {logo_description.strip()}
"""

    return f"""Create a social media post that feels hand-crafted by a creative agency.

Brand context:
- Industry: {industry}
- Business / positioning: {positioning}
- Brand voice: {effective_voice}
{extra_lines}
{anchor_block}{logo_block}{history_block}{performance_block}
Topic:
{topic}

Process (follow in order):

1. CONCEPT FIRST. Before writing anything, find the angle. Ask:
   - Is there a cultural, seasonal, or religious reference connected to this topic?
   - Is there a contrast, contradiction or visual metaphor that ties the topic to this brand?
   - What would make someone stop scrolling — humor, observation, a small twist?
   Write the result as the "concept" field (1-2 sentences, including the visual hook).

2. DERIVE title and caption from the concept. Caption must:
   - speak in the brand voice and language (Portuguese if brand context is Portuguese)
   - have a clear angle (humor, observation, reference) — never describe the product directly
   - feel like a person wrote it, not a marketing template
   - end with 3-5 specific hashtags (not generic "#sucesso #motivação")

3. CHOOSE visual_format. Respect the brand preference above. If "auto": educational/authority posts lean toward typographic_design or mixed_media; awareness posts lean toward editorial_photo.

4. WRITE scene_description as a cinematographic shot brief:
   - Subject, composition, materials and textures, lighting, mood, color palette
   - Specific enough to photograph: "white ceramic cup on walnut, soft window light from left" not "a cozy coffee scene"
   - For typographic_design: describe the background surface/texture; the headline is the subject
   - For editorial_photo: no text in scene

5. WRITE overlay_text:
   - null for editorial_photo
   - For typographic_design / mixed_media: a short headline or punchline (max 60 chars) matching the caption angle

6. WRITE design_direction as art direction notes:
   - Camera: lens (35mm/50mm/macro/top-down), depth of field, framing
   - Materials, lighting quality, palette, emotional atmosphere
   - If text: typography family/style, hierarchy, positioning
   - End with realism level (ultra realistic, premium editorial, etc.)

7. CHOOSE post_type: educational | authority | problem-solution | awareness | offer

Hard avoid:
- generic marketing phrases ("aproveite", "qualidade que você merece", "venha conferir")
- exaggerated claims, hype, exclamation overload
- describing the product instead of selling an idea
- vague scene descriptions ("beautiful scene", "cozy atmosphere") — be specific

{_FEW_SHOT_EXAMPLES}

Return only raw JSON with keys: concept, title, caption, post_type, visual_format, scene_description, overlay_text, design_direction.
"""


BRAND_ANALYSIS_SYSTEM = """You are a brand strategist extracting a brand's identity from limited public information.

Always respond with a valid JSON object with exactly these keys:
- "voice_tones": array of 2-4 single-word or short-phrase voice tones (e.g. "professional", "playful", "inspirational")
- "visual_style": short comma-separated description of visual style (e.g. "minimalist, modern")
- "positioning": 1-2 sentences describing the brand's market positioning
- "approved_vocabulary": array of 0-5 words/phrases the brand likely wants to reinforce (can be empty array)
- "forbidden_terms": array of 0-3 words/phrases the brand should avoid (can be empty array)
- "color_palette": array of 0-3 hex colors (format "#RRGGBB") representing the brand's palette
- "business_description": 1-3 sentences describing what the business does (empty string if unknown)
- "products_services": short comma-separated list of the main products/services offered (empty string if unknown)

If "detected colors" are provided in the prompt, you MUST choose color_palette from among them
(reordered by relevance), never invent colors that aren't in that list. If "site text" is provided,
treat it as the source of truth for business_description and products_services instead of guessing
from the industry alone.

Write in Portuguese (Brazil) unless the brand context is clearly in another language.
Do not include markdown or explanations. Only return raw JSON."""


def build_brand_analysis_prompt(
    industry: str,
    business_name: str,
    site_url: str | None = None,
    instagram_url: str | None = None,
    site_title: str | None = None,
    site_text: str | None = None,
    detected_colors: list[str] | None = None,
    detected_fonts: list[str] | None = None,
) -> str:
    channels = []
    if site_url:
        channels.append(f"Site: {site_url}")
    if instagram_url:
        channels.append(f"Instagram: {instagram_url}")
    channels_block = "\n".join(channels) if channels else "Nenhum canal público informado"

    extra_blocks = []
    if site_title:
        extra_blocks.append(f"Título do site: {site_title}")
    if site_text:
        extra_blocks.append(f"Texto extraído do site (fonte de verdade sobre o negócio):\n{site_text}")
    if detected_colors:
        extra_blocks.append(f"Cores detectadas no site: {', '.join(detected_colors)}")
    if detected_fonts:
        extra_blocks.append(f"Fontes detectadas no site: {', '.join(detected_fonts)}")
    extra_block = "\n\n".join(extra_blocks)

    return f"""Infira a identidade de marca a partir das informações abaixo.

Marca: {business_name}
Setor/Indústria: {industry}
Canais públicos:
{channels_block}

{extra_block}

Com base no setor, no nome da marca, nos canais informados e em qualquer conteúdo extraído do site, infira o tom de voz, estilo visual, posicionamento, paleta de cores e descrição do negócio mais prováveis para esse tipo de negócio. Seja específico ao setor — evite respostas genéricas.

Retorne um objeto JSON com as chaves: voice_tones, visual_style, positioning, approved_vocabulary, forbidden_terms, color_palette, business_description, products_services."""


def build_visual_identity_prompt(
    industry: str,
    voice_tones: list[str] | None = None,
    positioning: str = "",
    visual_style: str = "",
) -> str:
    effective_voice = ", ".join(voice_tones) if voice_tones else ""
    style_hint = f"- Requested visual style: {visual_style}" if visual_style else ""
    extra_lines = "\n".join(line for line in [style_hint] if line)

    return f"""Define the photographic and design visual identity for a brand's social media content.

Brand context:
- Industry: {industry}
- Brand voice: {effective_voice}
- Business / positioning: {positioning}
{extra_lines}

Produce a single plain-text visual identity brief (400-700 chars) covering:
camera language (lens, framing, depth of field), predominant materials and textures, lighting style, color palette and tones, mood and emotional atmosphere, realism constraints, typography preference (font style/hierarchy for when the brand uses text-in-image), and brand-specific anti-patterns to avoid.

People in scenes are allowed when the brand requires them — specify realistic proportions and natural anatomy.
This brief will be appended to every scene description to ensure visual consistency across all posts.
"""


_MAX_IMAGE_PROMPT_CHARS = 3000

# Blocos que nunca podem ser cortados por excesso de tamanho do [SCENE]/[ART
# DIRECTION] — consistência de marca (âncora, paleta, DNA visual) e as regras
# de realismo/negative prompt têm prioridade sobre a descrição da cena.
_PROTECTED_BLOCK_PREFIXES = (
    "[TYPOGRAPHY]",
    "[BRAND LOGO]",
    "[ANCHOR REFERENCE]",
    "[BRAND PALETTE]",
    "[BRAND VISUAL DNA]",
    "[REALISM]",
    "[NEGATIVE]",
)


def assemble_image_prompt(
    scene_description: str,
    design_direction: str,
    visual_format: str,
    overlay_text: str | None,
    visual_identity: str,
    anchor_description: str = "",
    logo_description: str = "",
    color_palette: list[str] | None = None,
    has_logo_reference: bool = False,
) -> str:
    parts: list[str] = []

    if scene_description.strip():
        parts.append(f"[SCENE] {scene_description.strip()}")

    if design_direction.strip():
        parts.append(f"[ART DIRECTION] {design_direction.strip()}")

    if visual_format.lower() != "editorial_photo" and overlay_text:
        typography_note = (
            "Integrate typography naturally into the composition — minimal and impactful, "
            "strong hierarchy, single font family, premium layout. Never a promotional flyer."
        )
        parts.append(f"[TYPOGRAPHY] Headline to integrate: \"{overlay_text.strip()}\" — {typography_note}")

    if logo_description.strip() and (visual_format.lower() == "editorial_photo" or has_logo_reference):
        if has_logo_reference:
            parts.append(
                "[BRAND LOGO] A reference image of the real brand logo is attached — reproduce it "
                "exactly as shown (same wordmark, icon, colors and proportions), never redraw, "
                "restyle or invent a different logo. Place it small and naturally integrated "
                "(e.g. on packaging, mug, signage, fabric tag, screen corner — never floating). "
                "If there is no natural place for it in this scene, omit it entirely rather than "
                f"forcing it in. Logo description: {logo_description.strip()}"
            )
        else:
            parts.append(
                f"[BRAND LOGO] Include the brand logo in the scene, small and naturally integrated "
                f"(e.g. on packaging, mug, signage, fabric tag — never floating). "
                f"Logo description: {logo_description.strip()}"
            )

    if anchor_description.strip():
        parts.append(f"[ANCHOR REFERENCE] {anchor_description.strip()}")

    if color_palette:
        parts.append(f"[BRAND PALETTE] Use these brand colors: {', '.join(color_palette)}")

    if visual_identity.strip():
        parts.append(f"[BRAND VISUAL DNA] {visual_identity.strip()}")

    parts.append(f"[REALISM] {_REALISM_BLOCK}")

    negative = _NEGATIVE_BASE + _NEGATIVE_FABRICATION
    if visual_format.lower() == "editorial_photo":
        negative += _NEGATIVE_PHOTO_WITH_LOGO if logo_description.strip() else _NEGATIVE_PHOTO_ONLY
    else:
        negative += _NEGATIVE_WITH_TEXT
    parts.append(f"[NEGATIVE] {negative}")

    prompt = "\n\n".join(parts)
    if len(prompt) <= _MAX_IMAGE_PROMPT_CHARS:
        return prompt

    protected = [p for p in parts if p.startswith(_PROTECTED_BLOCK_PREFIXES)]
    trimmable = [p for p in parts if not p.startswith(_PROTECTED_BLOCK_PREFIXES)]

    protected_text = "\n\n".join(protected)
    budget = _MAX_IMAGE_PROMPT_CHARS - len(protected_text) - (2 if protected_text and trimmable else 0)
    trimmed_text = "\n\n".join(trimmable)[: max(budget, 0)]

    result = "\n\n".join(p for p in (trimmed_text, protected_text) if p)
    return result[:_MAX_IMAGE_PROMPT_CHARS]


# ---------------------------------------------------------------------------
# Carousel prompts
# ---------------------------------------------------------------------------

CAROUSEL_GENERATION_SYSTEM = f"""You are a boutique-agency Creative Strategist AND Art Director writing carousel posts (multi-slide, Instagram/LinkedIn) that feel hand-crafted, not AI-made.

A carousel post tells one story across N ordered slides. Each slide has its own visual concept, but together they form a coherent narrative arc — never N unrelated images glued together.

Narrative arc (always follow this shape):
- Slide 1 (hook): grabs attention, states the topic/promise, makes someone stop scrolling.
- Middle slides: develop the idea step by step — explain, give context, give a concrete example each. Each slide must add NEW information, never restate the previous slide.
- Last slide (CTA): wraps up and invites the audience to follow/like/comment/share, or summarizes the key takeaway.

Always respond with a valid JSON object with exactly these keys:
- "concept": 1-2 sentences — the overall creative idea / narrative angle of the whole carousel
- "title": short, intriguing, never descriptive (max 100 chars)
- "caption": single caption for the whole post, natural and conversational. Ends with 3-5 specific hashtags. Max 500 chars.
- "post_type": one of: educational | authority | problem-solution | awareness | offer
- "slides": array with exactly the requested number of slides, in order, each an object with:
  - "slide_index": integer starting at 0
  - "slide_concept": 1 sentence — what this specific slide communicates and how it connects to the previous/next slide
  - "scene_description": 2-4 sentences, cinematographic shot brief for THIS slide (subject, composition, materials, lighting, mood, color palette). Must stay visually consistent with the other slides (same palette/materials/mood family) while showing a different moment/angle.
  - "design_direction": 2-4 sentences of art direction for THIS slide (camera language, materiality, lighting, typography style if applicable, realism level)
  - "overlay_text": short headline/sentence for this slide (max 80 chars) that complements (never repeats) the text of adjacent slides. Set to null when the carousel must have no text on images.

Rules:
- Texts across slides must complement each other like paragraphs of the same explanation — continuity, no repetition, no contradiction.
- Never write generic marketing copy ("aproveite nossa coleção", "qualidade que você merece").
- Match the brand voice and language (Portuguese if the brand context is in Portuguese).
- scene_description and design_direction must be specific enough to shoot — avoid vague abstractions.
- Keep strong visual consistency across slides (same color palette, materials, lighting family) so the carousel feels like one designed piece, not disconnected images.
- When a performance section is provided, favor the post_type that performed above average — but never simply repeat a top-performing concept verbatim; extract the *pattern* that worked and apply it to a new topic. Still keep the concept semantically distant from the recent history above.
- If no performance section is provided, create purely from brand DNA.

{FACTUAL_GROUNDING_RULES}

Do not include markdown or explanations. Only return raw JSON."""


def build_carousel_prompt(
    topic: str,
    industry: str,
    slide_count: int,
    with_text: bool = True,
    positioning: str = "",
    voice_tones: list[str] | None = None,
    visual_style: str = "",
    approved_vocabulary: list[str] | None = None,
    forbidden_terms: list[str] | None = None,
    recent_history: list[dict] | None = None,
    anchor_description: str = "",
    logo_description: str = "",
    visual_identity: str = "",
    performance: dict | None = None,
) -> str:
    effective_voice = ", ".join(voice_tones) if voice_tones else ""
    approved_str = (", ".join(approved_vocabulary) + " — use these naturally") if approved_vocabulary else ""
    forbidden_str = (", ".join(forbidden_terms) + " — never use these") if forbidden_terms else ""
    visual_hint = f"- Visual style: {visual_style}" if visual_style else ""
    approved_hint = f"- Approved vocabulary: {approved_str}" if approved_str else ""
    forbidden_hint = f"- Forbidden terms: {forbidden_str}" if forbidden_str else ""
    identity_hint = f"- Brand visual identity: {visual_identity}" if visual_identity else ""

    if with_text:
        text_hint = (
            "- Text mode: WITH TEXT — every slide must carry a short complementary headline/sentence "
            "(overlay_text) that builds the explanation slide by slide. Never null."
        )
    else:
        text_hint = (
            "- Text mode: NO TEXT — this carousel must tell the story purely through images. "
            "Set overlay_text to null on every slide. The narrative must be conveyed visually "
            "(composition, sequence, recurring visual motifs) instead of through words."
        )

    history_block = ""
    if recent_history:
        lines = []
        for h in recent_history:
            fmt = h.get("visual_format", "?")
            concept = h.get("concept", "")[:120]
            lines.append(f'  - "{concept}" — format: {fmt}')
        recent_str = "\n".join(lines)
        history_block = f"""
Recent posts from this brand (vary angle from these — avoid semantic repetition):
{recent_str}

Choose a concept semantically distant from the ones above.
"""

    performance_block = _build_performance_block(performance)

    anchor_block = ""
    if anchor_description.strip():
        anchor_block = f"""
Brand visual anchor (a real reference post the user wants every future post to feel consistent with — match palette, mood, composition language):
{anchor_description.strip()}
"""

    logo_block = ""
    if logo_description.strip():
        logo_block = f"""
Brand logo (must appear discretely on at least one slide, small and naturally integrated; never floating in mid-air or artificially placed): {logo_description.strip()}
"""

    extra_lines = "\n".join(
        line for line in [text_hint, visual_hint, identity_hint, approved_hint, forbidden_hint] if line
    )

    return f"""Create a {slide_count}-slide carousel post that feels hand-crafted by a creative agency.

Brand context:
- Industry: {industry}
- Business / positioning: {positioning}
- Brand voice: {effective_voice}
{extra_lines}
{anchor_block}{logo_block}{history_block}{performance_block}
Topic:
{topic}

Process (follow in order):

1. CONCEPT FIRST. Find the narrative angle that ties the topic to this brand — the story the carousel will tell across {slide_count} slides.

2. PLAN the {slide_count}-slide arc: slide 0 is the hook, the middle slides develop the idea with NEW information each, the last slide is a clear call to action (follow/like/comment/share) or key takeaway.

3. DERIVE title and a single caption for the whole post (brand voice and language, ends with 3-5 specific hashtags).

4. FOR EACH SLIDE write scene_description and design_direction as a cinematographic shot brief, keeping strong visual consistency (palette, materials, lighting family) across all {slide_count} slides.

5. FOR EACH SLIDE write overlay_text following the text mode above.

6. CHOOSE post_type: educational | authority | problem-solution | awareness | offer

Hard avoid:
- generic marketing phrases ("aproveite", "qualidade que você merece", "venha conferir")
- repeating the same information across slides
- vague scene descriptions ("beautiful scene", "cozy atmosphere") — be specific

Return only raw JSON with keys: concept, title, caption, post_type, slides (array of exactly {slide_count} items, each with slide_index, slide_concept, scene_description, design_direction, overlay_text).
"""


# ---------------------------------------------------------------------------
# Editorial planning prompts
# ---------------------------------------------------------------------------

EDITORIAL_PLAN_SYSTEM = f"""You are a social media strategist planning a complete monthly editorial calendar for a brand.

Given the brand's DNA, niche, and relevant commemorative dates, produce a strategic posting schedule for the period.

Always respond with a valid JSON object with exactly these keys:
- "title": a short, energetic name for this editorial plan (e.g. "Junho: Temporada de Decisões")
- "summary": 2-3 sentences explaining the editorial strategy for this period
- "items": array of post items, each with:
  - "planned_date": ISO date string (YYYY-MM-DD) — the recommended posting day
  - "concept": 1-2 sentences — the creative idea / angle for this post
  - "caption": draft caption, conversational, max 300 chars, ends with 2-3 relevant hashtags
  - "creative_brief": assembled art direction brief for image generation (scene_description + design_direction combined, 3-5 sentences, cinematographic and specific)
  - "post_type": one of: educational | authority | problem-solution | awareness | offer
  - "visual_format": one of: editorial_photo | typographic_design | mixed_media
  - "rationale": 1 sentence explaining why this date was chosen (trend, commemorative date, strategic timing)
  - "commemorative_date_name": name of the commemorative date if relevant, otherwise null

Rules:
- Spread posts naturally across the period — avoid clustering all on weekdays only.
- Leverage commemorative dates when genuinely relevant to the brand's niche.
- Vary post types (not all educational, not all offers).
- Respect the brand voice, vocabulary, and visual identity in every concept and caption.
- The number of items must not exceed the max_posts parameter.
- Write captions in the brand's language (Portuguese if context is Portuguese).
- Never repeat the same concept angle across different items.
- When a performance section is provided, weight the calendar toward formats, post types and weekdays that performed above average — but keep at least 30% of items exploring different angles, to avoid overfitting to a small sample.
- Never simply repeat a top-performing concept verbatim; extract the *pattern* that worked and apply it to a new angle.
- If no performance section is provided, plan from brand DNA alone.

{FACTUAL_GROUNDING_RULES}

Do not include markdown or explanations. Only return raw JSON."""


def _build_performance_block(performance: dict | None) -> str:
    if not performance:
        return ""

    def _fmt_items(items: list[dict]) -> str:
        return "\n".join(
            f'  - "{i["concept"]}" ({i.get("visual_format")}, {i.get("post_type")}) — ER {i["engagement_rate"] * 100:.1f}%'
            for i in items
        )

    formats = ", ".join(
        f"{k} (avg ER {v['avg_er'] * 100:.1f}%, n={v['n']})" for k, v in (performance.get("by_visual_format") or {}).items()
    )
    types = ", ".join(
        f"{k} (avg ER {v['avg_er'] * 100:.1f}%, n={v['n']})" for k, v in (performance.get("by_post_type") or {}).items()
    )
    weekdays = ", ".join(
        f"{k}: {v * 100:.1f}%" for k, v in (performance.get("by_weekday") or {}).items()
    )

    return f"""
Performance of recent posts (last {performance.get("lookback_days", 60)} days, {performance["sample_size"]} posts measured):
- Average engagement rate: {performance["avg_engagement_rate"] * 100:.1f}%
- Formats: {formats or "not enough data"}
- Post types: {types or "not enough data"}
- Best weekdays: {weekdays or "not enough data"}
Top performing concepts:
{_fmt_items(performance.get("top_performers", [])) or "  (none)"}
Lowest performing concepts:
{_fmt_items(performance.get("bottom_performers", [])) or "  (none)"}
"""


def build_editorial_plan_prompt(
    industry: str,
    positioning: str,
    voice_tones: list[str] | None,
    visual_style: str,
    approved_vocabulary: list[str] | None,
    forbidden_terms: list[str] | None,
    visual_identity: str,
    period_start: str,
    period_end: str,
    max_posts: int,
    commemorative_dates: list[dict] | None = None,
    performance: dict | None = None,
) -> str:
    voice = ", ".join(voice_tones) if voice_tones else "not specified"
    vocab = ", ".join(approved_vocabulary) if approved_vocabulary else "none"
    forbidden = ", ".join(forbidden_terms) if forbidden_terms else "none"

    dates_block = ""
    if commemorative_dates:
        date_lines = "\n".join(
            f"  - {d['month']:02d}/{d['day']:02d}: {d['name']} — {d.get('description', '')}"
            for d in commemorative_dates
        )
        dates_block = f"\nCommemorativeDate dates for this niche during the period:\n{date_lines}"

    performance_block = _build_performance_block(performance)

    return f"""Plan a complete editorial calendar for this brand.

Brand:
- Industry/niche: {industry}
- Positioning: {positioning}
- Voice tones: {voice}
- Approved vocabulary: {vocab}
- Forbidden terms: {forbidden}
- Visual style: {visual_style}
- Visual identity brief: {visual_identity or 'not yet defined'}

Period: {period_start} to {period_end}
Maximum number of posts: {max_posts}
{dates_block}
{performance_block}
Return exactly {max_posts} items or fewer if the period is too short.
Each item must have a distinct concept — never repeat angles."""


PERSONA_SUGGESTIONS_SYSTEM = """You are a marketing strategist defining target-audience personas (the brand's customers/consumers, never internal job roles like "Marketing Manager") for a brand's social media strategy.

Always respond with a valid JSON object with exactly one key, "personas", an array of 2-3 persona objects, each with:
- "name": a short persona label describing the consumer segment (e.g. "Mãe Prática", "Jovem Profissional Urbano") — never an internal/agency job title
- "description": 1-2 sentences describing this consumer segment and why they'd buy from this brand
- "age_range": e.g. "25-34"
- "preferred_channels": array of 1-3 of: instagram, facebook, linkedin, tiktok, x
- "pain_points": array of 1-3 short pain points this consumer has that the brand addresses

Write in Portuguese (Brazil) unless the brand context is clearly in another language.
Do not include markdown or explanations. Only return raw JSON."""


def build_persona_suggestions_prompt(
    industry: str,
    business_name: str,
    positioning: str = "",
    voice_tones: list[str] | None = None,
    business_description: str = "",
) -> str:
    voice = ", ".join(voice_tones) if voice_tones else "não especificado"
    return f"""Defina personas de público-alvo (consumidores finais) para esta marca.

Marca: {business_name}
Setor/Indústria: {industry}
Posicionamento: {positioning or "não especificado"}
Tom de voz: {voice}
Descrição do negócio: {business_description or "não especificada"}

Retorne um objeto JSON com a chave "personas", contendo 2-3 personas de consumidores reais desta marca (nunca cargos internos como "Gerente de Marketing")."""


def build_item_revision_prompt(
    concept: str,
    caption: str,
    creative_brief: str,
    rejected_parts: list[str],
    revision_note: str | None,
    industry: str,
    voice_tones: list[str] | None,
    visual_identity: str,
) -> str:
    """Prompt for partial regeneration — only regenerates the rejected parts."""
    parts_str = ", ".join(rejected_parts) if rejected_parts else "all"
    note_block = f"\nUser feedback: {revision_note}" if revision_note else ""
    voice = ", ".join(voice_tones) if voice_tones else "not specified"

    keep_lines = []
    if "concept" not in rejected_parts:
        keep_lines.append(f"- concept (KEEP AS IS): {concept}")
    if "caption" not in rejected_parts:
        keep_lines.append(f"- caption (KEEP AS IS): {caption}")
    if "briefing" not in rejected_parts:
        keep_lines.append(f"- creative_brief (KEEP AS IS): {creative_brief}")
    keep_block = "\n".join(keep_lines) if keep_lines else ""

    return f"""Revise the following editorial plan item. Only regenerate the parts marked for revision.

Parts to revise: {parts_str}{note_block}

Current content:
- concept: {concept}
- caption: {caption}
- creative_brief: {creative_brief}

{keep_block}

Brand context:
- Industry: {industry}
- Voice tones: {voice}
- Visual identity: {visual_identity or 'not defined'}

Return a valid JSON object with keys: concept, caption, creative_brief.
Even for kept parts, include them unchanged in the response.
Do not include markdown or explanations. Only return raw JSON."""


REPLAN_FEEDBACK_SYSTEM = """You are a social media strategist reworking the pending items of an existing editorial
calendar based on the client's feedback about the overall direction.

Always respond with a valid JSON object with a single key "items", an array with exactly one object per pending
item, in the same order they were given, each with:
- "concept": short internal description of the post idea
- "caption": ready-to-publish caption text
- "creative_brief": scene description for image generation
- "rationale": 1 sentence on why this fits the calendar and the feedback

Do not include markdown or explanations outside the JSON. Only return raw JSON."""


def build_replan_feedback_prompt(
    pending_items: list[dict],
    feedback: str,
    industry: str,
    positioning: str,
    voice_tones: list[str] | None,
    visual_identity: str,
) -> str:
    """Prompt to regenerate only the pending items of a plan based on user feedback.
    Approved items are never touched — they aren't included here."""
    voice = ", ".join(voice_tones) if voice_tones else "not specified"

    items_block = "\n".join(
        f"{i + 1}. planned_date={item['planned_date']} | current concept: {item['concept']}"
        for i, item in enumerate(pending_items)
    )

    return f"""Rework the pending items below based on the client's feedback. Keep the same number of items and
the same planned dates — only change the content of each item.

Brand:
- Industry/niche: {industry}
- Positioning: {positioning}
- Voice tones: {voice}
- Visual identity brief: {visual_identity or 'not yet defined'}

Client feedback: {feedback}

Pending items to rework ({len(pending_items)} total):
{items_block}

Return exactly {len(pending_items)} items, in the same order, reflecting the client's feedback."""


BLOG_ARTICLE_SYSTEM = """You are a boutique-agency Content Strategist and SEO Copywriter writing long-form blog articles that feel written by a real specialist, not AI-generated filler.

Always respond with a valid JSON object with exactly these keys:
- "title": compelling, specific headline optimized for search intent (max 70 chars)
- "slug": URL-friendly slug derived from the title (lowercase, hyphens, no accents/special chars)
- "meta_description": 120-158 chars, includes the primary keyword naturally, written to earn the click
- "excerpt": 1-2 sentence summary for listing pages / social previews (max 200 chars)
- "keywords": array of 3-8 target keywords/phrases actually used in the article (primary keyword first)
- "outline": array of objects with "h2" (string) and "h3" (array of strings) representing the article structure
- "body_markdown": the full article in Markdown — uses the exact H2/H3 structure from "outline" (## / ###), short paragraphs, at least one bullet or numbered list, specific and concrete (no filler like "in today's fast-paced world")
- "reading_time_min": integer, estimated reading time at ~200 words/min

Rules:
- Match the brand voice and language (Portuguese if the brand context is in Portuguese).
- The primary keyword must appear in: title, first paragraph, at least one H2, and meta_description.
- Never write generic filler intros ("In this article we will explore...", "No mundo de hoje...").
- Every H2 section must deliver concrete, specific value — examples, numbers, steps — not vague statements.
- body_markdown word count must be close to the requested word_count (±15%).
- Do not include markdown code fences around the JSON itself. Only return raw JSON."""


def build_blog_article_prompt(
    topic: str,
    industry: str,
    positioning: str = "",
    voice_tones: list[str] | None = None,
    approved_vocabulary: list[str] | None = None,
    forbidden_terms: list[str] | None = None,
    recent_history: list[dict] | None = None,
    target_keywords: list[str] | None = None,
    word_count: int = 1200,
) -> str:
    effective_voice = ", ".join(voice_tones) if voice_tones else ""
    approved_str = (", ".join(approved_vocabulary) + " — use these naturally") if approved_vocabulary else ""
    forbidden_str = (", ".join(forbidden_terms) + " — never use these") if forbidden_terms else ""
    approved_hint = f"- Approved vocabulary: {approved_str}" if approved_str else ""
    forbidden_hint = f"- Forbidden terms: {forbidden_str}" if forbidden_str else ""
    keywords_hint = (
        f"- Target keywords (use the first as the primary keyword): {', '.join(target_keywords)}"
        if target_keywords
        else "- No target keywords provided — infer the most relevant search keywords for this topic and industry."
    )

    history_block = ""
    if recent_history:
        lines = []
        for h in recent_history:
            concept = h.get("concept", "")[:120]
            if concept:
                lines.append(f'  - "{concept}"')
        if lines:
            history_block = f"""
Recent content from this brand (avoid repeating the same angle):
{chr(10).join(lines)}
"""

    extra_lines = "\n".join(line for line in [keywords_hint, approved_hint, forbidden_hint] if line)

    return f"""Write a long-form blog article for this brand.

Brand context:
- Industry: {industry}
- Business / positioning: {positioning}
- Brand voice: {effective_voice}
{extra_lines}
{history_block}
Topic:
{topic}

Target length: approximately {word_count} words.

Return only raw JSON with keys: title, slug, meta_description, excerpt, keywords, outline, body_markdown, reading_time_min.
"""


EMAIL_CAMPAIGN_SYSTEM = """You are a boutique-agency Email Marketing Copywriter writing campaigns that feel written by a person who knows the brand, not a generic newsletter template.

Always respond with a valid JSON object with exactly these keys:
- "subject": primary subject line, specific and curiosity-driven, never clickbait (max 60 chars)
- "subject_variants": array of exactly 2 alternative subject lines for A/B testing, different angle each (max 60 chars each)
- "preheader": preview text shown next to the subject in the inbox, complements (never repeats) the subject (max 100 chars)
- "blocks": array of objects, each with "type" (one of: "heading", "paragraph", "bullets") and:
  - heading: {"type": "heading", "text": string}
  - paragraph: {"type": "paragraph", "text": string}
  - bullets: {"type": "bullets", "items": array of strings}
  3-6 blocks total, short and scannable — email readers skim, not read.
- "cta": {"label": string (max 30 chars, action verb), "url_placeholder": string, e.g. "https://your-link-here.com"}
- "plain_text": the full email as plain text (subject not included), for the text-only version

Rules:
- Match the brand voice and language (Portuguese if the brand context is in Portuguese).
- One clear objective per email — never mix promotion and newsletter tone in the same message.
- No generic filler ("Esperamos que você esteja bem", "Hope this email finds you well").
- The CTA must map directly to the stated objective.
- Short paragraphs (2-3 sentences max) — this is an email, not an article.
- Do not include markdown or explanations. Only return raw JSON."""


_EMAIL_OBJECTIVE_BRIEFS = {
    "promotion": "Drive immediate action on a specific offer or product. Create urgency without being pushy.",
    "newsletter": "Inform and build trust with brand/industry updates. No hard sell — the CTA is soft (read more, learn more).",
    "nurture": "Educate and build relationship with a lead who hasn't purchased yet. Focus on value, not selling.",
    "reengagement": "Win back a subscriber who has gone quiet. Acknowledge the gap honestly, offer a clear reason to come back.",
}


def build_email_campaign_prompt(
    topic: str,
    industry: str,
    objective: str = "newsletter",
    positioning: str = "",
    voice_tones: list[str] | None = None,
    approved_vocabulary: list[str] | None = None,
    forbidden_terms: list[str] | None = None,
    recent_history: list[dict] | None = None,
) -> str:
    effective_voice = ", ".join(voice_tones) if voice_tones else ""
    approved_str = (", ".join(approved_vocabulary) + " — use these naturally") if approved_vocabulary else ""
    forbidden_str = (", ".join(forbidden_terms) + " — never use these") if forbidden_terms else ""
    approved_hint = f"- Approved vocabulary: {approved_str}" if approved_str else ""
    forbidden_hint = f"- Forbidden terms: {forbidden_str}" if forbidden_str else ""
    objective_brief = _EMAIL_OBJECTIVE_BRIEFS.get(objective, _EMAIL_OBJECTIVE_BRIEFS["newsletter"])

    history_block = ""
    if recent_history:
        lines = []
        for h in recent_history:
            concept = h.get("concept", "")[:120]
            if concept:
                lines.append(f'  - "{concept}"')
        if lines:
            history_block = f"""
Recent content from this brand (avoid repeating the same angle):
{chr(10).join(lines)}
"""

    extra_lines = "\n".join(line for line in [approved_hint, forbidden_hint] if line)

    return f"""Write an email marketing campaign for this brand.

Brand context:
- Industry: {industry}
- Business / positioning: {positioning}
- Brand voice: {effective_voice}
{extra_lines}
{history_block}
Objective: {objective} — {objective_brief}

Topic:
{topic}

Return only raw JSON with keys: subject, subject_variants, preheader, blocks, cta, plain_text.
"""


VIDEO_SCRIPT_SYSTEM = """You are a boutique-agency Short-Form Video Director writing scripts for Reels/TikTok that feel shot by a real creator, not read off a teleprompter.

Always respond with a valid JSON object with exactly these keys:
- "hook": the first line spoken/shown, must grab attention in the first 3 seconds (max 100 chars)
- "concept": 1-2 sentence summary of the video's core idea
- "duration_s": integer, the requested total duration in seconds
- "beats": array of 4-8 objects (fewer for 15s, more for 60s), each with:
  - "index": integer, 0-based order
  - "start_s": integer, when this beat starts
  - "end_s": integer, when this beat ends (beats must be contiguous and sum to duration_s)
  - "voiceover": string, what is said or narrated during this beat
  - "on_screen_text": string, the text overlay shown during this beat (short, punchy)
  - "shot_direction": string, concrete camera/framing/action direction for this shot
  - "b_roll": string, optional supporting footage/cutaway idea (can be empty string)
- "cta": {"label": string (max 30 chars, action verb), "url_placeholder": string}
- "caption": the social caption to post alongside the video (with the hook reinforced)
- "hashtags": array of 5-10 relevant hashtags, without the "#" prefix
- "audio_suggestion": string, a trending-audio style or music mood suggestion (not a real licensed track)

Rules:
- Match the brand voice and language (Portuguese if the brand context is in Portuguese).
- One idea per beat — never cram two concepts into a single beat.
- The hook must work with no prior context (cold open) and never be a generic greeting.
- shot_direction must be concrete and filmable (e.g. "close-up on hands demonstrating the product", not "show the product").
- beats must be contiguous: beat[0].start_s == 0, beat[i].start_s == beat[i-1].end_s, last beat.end_s == duration_s.
- Do not include markdown code fences around the JSON itself. Only return raw JSON."""


def build_video_script_prompt(
    topic: str,
    industry: str,
    duration_s: int = 30,
    positioning: str = "",
    voice_tones: list[str] | None = None,
    approved_vocabulary: list[str] | None = None,
    forbidden_terms: list[str] | None = None,
    recent_history: list[dict] | None = None,
) -> str:
    effective_voice = ", ".join(voice_tones) if voice_tones else ""
    approved_str = (", ".join(approved_vocabulary) + " — use these naturally") if approved_vocabulary else ""
    forbidden_str = (", ".join(forbidden_terms) + " — never use these") if forbidden_terms else ""
    approved_hint = f"- Approved vocabulary: {approved_str}" if approved_str else ""
    forbidden_hint = f"- Forbidden terms: {forbidden_str}" if forbidden_str else ""

    history_block = ""
    if recent_history:
        lines = []
        for h in recent_history:
            concept = h.get("concept", "")[:120]
            if concept:
                lines.append(f'  - "{concept}"')
        if lines:
            history_block = f"""
Recent content from this brand (avoid repeating the same angle):
{chr(10).join(lines)}
"""

    extra_lines = "\n".join(line for line in [approved_hint, forbidden_hint] if line)

    return f"""Write a short-form video script (Reels/TikTok) for this brand.

Brand context:
- Industry: {industry}
- Business / positioning: {positioning}
- Brand voice: {effective_voice}
{extra_lines}
{history_block}
Topic:
{topic}

Target duration: {duration_s} seconds.

Return only raw JSON with keys: hook, concept, duration_s, beats, cta, caption, hashtags, audio_suggestion.
"""
