from __future__ import annotations

import ipaddress
import logging
import re
import socket
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

import httpx

from .base import SiteScraper, SiteSnapshot

logger = logging.getLogger(__name__)

USER_AGENT = "AuropostBrandBot/1.0 (+https://auropost.com)"
REQUEST_TIMEOUT = 10.0
MAX_HTML_BYTES = 1_500_000
MAX_CSS_BYTES = 500_000
MAX_CSS_FILES = 2
MAX_REDIRECTS = 5
TEXT_EXCERPT_MAX_CHARS = 4000
MAX_IMAGE_BYTES = 5 * 1024 * 1024

_HEX3_RE = re.compile(r"#([0-9a-fA-F]{3})\b")
_HEX6_RE = re.compile(r"#([0-9a-fA-F]{6})\b")
_RGB_RE = re.compile(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)")
_CUSTOM_PROP_RE = re.compile(
    r"(--[\w-]*(?:primary|brand|accent)[\w-]*)\s*:\s*([^;]+);", re.IGNORECASE
)
_FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;}\n]+)", re.IGNORECASE)
_GENERIC_FONT_FALLBACKS = {
    "sans-serif",
    "serif",
    "monospace",
    "cursive",
    "fantasy",
    "system-ui",
    "-apple-system",
    "blinkmacsystemfont",
    "segoe ui",
    "arial",
    "helvetica",
    "inherit",
}


def _is_private_host(host: str) -> bool:
    try:
        infos = socket.getaddrinfo(host, None)
    except OSError:
        return True

    for info in infos:
        raw_ip = info[4][0]
        try:
            ip = ipaddress.ip_address(raw_ip)
        except ValueError:
            return True
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        ):
            return True
    return False


def _validate_public_url(url: str) -> urlparse:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"Unsupported URL scheme: {parsed.scheme!r}")
    if not parsed.hostname:
        raise ValueError("URL has no hostname")
    if _is_private_host(parsed.hostname):
        raise ValueError(f"Refusing to fetch private/internal host: {parsed.hostname!r}")
    return parsed


class _HomePageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title: str | None = None
        self.meta_description: str | None = None
        self.og_title: str | None = None
        self.og_description: str | None = None
        self.og_site_name: str | None = None
        self.og_image: str | None = None
        self.icon_href: str | None = None
        self.apple_icon_href: str | None = None
        self.stylesheet_hrefs: list[str] = []
        self.theme_color: str | None = None
        self.logo_img_src: str | None = None
        self.text_chunks: list[str] = []

        self._in_title = False
        self._skip_text_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = {k.lower(): (v or "") for k, v in attrs}

        if tag == "title":
            self._in_title = True
        elif tag in ("script", "style", "noscript"):
            self._skip_text_depth += 1
        elif tag == "meta":
            name = attrs_dict.get("name", "").lower()
            prop = attrs_dict.get("property", "").lower()
            content = attrs_dict.get("content", "")
            if name == "description" and content:
                self.meta_description = content
            elif name == "theme-color" and content:
                self.theme_color = content
            elif prop == "og:title" and content:
                self.og_title = content
            elif prop == "og:description" and content:
                self.og_description = content
            elif prop == "og:site_name" and content:
                self.og_site_name = content
            elif prop == "og:image" and content:
                self.og_image = content
        elif tag == "link":
            rel = attrs_dict.get("rel", "").lower()
            href = attrs_dict.get("href", "")
            if not href:
                return
            if "apple-touch-icon" in rel:
                self.apple_icon_href = href
            elif "icon" in rel:
                self.icon_href = href
            elif rel == "stylesheet":
                self.stylesheet_hrefs.append(href)
        elif tag == "img" and not self.logo_img_src:
            src = attrs_dict.get("src", "")
            alt = attrs_dict.get("alt", "").lower()
            cls = attrs_dict.get("class", "").lower()
            if src and ("logo" in alt or "logo" in cls or "logo" in src.lower()):
                self.logo_img_src = src

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag in ("script", "style", "noscript") and self._skip_text_depth > 0:
            self._skip_text_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._in_title and not self.title:
            self.title = data.strip() or self.title
            return
        if self._skip_text_depth > 0:
            return
        stripped = data.strip()
        if stripped:
            self.text_chunks.append(stripped)


def _normalize_hex(value: str) -> str:
    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)
    return f"#{value.upper()}"


def _is_neutral(hex_color: str) -> bool:
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (1, 3, 5))
    max_c, min_c = max(r, g, b), min(r, g, b)
    luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    saturation = 0 if max_c == 0 else (max_c - min_c) / max_c
    if luminance < 0.08 or luminance > 0.94:
        return True
    return saturation < 0.12


