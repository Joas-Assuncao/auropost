import uuid
from unittest.mock import MagicMock, patch

from src.infra.gateways.social.publish_notifications import notify_publication_failed

_MODULE = "src.infra.gateways.social.publish_notifications"


def _make_session(publication=None):
    session = MagicMock()
    session.__enter__ = MagicMock(return_value=session)
    session.__exit__ = MagicMock(return_value=False)
    session.query.return_value.filter.return_value.first.return_value = publication
    return session


def _make_publication(workspace_name="Acme", org_id=None, platform="instagram", title="Post X"):
    pub = MagicMock()
    pub.id = uuid.uuid4()
    pub.platform = platform

    workspace = MagicMock()
    workspace.id = uuid.uuid4()
    workspace.name = workspace_name
    workspace.organization_id = org_id or uuid.uuid4()

    content = MagicMock()
    content.title = title
    content.workspace = workspace

    pub.content = content
    return pub


def _make_member(user_id=None):
    member = MagicMock()
    member.user_id = user_id or uuid.uuid4()
    return member


def _make_user(email="owner@example.com", name="Owner"):
    user = MagicMock()
    user.email = email
    user.name = name
    return user


class TestNotifyPublicationFailed:
    def test_sends_email_to_owner(self):
        pub = _make_publication()
        member = _make_member()
        user = _make_user(email="owner@example.com")

        session = MagicMock()
        session.__enter__ = MagicMock(return_value=session)
        session.__exit__ = MagicMock(return_value=False)
        session.query.return_value.filter.return_value.first.side_effect = [pub, user]
        session.query.return_value.filter.return_value.all.return_value = [member]

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.send_publication_failed") as mock_send:
            notify_publication_failed(pub.id, "token expirado")

        mock_send.assert_called_once_with(
            to_email="owner@example.com",
            workspace_name=pub.content.workspace.name,
            content_title=pub.content.title,
            platform=pub.platform,
            schedule_url=mock_send.call_args.kwargs["schedule_url"],
            reason="token expirado",
        )

    def test_ignores_internal_email(self):
        pub = _make_publication()
        member = _make_member()
        user = _make_user(email="system@auropost.internal")

        session = MagicMock()
        session.__enter__ = MagicMock(return_value=session)
        session.__exit__ = MagicMock(return_value=False)
        session.query.return_value.filter.return_value.first.side_effect = [pub, user]
        session.query.return_value.filter.return_value.all.return_value = [member]

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.send_publication_failed") as mock_send:
            notify_publication_failed(pub.id, "reason")

        mock_send.assert_not_called()

    def test_does_not_raise_if_publication_not_found(self):
        session = _make_session(publication=None)

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.send_publication_failed") as mock_send:
            notify_publication_failed(uuid.uuid4(), "reason")

        mock_send.assert_not_called()

    def test_does_not_raise_if_email_send_fails(self):
        pub = _make_publication()
        member = _make_member()
        user = _make_user(email="owner@example.com")

        session = MagicMock()
        session.__enter__ = MagicMock(return_value=session)
        session.__exit__ = MagicMock(return_value=False)
        session.query.return_value.filter.return_value.first.side_effect = [pub, user]
        session.query.return_value.filter.return_value.all.return_value = [member]

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.send_publication_failed", side_effect=RuntimeError("smtp down")):
            notify_publication_failed(pub.id, "reason")
