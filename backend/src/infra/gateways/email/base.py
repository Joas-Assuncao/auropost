"""Abstract interface for email providers.

To add a new provider:
  1. Implement EmailProvider in shared/email/<provider>_provider.py
  2. Register it in shared/email/factory.py
  3. Set EMAIL_PROVIDER=<name> in env
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class EmailProvider(ABC):
    @abstractmethod
    def send(self, to: str, subject: str, html_body: str) -> None:
        """Send an HTML email. Must not raise on transient errors — log instead."""
