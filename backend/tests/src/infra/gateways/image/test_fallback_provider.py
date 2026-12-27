from unittest.mock import MagicMock

import pytest

from src.infra.gateways.image.base import GeneratedImage, ReferenceImage
from src.infra.gateways.image.fallback_provider import (
    AllImageProvidersFailedError,
    FallbackImageProvider,
)


def _make_factory(name: str, images=None, raises=None):
    provider = MagicMock()
    if raises:
        provider.generate_batch.side_effect = raises
    else:
        provider.generate_batch.return_value = images or []
    return (name, lambda: provider), provider


def _make_failing_factory(name: str, error: Exception):
    def build():
        raise error

    return (name, build)


class TestFallbackImageProvider:
    def test_returns_first_provider_result_when_successful(self):
        expected = [GeneratedImage(data=b"img", model="provider-a")]
        factory_a, provider_a = _make_factory("a", images=expected)
        factory_b, provider_b = _make_factory("b", images=[GeneratedImage(data=b"img2", model="provider-b")])

        provider = FallbackImageProvider([factory_a, factory_b])
        result = provider.generate_batch("a prompt", n=1)

        assert result == expected
        provider_b.generate_batch.assert_not_called()

    def test_falls_back_to_second_provider_when_first_fails(self):
        expected = [GeneratedImage(data=b"img2", model="provider-b")]
        factory_a, provider_a = _make_factory("a", raises=RuntimeError("quota exceeded"))
        factory_b, provider_b = _make_factory("b", images=expected)

        provider = FallbackImageProvider([factory_a, factory_b])
        result = provider.generate_batch("a prompt", n=1)

        assert result == expected
        provider_a.generate_batch.assert_called_once()
        provider_b.generate_batch.assert_called_once()

    def test_raises_when_all_providers_fail(self):
        factory_1, _ = _make_factory("p1", raises=RuntimeError("fail 1"))
        factory_2, _ = _make_factory("p2", raises=ConnectionError("fail 2"))
        factory_3, _ = _make_factory("p3", raises=ValueError("fail 3"))

        provider = FallbackImageProvider([factory_1, factory_2, factory_3])

        with pytest.raises(AllImageProvidersFailedError):
            provider.generate_batch("a prompt", n=4)

    def test_passes_correct_args_to_provider(self):
        expected = [GeneratedImage(data=b"x", model="m")]
        factory_a, provider_a = _make_factory("a", images=expected)

        provider = FallbackImageProvider([factory_a])
        provider.generate_batch("my visual prompt", n=4)

        provider_a.generate_batch.assert_called_once_with("my visual prompt", 4)

    def test_skips_failed_providers_and_does_not_retry_them(self):
        results = [GeneratedImage(data=b"ok", model="third")]
        factory_1, p1 = _make_factory("p1", raises=RuntimeError("down"))
        factory_2, p2 = _make_factory("p2", raises=RuntimeError("also down"))
        factory_3, p3 = _make_factory("p3", images=results)

        provider = FallbackImageProvider([factory_1, factory_2, factory_3])
        result = provider.generate_batch("prompt", n=1)

        assert result == results
        assert p1.generate_batch.call_count == 1
        assert p2.generate_batch.call_count == 1
        assert p3.generate_batch.call_count == 1

    def test_falls_back_when_provider_instantiation_fails(self):
        expected = [GeneratedImage(data=b"fallback", model="gpt")]
        failing_factory = _make_failing_factory("gemini", ValueError("No API key"))
        success_factory, success_provider = _make_factory("gpt", images=expected)

        provider = FallbackImageProvider([failing_factory, success_factory])
        result = provider.generate_batch("prompt", n=1)

        assert result == expected
        success_provider.generate_batch.assert_called_once()

    def test_prioritizes_reference_capable_provider_when_references_given(self):
        expected = [GeneratedImage(data=b"img", model="gemini")]
        factory_gpt, provider_gpt = _make_factory("gpt", images=[GeneratedImage(data=b"x", model="gpt")])
        factory_gemini, provider_gemini = _make_factory("gemini", images=expected)
        references = [ReferenceImage(data=b"anchor")]

        provider = FallbackImageProvider([factory_gpt, factory_gemini])
        result = provider.generate_batch("prompt", n=1, references=references)

        assert result == expected
        provider_gemini.generate_batch.assert_called_once_with("prompt", 1, references=references)
        provider_gpt.generate_batch.assert_not_called()

    def test_incapable_provider_still_used_without_references_kwarg(self):
        expected = [GeneratedImage(data=b"img", model="gpt")]
        factory_gpt, provider_gpt = _make_factory("gpt", images=expected)
        references = [ReferenceImage(data=b"anchor")]

        provider = FallbackImageProvider([factory_gpt])
        result = provider.generate_batch("prompt", n=1, references=references)

        assert result == expected
        provider_gpt.generate_batch.assert_called_once_with("prompt", 1)

    def test_no_references_calls_provider_without_kwarg(self):
        expected = [GeneratedImage(data=b"img", model="gemini")]
        factory_gemini, provider_gemini = _make_factory("gemini", images=expected)

        provider = FallbackImageProvider([factory_gemini])
        provider.generate_batch("prompt", n=1)

        provider_gemini.generate_batch.assert_called_once_with("prompt", 1)
