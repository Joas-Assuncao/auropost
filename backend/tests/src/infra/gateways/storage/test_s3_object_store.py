from __future__ import annotations

from unittest.mock import MagicMock, patch

from src.infra.gateways.storage.s3_object_store import (
    delete_objects,
    generate_presigned_put_url,
)

_CLIENT = "src.infra.gateways.storage.s3_object_store._get_s3_client"


class TestS3ObjectStore:
    def test_generates_presigned_put_with_content_type(self):
        client = MagicMock()
        client.generate_presigned_url.return_value = "https://signed"

        with patch(_CLIENT, return_value=client):
            url = generate_presigned_put_url("bucket", "a/b.png", "image/png", 300)

        assert url == "https://signed"
        client.generate_presigned_url.assert_called_once_with(
            "put_object",
            Params={"Bucket": "bucket", "Key": "a/b.png", "ContentType": "image/png"},
            ExpiresIn=300,
        )

    def test_deletes_keys_in_batch(self):
        client = MagicMock()

        with patch(_CLIENT, return_value=client):
            delete_objects("bucket", ["k1", "k2"])

        client.delete_objects.assert_called_once_with(
            Bucket="bucket", Delete={"Objects": [{"Key": "k1"}, {"Key": "k2"}]}
        )

    def test_noop_on_empty_keys(self):
        client = MagicMock()

        with patch(_CLIENT, return_value=client):
            delete_objects("bucket", [])

        client.delete_objects.assert_not_called()
