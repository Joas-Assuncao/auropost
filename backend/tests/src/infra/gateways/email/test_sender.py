from __future__ import annotations

from unittest.mock import MagicMock, patch

from src.infra.gateways.email.sender import send_plan_ready

_MODULE = "src.infra.gateways.email.sender"


class TestSendPlanReady:
    def test_trial_email_mentions_14_days_and_content_count(self):
        # Arrange
        mock_provider = MagicMock()

        # Act
        with patch(f"{_MODULE}.get_email_provider", return_value=mock_provider):
            send_plan_ready(
                to_email="owner@acme.com",
                workspace_name="Acme",
                plan_url="https://app.auropost.com/workspaces/ws-1/planning",
                is_trial=True,
                planned_count=6,
            )

        # Assert
        _, _, html = mock_provider.send.call_args[0]
        assert "14 dias" in html
        assert "6 conteúdos" in html
        assert "https://app.auropost.com/workspaces/ws-1/planning" in html
        assert "Como funciona o planejamento editorial" in html

    def test_paid_email_mentions_30_days_without_trial_wording(self):
        # Arrange
        mock_provider = MagicMock()

        # Act
        with patch(f"{_MODULE}.get_email_provider", return_value=mock_provider):
            send_plan_ready(
                to_email="owner@acme.com",
                workspace_name="Acme",
                plan_url="https://app.auropost.com/workspaces/ws-1/planning",
                is_trial=False,
                planned_count=20,
            )

        # Assert
        _, _, html = mock_provider.send.call_args[0]
        assert "30 dias" in html
        assert "trial" not in html.lower()

    def test_defaults_to_paid_wording_when_is_trial_not_provided(self):
        # Arrange
        mock_provider = MagicMock()

        # Act
        with patch(f"{_MODULE}.get_email_provider", return_value=mock_provider):
            send_plan_ready(
                to_email="owner@acme.com",
                workspace_name="Acme",
                plan_url="https://app.auropost.com/workspaces/ws-1/planning",
            )

        # Assert
        _, _, html = mock_provider.send.call_args[0]
        assert "30 dias" in html
