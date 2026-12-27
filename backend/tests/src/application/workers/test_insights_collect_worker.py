from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

from src.application.workers.insights_collect_worker import InsightsCollectWorkerHandler

_MODULE = "src.application.workers.insights_collect_worker"


def _make_account(
    account_id=None,
    workspace_id=None,
    platform="instagram",
    deleted_at=None,
    token_expires_at=None,
    scopes=None,
):
    account = MagicMock()
    account.id = account_id or uuid.uuid4()
    account.workspace_id = workspace_id or uuid.uuid4()
    account.platform = platform
    account.deleted_at = deleted_at
    account.token_expires_at = token_expires_at
    account.scopes = json.dumps(scopes) if scopes is not None else None
    account.access_token = "encrypted-token"
    account.alert_sent_at = None
    return account


def _make_uow(account, snapshot_query_result=None, publication=None):
    session = MagicMock()
    session.add = MagicMock()

    def query_side_effect(model):
        m = MagicMock()
        model_name = getattr(model, "__name__", str(model))
        if model_name == "SocialAccount":
            m.filter.return_value.first.return_value = account
        elif model_name == "PublicationMetricSnapshot":
            m.filter.return_value.first.return_value = snapshot_query_result
        elif model_name == "ContentPublication":
            m.filter.return_value.first.return_value = publication
        else:
            m.filter.return_value.first.return_value = None
        return m

    session.query.side_effect = query_side_effect
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=session)
    uow.__exit__ = MagicMock(return_value=False)
    return uow, session


class TestInsightsCollectWorkerHandler:
    def test_token_expired_short_circuits_before_http(self):
        account = _make_account(
            token_expires_at=datetime.now(UTC) - timedelta(hours=1),
            scopes=["instagram_business_manage_insights"],
        )
        uow, session = _make_uow(account)

        with patch(f"{_MODULE}.get_insights_provider") as mock_provider:
            mock_provider.return_value = MagicMock(required_scopes=["instagram_business_manage_insights"])
            InsightsCollectWorkerHandler(uow).handle(
                {
                    "social_account_id": str(account.id),
                    "publications": [{"publication_id": str(uuid.uuid4()), "window_key": "d1"}],
                }
            )

        added = session.add.call_args[0][0]
        assert added.collection_status == "error"
        assert added.error_code == "token_expired"

    def test_insufficient_scope_short_circuits_before_http(self):
        account = _make_account(scopes=["instagram_business_basic"])
        uow, session = _make_uow(account)

        with patch(f"{_MODULE}.get_insights_provider") as mock_provider:
            mock_provider.return_value = MagicMock(required_scopes=["instagram_business_manage_insights"])
            InsightsCollectWorkerHandler(uow).handle(
                {
                    "social_account_id": str(account.id),
                    "publications": [{"publication_id": str(uuid.uuid4()), "window_key": "d1"}],
                }
            )

        added = session.add.call_args[0][0]
        assert added.collection_status == "error"
        assert added.error_code == "insufficient_scope"

    def test_unsupported_platform_marks_snapshot_unsupported(self):
        account = _make_account(platform="linkedin")
        uow, session = _make_uow(account)

        with patch(f"{_MODULE}.get_insights_provider", return_value=None):
            InsightsCollectWorkerHandler(uow).handle(
                {
                    "social_account_id": str(account.id),
                    "publications": [{"publication_id": str(uuid.uuid4()), "window_key": "d1"}],
                }
            )

        added = session.add.call_args[0][0]
        assert added.collection_status == "unsupported"

    def test_reexecution_does_not_duplicate_ok_snapshot(self):
        account = _make_account(scopes=["instagram_business_manage_insights"])
        existing_ok_snapshot = MagicMock(collection_status="ok")
        publication = MagicMock(external_post_id="ig-post-1")
        uow, session = _make_uow(account, snapshot_query_result=existing_ok_snapshot, publication=publication)

        async def fake_fetch(*_args, **_kwargs):
            raise AssertionError("should never call the provider once snapshot is already ok")

        with patch(f"{_MODULE}.decrypt", return_value="plain-token"), \
             patch(f"{_MODULE}.get_insights_provider") as mock_provider:
            provider_instance = MagicMock(required_scopes=["instagram_business_manage_insights"])
            provider_instance.fetch_post_metrics = fake_fetch
            mock_provider.return_value = provider_instance
            InsightsCollectWorkerHandler(uow).handle(
                {
                    "social_account_id": str(account.id),
                    "publications": [{"publication_id": str(uuid.uuid4()), "window_key": "d1"}],
                }
            )

        session.add.assert_not_called()

    def test_empty_publications_does_nothing(self):
        uow = MagicMock()

        InsightsCollectWorkerHandler(uow).handle({"social_account_id": str(uuid.uuid4()), "publications": []})

        uow.__enter__.assert_not_called()
