"""internal_admins.py — allowlist de e-mails com acesso a ferramentas internas.

Hoje o único uso é liberar o seletor manual de modelo de imagem (validação
visual entre providers) para os sócios da Auropost. Não é RBAC: é uma
allowlist simples por e-mail, lida da env `INTERNAL_ADMIN_EMAILS` (csv).

Lida em cada chamada (não em import-time) para permitir override em testes
via monkeypatch/setenv sem reimportar o módulo.
"""

from __future__ import annotations

import os


def is_internal_admin(email: str | None) -> bool:
    if not email:
        return False

    raw = os.environ.get("INTERNAL_ADMIN_EMAILS", "")
    allowlist = {item.strip().lower() for item in raw.split(",") if item.strip()}
    return email.strip().lower() in allowlist
