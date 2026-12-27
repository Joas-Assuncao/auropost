from unittest.mock import MagicMock, patch


class TestEmailFactory:
    def test_returns_resend_provider_by_default(self, monkeypatch):
        monkeypatch.setenv("EMAIL_PROVIDER", "resend")
        import src.infra.gateways.email.factory as factory_module
        factory_module._provider = None  # reset singleton

        with patch("src.infra.gateways.email.resend_provider.ResendEmailProvider") as MockResend:
            MockResend.return_value = MagicMock()
            provider = factory_module.get_email_provider()

        assert provider is not None

    def test_returns_ses_provider_when_configured(self, monkeypatch):
        monkeypatch.setenv("EMAIL_PROVIDER", "ses")
        import src.infra.gateways.email.factory as factory_module
        factory_module._provider = None

        with patch("src.infra.gateways.email.ses_provider.SESEmailProvider") as MockSES:
            MockSES.return_value = MagicMock()
            provider = factory_module.get_email_provider()

        assert provider is not None


class TestSendPlanReady:
    def test_calls_provider_send(self):
        mock_provider = MagicMock()

        with patch("src.infra.gateways.email.sender.get_email_provider", return_value=mock_provider):
            from src.infra.gateways.email.sender import send_plan_ready
            send_plan_ready("user@example.com", "Minha Marca", "https://app.auropost.com/planning/123")

        mock_provider.send.assert_called_once()
        call_kwargs = mock_provider.send.call_args
        to = call_kwargs[0][0] if call_kwargs[0] else call_kwargs[1]["to"]
        assert to == "user@example.com"
