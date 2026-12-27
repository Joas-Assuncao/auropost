"""Análise SEO local (sem IA) para artigos de blog.

Roda sobre o Markdown já gerado — não faz chamada de rede, então é
barata o suficiente para rodar em toda geração e reexecutar sob demanda
(ex.: depois de uma edição manual do artigo).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_META_MIN = 120
_META_MAX = 158
_WORDS_PER_MINUTE = 200


@dataclass(frozen=True)
class SeoIssue:
    severity: str  # "critical" | "warning" | "suggestion"
    code: str
    message: str


@dataclass(frozen=True)
class SeoReport:
    score: int
    issues: list[SeoIssue] = field(default_factory=list)


def _word_count(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text, flags=re.UNICODE))


def _keyword_density(body: str, keyword: str) -> float:
    if not keyword.strip():
        return 0.0
    words = _word_count(body)
    if words == 0:
        return 0.0
    occurrences = len(re.findall(re.escape(keyword.lower()), body.lower()))
    return (occurrences / words) * 100


def _extract_headings(body_markdown: str) -> list[tuple[int, str]]:
    headings: list[tuple[int, str]] = []
    for line in body_markdown.splitlines():
        match = re.match(r"^(#{1,6})\s+(.*)$", line.strip())
        if match:
            headings.append((len(match.group(1)), match.group(2).strip()))
    return headings


def analyze_seo(
    title: str,
    meta_description: str,
    body_markdown: str,
    keywords: list[str],
) -> SeoReport:
    issues: list[SeoIssue] = []
    primary_keyword = keywords[0] if keywords else ""

    # Meta description length
    meta_len = len(meta_description.strip())
    if meta_len == 0:
        issues.append(SeoIssue("critical", "meta_missing", "Meta description is missing."))
    elif meta_len < _META_MIN:
        issues.append(SeoIssue("warning", "meta_too_short", f"Meta description is {meta_len} chars (recommended {_META_MIN}-{_META_MAX})."))
    elif meta_len > _META_MAX:
        issues.append(SeoIssue("warning", "meta_too_long", f"Meta description is {meta_len} chars (recommended {_META_MIN}-{_META_MAX})."))

    # Primary keyword presence
    if not primary_keyword:
        issues.append(SeoIssue("warning", "no_keywords", "No target keywords defined."))
    else:
        kw_lower = primary_keyword.lower()
        if kw_lower not in title.lower():
            issues.append(SeoIssue("warning", "keyword_missing_title", "Primary keyword not found in title."))
        if kw_lower not in meta_description.lower():
            issues.append(SeoIssue("suggestion", "keyword_missing_meta", "Primary keyword not found in meta description."))

        density = _keyword_density(body_markdown, primary_keyword)
        if density == 0:
            issues.append(SeoIssue("critical", "keyword_missing_body", "Primary keyword not found in the article body."))
        elif density > 3.0:
            issues.append(SeoIssue("suggestion", "keyword_overused", f"Keyword density is {density:.1f}% (recommended under 3%)."))

    # Heading structure
    headings = _extract_headings(body_markdown)
    h2_count = sum(1 for level, _ in headings if level == 2)
    if h2_count == 0:
        issues.append(SeoIssue("critical", "no_h2", "Article has no H2 sections."))
    elif h2_count < 2:
        issues.append(SeoIssue("suggestion", "few_h2", "Article has only one H2 section — consider breaking content further."))

    if primary_keyword and not any(primary_keyword.lower() in h.lower() for level, h in headings if level == 2):
        issues.append(SeoIssue("suggestion", "keyword_missing_headings", "Primary keyword not found in any H2 heading."))

    # Lists (readability signal)
    has_list = bool(re.search(r"^\s*([-*]|\d+\.)\s+", body_markdown, flags=re.MULTILINE))
    if not has_list:
        issues.append(SeoIssue("suggestion", "no_lists", "Article has no bullet or numbered lists."))

    # Word count sanity
    words = _word_count(body_markdown)
    if words < 300:
        issues.append(SeoIssue("critical", "too_short", f"Article body has only {words} words (recommended 300+)."))

    score = 100
    for issue in issues:
        score -= {"critical": 20, "warning": 10, "suggestion": 5}[issue.severity]
    score = max(0, min(100, score))

    return SeoReport(score=score, issues=issues)


def estimate_reading_time(body_markdown: str) -> int:
    words = _word_count(body_markdown)
    return max(1, round(words / _WORDS_PER_MINUTE))
