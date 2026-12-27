from __future__ import annotations

from src.main.utils.cookies import build_auth_cookies, clear_auth_cookies


class TestBuildAuthCookies:
    def test_id_token_uses_root_path_with_max_age(self):
        cookies = build_auth_cookies("id-x", "ref-x", secure=True, samesite="None")
        assert cookies[0].startswith("id_token=id-x;")
        assert "Path=/;" in cookies[0]
        assert "Max-Age=3600" in cookies[0]
        assert "HttpOnly" in cookies[0]
        assert "SameSite=None" in cookies[0]
        assert "Secure" in cookies[0]

    def test_refresh_token_uses_auth_path_with_long_max_age(self):
        cookies = build_auth_cookies("id-x", "ref-x", secure=True, samesite="None")
        assert cookies[1].startswith("refresh_token=ref-x;")
        assert "Path=/auth;" in cookies[1]
        assert "Max-Age=2592000" in cookies[1]

    def test_omits_secure_when_secure_false(self):
        cookies = build_auth_cookies("a", "b", secure=False, samesite="Lax")
        assert "Secure" not in cookies[0]
        assert "Secure" not in cookies[1]
        assert "SameSite=Lax" in cookies[0]


class TestClearAuthCookies:
    def test_clear_uses_max_age_zero(self):
        cookies = clear_auth_cookies()
        assert "Max-Age=0" in cookies[0]
        assert "Max-Age=0" in cookies[1]
        assert "Path=/;" in cookies[0]
        assert "Path=/auth;" in cookies[1]
