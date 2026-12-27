import pytest

from src.infra.gateways.image.catalog import IMAGE_MODEL_CATALOG, resolve_image_model


class TestImageModelCatalog:
    def test_catalog_ids_are_unique(self):
        ids = [option.id for option in IMAGE_MODEL_CATALOG]
        assert len(ids) == len(set(ids))

    def test_resolve_returns_matching_option(self):
        option = resolve_image_model("gpt:gpt-image-2")

        assert option.provider == "gpt"
        assert option.model == "gpt-image-2"

    def test_resolve_unknown_id_raises(self):
        with pytest.raises(ValueError, match="Unknown image model option"):
            resolve_image_model("does-not-exist")

    def test_gemini_options_use_image_generation_models(self):
        gemini_models = [option.model for option in IMAGE_MODEL_CATALOG if option.provider == "gemini"]

        assert gemini_models
        assert all("image" in model for model in gemini_models)

    def test_only_gemini_options_support_reference(self):
        for option in IMAGE_MODEL_CATALOG:
            assert option.supports_reference == (option.provider == "gemini")
