"""Resend email provider adapter.

All Resend-specific SDK calls are isolated to this file.
Services must depend only on EmailProvider (base.py).
"""
from __future__ import annotations

import logging
import os

import resend

from src.infra.gateways.email.base import EmailProvider

logger = logging.getLogger(__name__)

_EMAIL_FROM = os.environ.get("EMAIL_FROM", "noreply@auropost.com")


class ResendEmailProvider(EmailProvider):
    def __init__(self) -> None:
        resend.api_key = os.environ.get("RESEND_API_KEY", "")

    def send(self, to: str, subject: str, html_body: str) -> None:
        if not resend.api_key:
            logger.warning("RESEND_API_KEY not set — skipping email to %s", to)
            return
        try:
            resend.Emails.send({
                "from": _EMAIL_FROM,
                "to": [to],
                "subject": subject,
                "html": html_body,
            })
        except Exception as exc:
            logger.warning("Resend send failed to %s: %s", to, exc)
