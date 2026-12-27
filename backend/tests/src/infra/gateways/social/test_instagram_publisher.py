import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.infra.gateways.social.instagram_publisher import (
    MediaCreationError,
    MediaProcessingError,
    MediaPublishError,
    publish_carousel,
    publish_image,
)


def _mock_response(status_code=200, json_data=None):
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = json_data or {}
    resp.text = str(json_data)
    return resp


class TestPublishCarousel:
    def _make_client(self, child_ids, parent_id, post_id):
        child_resps = [_mock_response(json_data={"id": cid}) for cid in child_ids]
        parent_resp = _mock_response(json_data={"id": parent_id})
        status_resp = _mock_response(json_data={"status_code": "FINISHED"})
        publish_resp = _mock_response(json_data={"id": post_id})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(side_effect=[*child_resps, parent_resp, publish_resp])
        mock_client.get = AsyncMock(return_value=status_resp)
        return mock_client

    def test_full_carousel_flow_two_slides(self):
        child_ids = ["child-1", "child-2"]
        parent_id = "parent-id"
        post_id = "post-id"
        image_urls = ["https://s3/a.jpg", "https://s3/b.jpg"]

        mock_client = self._make_client(child_ids, parent_id, post_id)

        with patch("src.infra.gateways.social.instagram_publisher.httpx.AsyncClient", return_value=mock_client):
            result = asyncio.run(
                publish_carousel("ig-user", "TOKEN", image_urls, "caption")
            )

        assert result == post_id
        assert mock_client.post.call_count == 4  # 2 children + 1 parent + 1 publish
        assert mock_client.get.call_count == 1

        child_call = mock_client.post.call_args_list[0]
        assert "is_carousel_item" in child_call[1]["params"]
        assert child_call[1]["params"]["is_carousel_item"] == "true"
        assert "caption" not in child_call[1]["params"]

        parent_call = mock_client.post.call_args_list[2]
        assert parent_call[1]["params"]["media_type"] == "CAROUSEL"
        assert parent_call[1]["params"]["children"] == "child-1,child-2"
        assert parent_call[1]["params"]["caption"] == "caption"

    def test_raises_on_fewer_than_two_images(self):
        with pytest.raises(MediaCreationError, match="2-10"):
            asyncio.run(publish_carousel("ig-user", "TOKEN", ["https://s3/a.jpg"], "caption"))

    def test_raises_on_more_than_ten_images(self):
        urls = [f"https://s3/{i}.jpg" for i in range(11)]
        with pytest.raises(MediaCreationError, match="2-10"):
            asyncio.run(publish_carousel("ig-user", "TOKEN", urls, "caption"))

    def test_raises_media_creation_error_on_child_failure(self):
        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=_mock_response(status_code=400, json_data={"error": "bad"}))

        with patch("src.infra.gateways.social.instagram_publisher.httpx.AsyncClient", return_value=mock_client), pytest.raises(MediaCreationError):
            asyncio.run(publish_carousel("ig-user", "TOKEN", ["https://s3/a.jpg", "https://s3/b.jpg"], "cap"))


