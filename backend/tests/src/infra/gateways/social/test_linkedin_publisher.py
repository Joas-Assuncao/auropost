import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.infra.gateways.social.linkedin_publisher import (
    ImageUploadError,
    ImageUploadInitError,
    LinkedInPublishError,
    PostCreateError,
    publish_image,
)


def _mock_response(status_code=200, json_data=None, headers=None, content=b""):
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = json_data or {}
    resp.text = str(json_data)
    resp.content = content
    resp.headers = headers or {}
    return resp


_AUTHOR_URN = "urn:li:person:abc123"
_ACCESS_TOKEN = "TOKEN"
_IMAGE_URL = "https://s3.amazonaws.com/bucket/img.jpg"
_CAPTION = "Meu post no LinkedIn"
_UPLOAD_URL = "https://upload.linkedin.com/image/upload"
_IMAGE_URN = "urn:li:image:C5610AQFj6TdYowm17w"
_POST_URN = "urn:li:share:7123456789"


class TestPublishImage:
    def test_full_flow_calls_three_endpoints_in_order(self):
        init_resp = _mock_response(
            json_data={"value": {"uploadUrl": _UPLOAD_URL, "image": _IMAGE_URN}}
        )
        download_resp = _mock_response(content=b"imagebytes")
        upload_resp = _mock_response(status_code=201)
        post_resp = _mock_response(
            status_code=201,
            headers={"x-restli-id": _POST_URN},
        )

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(side_effect=[init_resp, post_resp])
        mock_client.get = AsyncMock(return_value=download_resp)
        mock_client.put = AsyncMock(return_value=upload_resp)

        with patch("src.infra.gateways.social.linkedin_publisher.httpx.AsyncClient", return_value=mock_client):
            result = asyncio.run(
                publish_image(_AUTHOR_URN, _ACCESS_TOKEN, _IMAGE_URL, _CAPTION)
            )

        assert result == _POST_URN
        assert mock_client.post.call_count == 2
        assert mock_client.get.call_count == 1
        assert mock_client.put.call_count == 1

        init_call = mock_client.post.call_args_list[0]
        assert "initializeUpload" in str(init_call)
        assert _AUTHOR_URN in str(init_call)

        post_call = mock_client.post.call_args_list[1]
        assert "/rest/posts" in str(post_call)
        post_json = post_call[1]["json"]
        assert post_json["author"] == _AUTHOR_URN
        assert post_json["commentary"] == _CAPTION
        assert post_json["content"]["media"]["id"] == _IMAGE_URN

    def test_raises_linked_in_publish_error_on_unsupported_format(self):
        with pytest.raises(LinkedInPublishError, match="unsupported image format"):
            asyncio.run(
                publish_image(_AUTHOR_URN, _ACCESS_TOKEN, "https://s3/img.webp", _CAPTION)
            )

    def test_raises_image_upload_init_error_on_initialize_failure(self):
        init_resp = _mock_response(status_code=403, json_data={"message": "Forbidden"})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=init_resp)

        with patch("src.infra.gateways.social.linkedin_publisher.httpx.AsyncClient", return_value=mock_client), pytest.raises(ImageUploadInitError):
            asyncio.run(
                publish_image(_AUTHOR_URN, _ACCESS_TOKEN, _IMAGE_URL, _CAPTION)
            )

    def test_raises_image_upload_init_error_when_response_missing_fields(self):
        init_resp = _mock_response(json_data={"value": {}})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=init_resp)

        with patch("src.infra.gateways.social.linkedin_publisher.httpx.AsyncClient", return_value=mock_client), pytest.raises(ImageUploadInitError, match="missing uploadUrl"):
            asyncio.run(
                publish_image(_AUTHOR_URN, _ACCESS_TOKEN, _IMAGE_URL, _CAPTION)
            )

    def test_raises_image_upload_error_on_s3_download_failure(self):
        init_resp = _mock_response(
            json_data={"value": {"uploadUrl": _UPLOAD_URL, "image": _IMAGE_URN}}
        )
        download_resp = _mock_response(status_code=403, content=b"")

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=init_resp)
        mock_client.get = AsyncMock(return_value=download_resp)

        with patch("src.infra.gateways.social.linkedin_publisher.httpx.AsyncClient", return_value=mock_client), pytest.raises(ImageUploadError, match="failed to download image"):
            asyncio.run(
                publish_image(_AUTHOR_URN, _ACCESS_TOKEN, _IMAGE_URL, _CAPTION)
            )

    def test_raises_image_upload_error_on_put_failure(self):
        init_resp = _mock_response(
            json_data={"value": {"uploadUrl": _UPLOAD_URL, "image": _IMAGE_URN}}
        )
        download_resp = _mock_response(content=b"imagebytes")
        upload_resp = _mock_response(status_code=500)

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=init_resp)
        mock_client.get = AsyncMock(return_value=download_resp)
        mock_client.put = AsyncMock(return_value=upload_resp)

        with patch("src.infra.gateways.social.linkedin_publisher.httpx.AsyncClient", return_value=mock_client), pytest.raises(ImageUploadError, match="PUT image upload failed"):
            asyncio.run(
                publish_image(_AUTHOR_URN, _ACCESS_TOKEN, _IMAGE_URL, _CAPTION)
            )

    def test_raises_post_create_error_on_posts_api_failure(self):
        init_resp = _mock_response(
            json_data={"value": {"uploadUrl": _UPLOAD_URL, "image": _IMAGE_URN}}
        )
        download_resp = _mock_response(content=b"imagebytes")
        upload_resp = _mock_response(status_code=201)
        post_resp = _mock_response(status_code=422, json_data={"message": "Unprocessable"})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(side_effect=[init_resp, post_resp])
        mock_client.get = AsyncMock(return_value=download_resp)
        mock_client.put = AsyncMock(return_value=upload_resp)

        with patch("src.infra.gateways.social.linkedin_publisher.httpx.AsyncClient", return_value=mock_client), pytest.raises(PostCreateError):
            asyncio.run(
                publish_image(_AUTHOR_URN, _ACCESS_TOKEN, _IMAGE_URL, _CAPTION)
            )

    def test_raises_post_create_error_when_post_urn_missing_from_headers(self):
        init_resp = _mock_response(
            json_data={"value": {"uploadUrl": _UPLOAD_URL, "image": _IMAGE_URN}}
        )
        download_resp = _mock_response(content=b"imagebytes")
        upload_resp = _mock_response(status_code=201)
        post_resp = _mock_response(status_code=201, headers={})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(side_effect=[init_resp, post_resp])
        mock_client.get = AsyncMock(return_value=download_resp)
        mock_client.put = AsyncMock(return_value=upload_resp)

        with patch("src.infra.gateways.social.linkedin_publisher.httpx.AsyncClient", return_value=mock_client), pytest.raises(PostCreateError, match="no post URN"):
            asyncio.run(
                publish_image(_AUTHOR_URN, _ACCESS_TOKEN, _IMAGE_URL, _CAPTION)
            )

    def test_accepts_png_and_gif_formats(self):
        init_resp = _mock_response(
            json_data={"value": {"uploadUrl": _UPLOAD_URL, "image": _IMAGE_URN}}
        )
        download_resp = _mock_response(content=b"imagebytes")
        upload_resp = _mock_response(status_code=201)
        post_resp = _mock_response(
            status_code=201,
            headers={"x-restli-id": _POST_URN},
        )

        for ext in [".png", ".gif"]:
            mock_client = AsyncMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client.post = AsyncMock(side_effect=[init_resp, post_resp])
            mock_client.get = AsyncMock(return_value=download_resp)
            mock_client.put = AsyncMock(return_value=upload_resp)

            with patch("src.infra.gateways.social.linkedin_publisher.httpx.AsyncClient", return_value=mock_client):
                result = asyncio.run(
                    publish_image(_AUTHOR_URN, _ACCESS_TOKEN, f"https://s3/img{ext}", _CAPTION)
                )
            assert result == _POST_URN
