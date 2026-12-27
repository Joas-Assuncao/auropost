"""
MeController — GET /auth/me (privado).

Retorna sub, email do usuário autenticado via JWT.
A autenticação (validação do JWT) é delegada ao API Gateway authorizer.
"""

from __future__ import annotations

from src.application.contracts.controller import Controller, Response
from src.application.usecases.auth.me_usecase import MeInput, MeUseCase
from src.kernel.di.injectable import injectable
from src.shared.config.internal_admins import is_internal_admin


@injectable
class MeController(Controller):
    requires_auth = True
    body_schema = None
    params_schema = None
    query_schema = None

    def __init__(self, me_usecase: MeUseCase) -> None:
        self.me_usecase = me_usecase

    async def handle(self, body, params, query, account_id: str, _cookies=None) -> Response:
        user = await self.me_usecase.execute(
            MeInput(account_id=account_id, email=self.request.email)
        )
        return Response(
            status_code=200,
            body={
                "sub": user.cognito_sub or account_id,
                "email": user.email,
                "id": user.id,
                "is_internal_admin": is_internal_admin(user.email),
            },
        )