def _extract_colors_from_css(css_text: str) -> Counter[str]:
    counts: Counter[str] = Counter()

    for match in _HEX6_RE.finditer(css_text):
        hex_color = _normalize_hex(match.group(1))
        if not _is_neutral(hex_color):
            counts[hex_color] += 1

    for match in _HEX3_RE.finditer(css_text):
        hex_color = _normalize_hex(match.group(1))
        if not _is_neutral(hex_color):
            counts[hex_color] += 1

    for r, g, b in _RGB_RE.findall(css_text):
        try:
            hex_color = f"#{int(r):02X}{int(g):02X}{int(b):02X}"
        except ValueError:
            continue
        if not _is_neutral(hex_color):
            counts[hex_color] += 1

    for _, value in _CUSTOM_PROP_RE.findall(css_text):
        for hex_match in _HEX6_RE.finditer(value):
            hex_color = _normalize_hex(hex_match.group(1))
            if not _is_neutral(hex_color):
                counts[hex_color] += 5

    return counts


def _extract_fonts_from_css(css_text: str) -> Counter[str]:
    counts: Counter[str] = Counter()
    for match in _FONT_FAMILY_RE.findall(css_text):
        for candidate in match.split(","):
            name = candidate.strip().strip("'\"")
            if not name or name.lower() in _GENERIC_FONT_FALLBACKS:
                continue
            counts[name] += 1
    return counts


class HttpxSiteScraper(SiteScraper):
    def fetch(self, url: str) -> SiteSnapshot:
        with httpx.Client(
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT,
            follow_redirects=False,
        ) as client:
            html = self._fetch_html(client, url)
            parser = _HomePageParser()
            parser.feed(html)

            snapshot = SiteSnapshot(
                title=parser.og_title or parser.title,
                description=parser.og_description or parser.meta_description,
                site_name=parser.og_site_name,
                text_excerpt=" ".join(parser.text_chunks)[:TEXT_EXCERPT_MAX_CHARS],
            )

            color_counts: Counter[str] = Counter()
            font_counts: Counter[str] = Counter()
            if parser.theme_color:
                normalized = self._normalize_any_color(parser.theme_color)
                if normalized and not _is_neutral(normalized):
                    color_counts[normalized] += 10

            for href in parser.stylesheet_hrefs[:MAX_CSS_FILES]:
                css_text = self._fetch_css(client, url, href)
                if not css_text:
                    continue
                color_counts.update(_extract_colors_from_css(css_text))
                font_counts.update(_extract_fonts_from_css(css_text))

            snapshot.colors = [color for color, _ in color_counts.most_common(3)]
            snapshot.fonts = [font for font, _ in font_counts.most_common(3)]
            snapshot.logo_candidate_url = self._resolve_logo_url(url, parser)

            return snapshot

    def fetch_binary(self, url: str) -> tuple[bytes, str] | None:
        try:
            with httpx.Client(
                headers={"User-Agent": USER_AGENT},
                timeout=REQUEST_TIMEOUT,
                follow_redirects=False,
            ) as client:
                current_url = url
                for _ in range(MAX_REDIRECTS):
                    _validate_public_url(current_url)
                    response = client.get(current_url)
                    if response.is_redirect:
                        location = response.headers.get("location")
                        if not location:
                            return None
                        current_url = urljoin(current_url, location)
                        continue
                    response.raise_for_status()
                    content_type = response.headers.get("content-type", "").split(";")[0].strip()
                    return response.content[:MAX_IMAGE_BYTES], content_type
                return None
        except Exception as exc:
            logger.info("Skipping unreachable image %r: %s", url, exc)
            return None

    def _fetch_html(self, client: httpx.Client, url: str) -> str:
        current_url = url
        for _ in range(MAX_REDIRECTS):
            _validate_public_url(current_url)
            response = client.get(current_url)
            if response.is_redirect:
                location = response.headers.get("location")
                if not location:
                    break
                current_url = urljoin(current_url, location)
                continue
            response.raise_for_status()
            content = response.content[:MAX_HTML_BYTES]
            return content.decode(response.encoding or "utf-8", errors="ignore")
        raise ValueError(f"Too many redirects while fetching {url!r}")

    def _fetch_css(self, client: httpx.Client, base_url: str, href: str) -> str | None:
        try:
            css_url = urljoin(base_url, href)
            _validate_public_url(css_url)
            response = client.get(css_url)
            response.raise_for_status()
            return response.content[:MAX_CSS_BYTES].decode(response.encoding or "utf-8", errors="ignore")
        except Exception as exc:
            logger.info("Skipping unreachable CSS %r: %s", href, exc)
            return None

    def _resolve_logo_url(self, base_url: str, parser: _HomePageParser) -> str | None:
        candidate = parser.og_image or parser.apple_icon_href or parser.icon_href or parser.logo_img_src
        if not candidate:
            return None
        return urljoin(base_url, candidate)

    @staticmethod
    def _normalize_any_color(value: str) -> str | None:
        value = value.strip()
        hex_match = _HEX6_RE.match(value) or _HEX3_RE.match(value)
        if hex_match:
            return _normalize_hex(hex_match.group(1))
        return None
