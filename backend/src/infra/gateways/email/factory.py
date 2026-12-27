from __future__ import annotations

import os

from src.infra.gateways.email.base import EmailProvider

_provider: EmailProvider | None = None


def get_email_provider() -> EmailProvider:
    global _provider
    if _provider is None:
        name = os.environ.get("EMAIL_PROVIDER", "resend").lower()
        if name == "ses":
            from src.infra.gateways.email.ses_provider import SESEmailProvider
            _provider = SESEmailProvider()
        else:
            from src.infra.gateways.email.resend_provider import ResendEmailProvider
            _provider = ResendEmailProvider()
    return _provider
