"""
Testes unitários para get_user_org_ids — fallback por cognito_sub.

Padrão AAA. Mock da Session — testa comportamento, não implementação.
"""

from __future__ import annotations

import uuid
from unittest.mock import MagicMock

from src.application.services.authorization import get_user_org_ids
from src.infra.database.models.legacy.user import OrganizationUser, User


def _make_membership(org_id: uuid.UUID) -> MagicMock:
    membership = MagicMock()
    membership.organization_id = org_id
    return membership


def _make_session(query_by_model: dict[type, MagicMock]) -> MagicMock:
    session = MagicMock()
    session.query.side_effect = lambda model: query_by_model[model]
    return session


class TestGetUserOrgIds:
    def test_returns_org_ids_when_user_id_matches_directly(self):
        user_id = uuid.uuid4()
        org_id = uuid.uuid4()
        org_user_query = MagicMock()
        org_user_query.filter.return_value.all.return_value = [_make_membership(org_id)]
        session = _make_session({OrganizationUser: org_user_query})

        result = get_user_org_ids(session, user_id)

        assert result == [org_id]

    def test_falls_back_to_cognito_sub_when_direct_lookup_is_empty(self):
        cognito_sub_as_id = uuid.uuid4()
        db_user_id = uuid.uuid4()
        org_id = uuid.uuid4()

        org_user_query = MagicMock()
        org_user_query.filter.return_value.all.side_effect = [
            [],
            [_make_membership(org_id)],
        ]

        user_query = MagicMock()
        user_query.filter.return_value.one_or_none.return_value = User(
            id=db_user_id, email="user@example.com", name="User", cognito_sub=str(cognito_sub_as_id)
        )

        session = _make_session({OrganizationUser: org_user_query, User: user_query})

        result = get_user_org_ids(session, cognito_sub_as_id)

        assert result == [org_id]
        user_query.filter.assert_called_once()

    def test_returns_empty_list_when_no_user_matches_cognito_sub(self):
        unknown_id = uuid.uuid4()

        org_user_query = MagicMock()
        org_user_query.filter.return_value.all.return_value = []

        user_query = MagicMock()
        user_query.filter.return_value.one_or_none.return_value = None

        session = _make_session({OrganizationUser: org_user_query, User: user_query})

        result = get_user_org_ids(session, unknown_id)

        assert result == []
