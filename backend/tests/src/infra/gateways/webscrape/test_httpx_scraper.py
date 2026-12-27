from __future__ import annotations

from unittest.mock import patch

import httpx
import pytest

from src.infra.gateways.webscrape.httpx_scraper import (
    HttpxSiteScraper,
    _is_private_host,
)

_REAL_HTTPX_CLIENT = httpx.Client

HOME_HTML = """
<html>
<head>
  <title>Padaria Sol Nascente</title>
  <meta name="description" content="Pães artesanais todos os dias">
  <meta property="og:title" content="Padaria Sol Nascente">
  <meta property="og:description" content="Pães artesanais desde 1990">
  <meta property="og:site_name" content="Sol Nascente">
  <meta property="og:image" content="/img/og-logo.png">
  <meta name="theme-color" content="#D4A017">
  <link rel="stylesheet" href="/style.css">
  <link rel="icon" href="/favicon.ico">
</head>
<body>
  <img src="/img/nav-logo.png" alt="Logo Sol Nascente" class="brand-logo">
  <h1>Bem-vindo</h1>
  <p>Pão fresquinho todos os dias, feito com carinho.</p>
  <script>var x = "#000000";</script>
  <style>.hidden { color: #FFFFFF; }</style>
</body>
</html>
"""

CSS_TEXT = """
:root { --brand-primary: #D4A017; --gray-100: #F2F2F2; }
body { font-family: "Poppins", sans-serif; color: #2B2118; background: rgb(255, 250, 240); }
.header { font-family: Poppins, sans-serif; }
"""


def _make_public_transport(html=HOME_HTML, css=CSS_TEXT):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/style.css":
            return httpx.Response(200, text=css, headers={"content-type": "text/css"})
        return httpx.Response(200, text=html, headers={"content-type": "text/html"})

    return httpx.MockTransport(handler)


@pytest.fixture(autouse=True)
def _force_public_host():
    with patch("src.infra.gateways.webscrape.httpx_scraper._is_private_host", return_value=False):
        yield


@pytest.fixture(autouse=True)
def _mock_client(monkeypatch):
    transport = _make_public_transport()

    def _client_factory(*args, **kwargs):
        kwargs["transport"] = transport
        return _REAL_HTTPX_CLIENT(*args, **kwargs)

    monkeypatch.setattr("src.infra.gateways.webscrape.httpx_scraper.httpx.Client", _client_factory)
    yield