class TestPublishImage:
    def test_full_flow_calls_three_endpoints_in_order(self):
        creation_id = "18586604332036589"
        post_id = "17841401097655308"

        media_resp = _mock_response(json_data={"id": creation_id})
        status_resp = _mock_response(json_data={"id": creation_id, "status_code": "FINISHED"})
        publish_resp = _mock_response(json_data={"id": post_id})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(side_effect=[media_resp, publish_resp])
        mock_client.get = AsyncMock(return_value=status_resp)

        with patch("src.infra.gateways.social.instagram_publisher.httpx.AsyncClient", return_value=mock_client):
            result = asyncio.run(
                publish_image("17841401097655307", "TOKEN", "https://s3/img.jpg", "Testando")
            )

        assert result == post_id
        assert mock_client.post.call_count == 2
        assert mock_client.get.call_count == 1

        first_post_call = mock_client.post.call_args_list[0]
        first_url = first_post_call[0][0]
        assert "17841401097655307/media" in first_url
        assert "graph.instagram.com" in first_url
        assert first_post_call[1]["params"]["image_url"] == "https://s3/img.jpg"
        assert first_post_call[1]["params"]["caption"] == "Testando"

        second_post_call = mock_client.post.call_args_list[1]
        second_url = second_post_call[0][0]
        assert "17841401097655307/media_publish" in second_url
        assert "graph.instagram.com" in second_url
        assert second_post_call[1]["params"]["creation_id"] == creation_id

    def test_raises_media_creation_error_on_post_media_failure(self):
        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=_mock_response(status_code=400, json_data={"error": "bad"}))

        with patch("src.infra.gateways.social.instagram_publisher.httpx.AsyncClient", return_value=mock_client), pytest.raises(MediaCreationError):
            asyncio.run(
                publish_image("ig-id", "TOKEN", "https://s3/img.jpg", "caption")
            )

    def test_polls_until_finished(self):
        creation_id = "container-id"
        post_id = "post-id"

        media_resp = _mock_response(json_data={"id": creation_id})
        in_progress = _mock_response(json_data={"status_code": "IN_PROGRESS"})
        finished = _mock_response(json_data={"status_code": "FINISHED"})
        publish_resp = _mock_response(json_data={"id": post_id})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(side_effect=[media_resp, publish_resp])
        mock_client.get = AsyncMock(side_effect=[in_progress, in_progress, finished])

        with patch("src.infra.gateways.social.instagram_publisher.httpx.AsyncClient", return_value=mock_client), \
             patch("src.infra.gateways.social.instagram_publisher.asyncio.sleep", new_callable=AsyncMock):
            result = asyncio.run(
                publish_image("ig-id", "TOKEN", "https://s3/img.jpg", "caption")
            )

        assert result == post_id
        assert mock_client.get.call_count == 3

    def test_raises_media_processing_error_on_error_status(self):
        creation_id = "container-id"
        media_resp = _mock_response(json_data={"id": creation_id})
        error_resp = _mock_response(json_data={"status_code": "ERROR"})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=media_resp)
        mock_client.get = AsyncMock(return_value=error_resp)

        with patch("src.infra.gateways.social.instagram_publisher.httpx.AsyncClient", return_value=mock_client), pytest.raises(MediaProcessingError, match="ERROR"):
            asyncio.run(
                publish_image("ig-id", "TOKEN", "https://s3/img.jpg", "caption")
            )

    def test_raises_media_processing_error_on_poll_timeout(self):
        creation_id = "container-id"
        media_resp = _mock_response(json_data={"id": creation_id})
        in_progress = _mock_response(json_data={"status_code": "IN_PROGRESS"})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=media_resp)
        mock_client.get = AsyncMock(return_value=in_progress)

        with patch("src.infra.gateways.social.instagram_publisher.httpx.AsyncClient", return_value=mock_client), patch("src.infra.gateways.social.instagram_publisher.asyncio.sleep", new_callable=AsyncMock), patch("src.infra.gateways.social.instagram_publisher._POLL_TIMEOUT", 4), patch("src.infra.gateways.social.instagram_publisher._POLL_INTERVAL", 2), pytest.raises(MediaProcessingError, match="did not reach FINISHED"):
            asyncio.run(
                publish_image("ig-id", "TOKEN", "https://s3/img.jpg", "caption")
            )

    def test_raises_media_publish_error_on_media_publish_failure(self):
        creation_id = "container-id"
        media_resp = _mock_response(json_data={"id": creation_id})
        finished = _mock_response(json_data={"status_code": "FINISHED"})
        publish_error = _mock_response(status_code=400, json_data={"error": "quota exceeded"})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(side_effect=[media_resp, publish_error])
        mock_client.get = AsyncMock(return_value=finished)

        with patch("src.infra.gateways.social.instagram_publisher.httpx.AsyncClient", return_value=mock_client), pytest.raises(MediaPublishError):
            asyncio.run(
                publish_image("ig-id", "TOKEN", "https://s3/img.jpg", "caption")
            )
