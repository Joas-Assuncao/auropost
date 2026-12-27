import uuid
from unittest.mock import patch

from src.infra.gateways.insights.aggregator import (
    PerformanceDigest,
    build_performance_context,
    build_performance_digest,
)

_MODULE = "src.infra.gateways.insights.aggregator"


class TestBuildPerformanceContext:
    def test_returns_none_when_digest_is_none(self):
        with patch("src.infra.gateways.insights.aggregator.build_performance_digest", return_value=None):
            result = build_performance_context(session=object(), workspace_id=uuid.uuid4())

        assert result is None

    def test_returns_serialized_digest_with_lookback_days(self):
        digest = PerformanceDigest(
            sample_size=8,
            window_used="d7",
            avg_engagement_rate=0.045,
            avg_reach=1200.0,
            top_performers=[{"concept": "Behind the scenes"}],
            bottom_performers=[{"concept": "Generic tip"}],
            by_visual_format={"editorial_photo": {"n": 5, "avg_er": 0.06}},
            by_post_type={"authority": {"n": 3, "avg_er": 0.07}},
            by_weekday={"Tuesday": 0.055},
        )
        with patch("src.infra.gateways.insights.aggregator.build_performance_digest", return_value=digest):
            result = build_performance_context(session=object(), workspace_id=uuid.uuid4(), lookback_days=30)

        assert result["sample_size"] == 8
        assert result["lookback_days"] == 30
        assert result["top_performers"] == [{"concept": "Behind the scenes"}]

    def test_returns_none_when_query_raises(self):
        with patch("src.infra.gateways.insights.aggregator.build_performance_digest", side_effect=RuntimeError("boom")):
            result = build_performance_context(session=object(), workspace_id=uuid.uuid4())

        assert result is None


def _post(engagement_rate=0.05, reach=1000, visual_format=None, post_type=None, weekday="Monday"):
    return {
        "concept": "c",
        "visual_format": visual_format,
        "post_type": post_type,
        "engagement_rate": engagement_rate,
        "reach": reach,
        "weekday": weekday,
    }


class TestBuildPerformanceDigestWithExternalPosts:
    def test_reaches_min_sample_size_using_only_external_posts(self):
        external_posts = [_post() for _ in range(5)]
        with patch(f"{_MODULE}._fetch_measured_posts", return_value=[]), \
                patch(f"{_MODULE}._fetch_external_measured_posts", return_value=external_posts):
            digest = build_performance_digest(session=object(), workspace_id=uuid.uuid4())

        assert digest is not None
        assert digest.sample_size == 5

    def test_combines_auropost_and_external_posts_without_duplication(self):
        auropost_posts = [_post() for _ in range(3)]
        external_posts = [_post() for _ in range(3)]
        with patch(f"{_MODULE}._fetch_measured_posts", return_value=auropost_posts), \
                patch(f"{_MODULE}._fetch_external_measured_posts", return_value=external_posts) as fetch_external:
            digest = build_performance_digest(session=object(), workspace_id=uuid.uuid4())

        assert digest.sample_size == 6
        fetch_external.assert_called_once()

    def test_returns_none_when_combined_sample_still_below_minimum(self):
        with patch(f"{_MODULE}._fetch_measured_posts", return_value=[_post()]), \
                patch(f"{_MODULE}._fetch_external_measured_posts", return_value=[_post()]):
            digest = build_performance_digest(session=object(), workspace_id=uuid.uuid4())

        assert digest is None

    def test_external_posts_with_missing_visual_format_and_post_type_are_excluded_from_grouping(self):
        posts = [_post(visual_format=None, post_type=None) for _ in range(5)]
        with patch(f"{_MODULE}._fetch_measured_posts", return_value=[]), \
                patch(f"{_MODULE}._fetch_external_measured_posts", return_value=posts):
            digest = build_performance_digest(session=object(), workspace_id=uuid.uuid4())

        assert digest.by_visual_format == {}
        assert digest.by_post_type == {}
