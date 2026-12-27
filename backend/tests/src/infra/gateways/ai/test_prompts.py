from src.infra.gateways.ai.prompts import (
    CAROUSEL_GENERATION_SYSTEM,
    CONTENT_GENERATION_SYSTEM,
    EDITORIAL_PLAN_SYSTEM,
    assemble_image_prompt,
)


class TestFactualGroundingInSystemPrompts:
    def test_content_generation_system_forbids_fabricated_facts(self):
        assert "Never invent product facts" in CONTENT_GENERATION_SYSTEM

    def test_carousel_generation_system_forbids_fabricated_facts(self):
        assert "Never invent product facts" in CAROUSEL_GENERATION_SYSTEM

    def test_editorial_plan_system_forbids_fabricated_facts(self):
        assert "Never invent product facts" in EDITORIAL_PLAN_SYSTEM


class TestAssembleImagePrompt:
    def test_editorial_photo_has_scene_and_art_direction(self):
        result = assemble_image_prompt(
            scene_description="White ceramic cup on walnut, top-down",
            design_direction="50mm lens, soft daylight, shallow depth of field",
            visual_format="editorial_photo",
            overlay_text=None,
            visual_identity="Editorial still-life, warm tones, soft daylight.",
        )
        assert "[SCENE]" in result
        assert "White ceramic cup on walnut" in result
        assert "[ART DIRECTION]" in result
        assert "50mm lens" in result
        assert "[BRAND VISUAL DNA]" in result
        assert "Editorial still-life" in result

    def test_editorial_photo_blocks_text_in_negative(self):
        result = assemble_image_prompt(
            scene_description="Bread on board",
            design_direction="Top-down, warm light",
            visual_format="editorial_photo",
            overlay_text=None,
            visual_identity="Warm bakery photography.",
        )
        assert "No typography" in result
        assert "no text overlays" in result

    def test_editorial_photo_ignores_overlay_text(self):
        result = assemble_image_prompt(
            scene_description="Bread on board",
            design_direction="Top-down, warm light",
            visual_format="editorial_photo",
            overlay_text="Some headline",
            visual_identity="Warm bakery photography.",
        )
        assert "[TYPOGRAPHY]" not in result
        assert "Some headline" not in result

    def test_mixed_media_includes_typography_block(self):
        result = assemble_image_prompt(
            scene_description="Laptop at night, cinematic blue",
            design_direction="35mm lens, low-angle",
            visual_format="mixed_media",
            overlay_text="Seu notebook carregou. Você não.",
            visual_identity="Premium startup editorial.",
        )
        assert "[TYPOGRAPHY]" in result
        assert "Seu notebook carregou. Você não." in result
        assert "No typography" not in result

    def test_mixed_media_negative_excludes_text_prohibition(self):
        result = assemble_image_prompt(
            scene_description="Coffee mug",
            design_direction="Warm tones",
            visual_format="mixed_media",
            overlay_text="Headline",
            visual_identity="Cozy photography.",
        )
        assert "no cheap promotional banner" in result.lower() or "No cheap promotional banner" in result

    def test_typographic_design_includes_typography_block(self):
        result = assemble_image_prompt(
            scene_description="Dark charcoal background with linen texture",
            design_direction="Flat layout, bold serif typography",
            visual_format="typographic_design",
            overlay_text="A ideia não falhou. A execução falhou.",
            visual_identity="Premium consulting brand.",
        )
        assert "[TYPOGRAPHY]" in result
        assert "A ideia não falhou" in result

    def test_realism_block_always_present(self):
        result = assemble_image_prompt(
            scene_description="Product on shelf",
            design_direction="Studio lighting",
            visual_format="editorial_photo",
            overlay_text=None,
            visual_identity="Clean photography.",
        )
        assert "[REALISM]" in result
        assert "Photorealistic" in result

    def test_negative_block_always_present(self):
        result = assemble_image_prompt(
            scene_description="A scene",
            design_direction="Some direction",
            visual_format="editorial_photo",
            overlay_text=None,
            visual_identity="Some identity.",
        )
        assert "[NEGATIVE]" in result
        assert "malformed anatomy" in result

    def test_result_capped_at_3000_chars(self):
        long_identity = "x" * 2000
        result = assemble_image_prompt(
            scene_description="Scene " * 100,
            design_direction="Direction " * 100,
            visual_format="editorial_photo",
            overlay_text=None,
            visual_identity=long_identity,
        )
        assert len(result) <= 3000

    def test_empty_scene_description_still_renders(self):
        result = assemble_image_prompt(
            scene_description="",
            design_direction="Some direction",
            visual_format="editorial_photo",
            overlay_text=None,
            visual_identity="Some identity.",
        )
        assert "[SCENE]" not in result
        assert "[ART DIRECTION]" in result

    def test_empty_visual_identity_skips_brand_block(self):
        result = assemble_image_prompt(
            scene_description="A scene",
            design_direction="Some direction",
            visual_format="editorial_photo",
            overlay_text=None,
            visual_identity="",
        )
        assert "[BRAND VISUAL DNA]" not in result

    def test_color_palette_included_when_provided(self):
        result = assemble_image_prompt(
            scene_description="A scene",
            design_direction="Some direction",
            visual_format="editorial_photo",
            overlay_text=None,
            visual_identity="Some identity.",
            color_palette=["#FF0000", "#00FF00"],
        )
        assert "[BRAND PALETTE]" in result
        assert "#FF0000" in result
        assert "#00FF00" in result

    def test_color_palette_omitted_when_empty(self):
        result = assemble_image_prompt(
            scene_description="A scene",
            design_direction="Some direction",
            visual_format="editorial_photo",
            overlay_text=None,
            visual_identity="Some identity.",
            color_palette=None,
        )
        assert "[BRAND PALETTE]" not in result

    def test_truncation_preserves_anchor_and_brand_blocks(self):
        result = assemble_image_prompt(
            scene_description="Scene " * 500,
            design_direction="Direction " * 200,
            visual_format="editorial_photo",
            overlay_text=None,
            visual_identity="Brand DNA marker.",
            anchor_description="Anchor marker text.",
            color_palette=["#123456"],
        )
        assert len(result) <= 3000
        assert "[ANCHOR REFERENCE]" in result
        assert "Anchor marker text." in result
        assert "[BRAND PALETTE]" in result
        assert "[BRAND VISUAL DNA]" in result
        assert "Brand DNA marker." in result
        assert "[REALISM]" in result
        assert "[NEGATIVE]" in result

    def test_negative_block_blocks_fabricated_ui_and_metrics(self):
        result = assemble_image_prompt(
            scene_description="A scene",
            design_direction="Some direction",
            visual_format="editorial_photo",
            overlay_text=None,
            visual_identity="Some identity.",
        )
        assert "invented user interfaces" in result
        assert "fabricated numbers" in result
        assert "invented brand names" in result

    def test_negative_block_blocks_fabricated_ui_in_mixed_media(self):
        result = assemble_image_prompt(
            scene_description="A scene",
            design_direction="Some direction",
            visual_format="mixed_media",
            overlay_text="Headline",
            visual_identity="Some identity.",
        )
        assert "invented user interfaces" in result

    def test_mixed_media_negative_restricts_readable_text_to_overlay(self):
        result = assemble_image_prompt(
            scene_description="A scene",
            design_direction="Some direction",
            visual_format="mixed_media",
            overlay_text="Headline",
            visual_identity="Some identity.",
        )
        assert "ONLY readable text allowed" in result

    def test_logo_reference_block_emitted_in_mixed_media(self):
        result = assemble_image_prompt(
            scene_description="A scene",
            design_direction="Some direction",
            visual_format="mixed_media",
            overlay_text="Headline",
            visual_identity="Some identity.",
            logo_description="Green leaf mark next to wordmark",
            has_logo_reference=True,
        )
        assert "[BRAND LOGO]" in result
        assert "reproduce it exactly" in result

    def test_logo_block_absent_in_mixed_media_without_reference(self):
        result = assemble_image_prompt(
            scene_description="A scene",
            design_direction="Some direction",
            visual_format="mixed_media",
            overlay_text="Headline",
            visual_identity="Some identity.",
            logo_description="Green leaf mark next to wordmark",
            has_logo_reference=False,
        )
        assert "[BRAND LOGO]" not in result

    def test_no_logo_description_skips_logo_block_even_with_reference(self):
        result = assemble_image_prompt(
            scene_description="A scene",
            design_direction="Some direction",
            visual_format="mixed_media",
            overlay_text="Headline",
            visual_identity="Some identity.",
            logo_description="",
            has_logo_reference=True,
        )
        assert "[BRAND LOGO]" not in result

    def test_truncation_preserves_logo_reference_block(self):
        result = assemble_image_prompt(
            scene_description="Scene " * 500,
            design_direction="Direction " * 200,
            visual_format="mixed_media",
            overlay_text="Headline",
            visual_identity="Brand DNA marker.",
            logo_description="Green leaf mark next to wordmark",
            has_logo_reference=True,
        )
        assert len(result) <= 3000
        assert "[BRAND LOGO]" in result
        assert "[NEGATIVE]" in result
