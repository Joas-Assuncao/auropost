from src.application.services.content.seo import analyze_seo, estimate_reading_time

_GOOD_BODY = """## Como escolher o café certo

Escolher o café certo envolve entender torra, moagem e origem.

- Torra clara: mais acidez
- Torra escura: mais corpo

## Onde comprar café de qualidade

Compre café em torrefadoras locais para garantir frescor."""


class TestAnalyzeSeo:
    def test_high_score_for_well_optimized_article(self):
        report = analyze_seo(
            title="Como escolher o café certo para o seu dia",
            meta_description="Aprenda como escolher o café certo com dicas práticas sobre torra, moagem e origem para melhorar sua experiência diária." + " x" * 0,
            body_markdown=_GOOD_BODY * 3,
            keywords=["café certo", "torra", "moagem"],
        )
        assert report.score >= 70

    def test_flags_missing_meta_description(self):
        report = analyze_seo(
            title="Título qualquer",
            meta_description="",
            body_markdown=_GOOD_BODY,
            keywords=["café"],
        )
        codes = [i.code for i in report.issues]
        assert "meta_missing" in codes

    def test_flags_meta_too_short(self):
        report = analyze_seo(
            title="Título",
            meta_description="Muito curta.",
            body_markdown=_GOOD_BODY,
            keywords=["café"],
        )
        codes = [i.code for i in report.issues]
        assert "meta_too_short" in codes

    def test_flags_meta_too_long(self):
        report = analyze_seo(
            title="Título",
            meta_description="x" * 200,
            body_markdown=_GOOD_BODY,
            keywords=["café"],
        )
        codes = [i.code for i in report.issues]
        assert "meta_too_long" in codes

    def test_flags_missing_keyword_in_body(self):
        report = analyze_seo(
            title="Um artigo qualquer",
            meta_description="x" * 130,
            body_markdown=_GOOD_BODY,
            keywords=["palavra-chave-inexistente"],
        )
        codes = [i.code for i in report.issues]
        assert "keyword_missing_body" in codes

    def test_flags_no_keywords(self):
        report = analyze_seo(
            title="Título",
            meta_description="x" * 130,
            body_markdown=_GOOD_BODY,
            keywords=[],
        )
        codes = [i.code for i in report.issues]
        assert "no_keywords" in codes

    def test_flags_no_h2(self):
        report = analyze_seo(
            title="Título",
            meta_description="x" * 130,
            body_markdown="Apenas um parágrafo sem estrutura de headings nenhuma.",
            keywords=["café"],
        )
        codes = [i.code for i in report.issues]
        assert "no_h2" in codes

    def test_flags_too_short_body(self):
        report = analyze_seo(
            title="Título",
            meta_description="x" * 130,
            body_markdown="## Curto\n\nMuito curto.",
            keywords=["curto"],
        )
        codes = [i.code for i in report.issues]
        assert "too_short" in codes

    def test_score_never_below_zero(self):
        report = analyze_seo(title="", meta_description="", body_markdown="", keywords=[])
        assert report.score >= 0

    def test_score_capped_at_100(self):
        report = analyze_seo(
            title="café certo",
            meta_description="Café certo: " + "x" * 118,
            body_markdown=_GOOD_BODY * 3,
            keywords=["café certo"],
        )
        assert 0 <= report.score <= 100


class TestEstimateReadingTime:
    def test_estimates_reading_time_from_word_count(self):
        body = " ".join(["palavra"] * 400)
        assert estimate_reading_time(body) == 2

    def test_minimum_one_minute(self):
        assert estimate_reading_time("poucas palavras aqui") == 1
