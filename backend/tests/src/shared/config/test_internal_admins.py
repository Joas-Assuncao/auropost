import os
from unittest.mock import patch

from src.shared.config.internal_admins import is_internal_admin


class TestIsInternalAdmin:
    def test_returns_true_for_listed_email(self):
        with patch.dict(
            os.environ, {"INTERNAL_ADMIN_EMAILS": "a@example.com,b@example.com"}, clear=False
        ):
            assert is_internal_admin("a@example.com") is True

    def test_returns_false_for_unlisted_email(self):
        with patch.dict(os.environ, {"INTERNAL_ADMIN_EMAILS": "a@example.com"}, clear=False):
            assert is_internal_admin("stranger@example.com") is False

    def test_case_insensitive_and_trims_spaces(self):
        with patch.dict(
            os.environ, {"INTERNAL_ADMIN_EMAILS": " A@Example.com , b@example.com "}, clear=False
        ):
            assert is_internal_admin("a@example.com") is True
            assert is_internal_admin("A@EXAMPLE.COM") is True

    def test_empty_allowlist_denies_everyone(self):
        with patch.dict(os.environ, {"INTERNAL_ADMIN_EMAILS": ""}, clear=False):
            assert is_internal_admin("anyone@example.com") is False

    def test_missing_env_var_denies_everyone(self):
        env = {k: v for k, v in os.environ.items() if k != "INTERNAL_ADMIN_EMAILS"}
        with patch.dict(os.environ, env, clear=True):
            assert is_internal_admin("anyone@example.com") is False

    def test_none_email_returns_false(self):
        with patch.dict(os.environ, {"INTERNAL_ADMIN_EMAILS": "a@example.com"}, clear=False):
            assert is_internal_admin(None) is False
