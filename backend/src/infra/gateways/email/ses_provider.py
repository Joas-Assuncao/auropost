from __future__ import annotations

import logging
import os

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from src.infra.gateways.email.base import EmailProvider

logger = logging.getLogger(__name__)

_EMAIL_FROM = os.environ.get("EMAIL_FROM", "noreply@auropost.com")
_SES_REGION = os.environ.get("SES_REGION", "sa-east-1")


class SESEmailProvider(EmailProvider):
    def send(self, to: str, subject: str, html_body: str) -> None:
        try:
            client = boto3.client("ses", region_name=_SES_REGION)
            client.send_email(
                Source=_EMAIL_FROM,
                Destination={"ToAddresses": [to]},
                Message={
                    "Subject": {"Data": subject, "Charset": "UTF-8"},
                    "Body": {"Html": {"Data": html_body, "Charset": "UTF-8"}},
                },
            )
        except (BotoCoreError, ClientError) as exc:
            logger.warning("SES send failed to %s: %s", to, exc)