class TestFetch:
    def test_extracts_meta_and_og_fields(self):
        snapshot = HttpxSiteScraper().fetch("https://solnascente.com.br")

        assert snapshot.title == "Padaria Sol Nascente"
        assert snapshot.description == "Pães artesanais desde 1990"
        assert snapshot.site_name == "Sol Nascente"

    def test_text_excerpt_ignores_script_and_style_content(self):
        snapshot = HttpxSiteScraper().fetch("https://solnascente.com.br")

        assert "Pão fresquinho" in snapshot.text_excerpt
        assert "#000000" not in snapshot.text_excerpt
        assert "hidden" not in snapshot.text_excerpt

    def test_colors_prioritize_theme_color_and_custom_properties(self):
        snapshot = HttpxSiteScraper().fetch("https://solnascente.com.br")

        assert snapshot.colors[0] == "#D4A017"

    def test_colors_discard_near_white_and_near_black(self):
        snapshot = HttpxSiteScraper().fetch("https://solnascente.com.br")

        assert "#F2F2F2" not in snapshot.colors
        assert "#FFFFFF" not in snapshot.colors
        assert "#000000" not in snapshot.colors

    def test_colors_capped_at_three(self):
        snapshot = HttpxSiteScraper().fetch("https://solnascente.com.br")

        assert len(snapshot.colors) <= 3

    def test_fonts_ignore_generic_fallbacks(self):
        snapshot = HttpxSiteScraper().fetch("https://solnascente.com.br")

        assert "Poppins" in snapshot.fonts
        assert "sans-serif" not in snapshot.fonts

    def test_logo_candidate_prefers_og_image(self):
        snapshot = HttpxSiteScraper().fetch("https://solnascente.com.br")

        assert snapshot.logo_candidate_url == "https://solnascente.com.br/img/og-logo.png"

    def test_logo_candidate_falls_back_to_icon_when_no_og_image(self, monkeypatch):
        html_without_og_image = HOME_HTML.replace(
            '<meta property="og:image" content="/img/og-logo.png">', ""
        )
        transport = _make_public_transport(html=html_without_og_image)
        monkeypatch.setattr(
            "src.infra.gateways.webscrape.httpx_scraper.httpx.Client",
            lambda *a, **kw: _REAL_HTTPX_CLIENT(*a, **{**kw, "transport": transport}),
        )

        snapshot = HttpxSiteScraper().fetch("https://solnascente.com.br")

        assert snapshot.logo_candidate_url == "https://solnascente.com.br/favicon.ico"

    def test_broken_css_link_does_not_break_extraction(self, monkeypatch):
        def handler(request: httpx.Request) -> httpx.Response:
            if request.url.path == "/style.css":
                return httpx.Response(404)
            return httpx.Response(200, text=HOME_HTML, headers={"content-type": "text/html"})

        monkeypatch.setattr(
            "src.infra.gateways.webscrape.httpx_scraper.httpx.Client",
            lambda *a, **kw: _REAL_HTTPX_CLIENT(*a, **{**kw, "transport": httpx.MockTransport(handler)}),
        )

        snapshot = HttpxSiteScraper().fetch("https://solnascente.com.br")

        assert snapshot.title == "Padaria Sol Nascente"

    def test_huge_html_is_truncated(self, monkeypatch):
        huge_html = "<html><body>" + ("a" * 3_000_000) + "</body></html>"

        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(200, text=huge_html, headers={"content-type": "text/html"})

        monkeypatch.setattr(
            "src.infra.gateways.webscrape.httpx_scraper.httpx.Client",
            lambda *a, **kw: _REAL_HTTPX_CLIENT(*a, **{**kw, "transport": httpx.MockTransport(handler)}),
        )

        snapshot = HttpxSiteScraper().fetch("https://solnascente.com.br")

        assert snapshot is not None


class TestSsrfGuard:
    def test_rejects_loopback_url(self):
        with (
            patch("src.infra.gateways.webscrape.httpx_scraper._is_private_host", wraps=_is_private_host),
            pytest.raises(ValueError, match="private/internal host"),
        ):
            HttpxSiteScraper().fetch("http://127.0.0.1/admin")

    def test_rejects_link_local_metadata_url(self):
        with (
            patch("src.infra.gateways.webscrape.httpx_scraper._is_private_host", wraps=_is_private_host),
            pytest.raises(ValueError, match="private/internal host"),
        ):
            HttpxSiteScraper().fetch("http://169.254.169.254/latest/meta-data/")

    def test_rejects_non_http_scheme(self):
        with pytest.raises(ValueError, match="Unsupported URL scheme"):
            HttpxSiteScraper().fetch("ftp://solnascente.com.br")

    def test_redirect_to_private_host_is_rejected(self, monkeypatch):
        def handler(request: httpx.Request) -> httpx.Response:
            if request.url.host == "solnascente.com.br":
                return httpx.Response(302, headers={"location": "http://127.0.0.1/internal"})
            return httpx.Response(200, text=HOME_HTML)

        monkeypatch.setattr(
            "src.infra.gateways.webscrape.httpx_scraper.httpx.Client",
            lambda *a, **kw: _REAL_HTTPX_CLIENT(*a, **{**kw, "transport": httpx.MockTransport(handler)}),
        )

        def _is_private(host: str) -> bool:
            return host == "127.0.0.1"

        with (
            patch("src.infra.gateways.webscrape.httpx_scraper._is_private_host", side_effect=_is_private),
            pytest.raises(ValueError, match="private/internal host"),
        ):
            HttpxSiteScraper().fetch("https://solnascente.com.br")
