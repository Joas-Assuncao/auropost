"""
Testes unitários para MeController — cobre a exposição de is_internal_admin.
"""

from __future__ import annotations

import os
from unittest.mock import AsyncMock, patch

import pytest

from src.application.contracts.controller import Request
from src.application.controllers.auth.me_controller import MeController
from src.application.entities.user import User


def _make_controller(user: User) -> MeController:
    controller = object.__new__(MeController)
    controller.me_usecase = AsyncMock()
    controller.me_usecase.execute.return_value = user
    controller.request = Request(account_id="uuid-123", email=user.email)
    return controller


class TestMeControllerInternalAdmin:
    @pytest.mark.asyncio
    async def test_returns_is_internal_admin_true_for_allowlisted_email(self):
        user = User(id="uuid-123", email="admin@example.com", name="Admin", cognito_sub="sub-123")
        controller = _make_controller(user)

        with patch.dict(os.environ, {"INTERNAL_ADMIN_EMAILS": "admin@example.com"}, clear=False):
            response = await controller.handle(body=None, params=None, query=None, account_id="uuid-123")

        assert response.body["is_internal_admin"] is True

    @pytest.mark.asyncio
    async def test_returns_is_internal_admin_false_for_regular_email(self):
        user = User(id="uuid-123", email="stranger@example.com", name="Stranger", cognito_sub="sub-123")
        controller = _make_controller(user)

        with patch.dict(os.environ, {"INTERNAL_ADMIN_EMAILS": "admin@example.com"}, clear=False):
            response = await controller.handle(body=None, params=None, query=None, account_id="uuid-123")

        assert response.body["is_internal_admin"] is False
        assert response.body["email"] == "stranger@example.com"
