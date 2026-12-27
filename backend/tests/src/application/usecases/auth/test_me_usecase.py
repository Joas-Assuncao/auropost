"""
Testes unitários para MeUseCase.
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from src.application.entities.user import User
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.usecases.auth.me_usecase import MeInput, MeUseCase


def _make_user() -> User:
    return User(
        id="uuid-123",
        email="me@example.com",
        name="Me",
        cognito_sub="sub-123",
    )


class TestMeUseCase:
    def _make_usecase(self, mock_repo: MagicMock) -> MeUseCase:
        usecase = object.__new__(MeUseCase)
        usecase.user_repository = mock_repo
        return usecase

    @pytest.mark.asyncio
    async def test_finds_user_by_db_id(self):
        mock_repo = MagicMock()
        mock_repo.find_by_id.return_value = _make_user()
        usecase = self._make_usecase(mock_repo)

        result = await usecase.execute(MeInput(account_id="uuid-123"))

        mock_repo.find_by_id.assert_called_once_with("uuid-123")
        assert result.email == "me@example.com"

    @pytest.mark.asyncio
    async def test_falls_back_to_cognito_sub_when_db_id_fails(self):
        mock_repo = MagicMock()
        mock_repo.find_by_id.side_effect = ResourceNotFound("not found")
        mock_repo.find_by_cognito_sub.return_value = _make_user()
        usecase = self._make_usecase(mock_repo)

        result = await usecase.execute(MeInput(account_id="sub-123"))

        mock_repo.find_by_cognito_sub.assert_called_once_with("sub-123")
        assert result.email == "me@example.com"

    @pytest.mark.asyncio
    async def test_raises_resource_not_found_when_user_missing(self):
        mock_repo = MagicMock()
        mock_repo.find_by_id.side_effect = ResourceNotFound("not found")
        mock_repo.find_by_cognito_sub.return_value = None
        usecase = self._make_usecase(mock_repo)

        with pytest.raises(ResourceNotFound):
            await usecase.execute(MeInput(account_id="unknown"))
