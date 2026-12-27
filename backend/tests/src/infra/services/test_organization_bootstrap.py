from unittest.mock import MagicMock

from src.application.entities.organization import Organization, OrganizationUser
from src.application.entities.user import User
from src.infra.services.organization_bootstrap import (
    bootstrap_organization_for_user,
    derive_org_name_from_email,
)


class TestDeriveOrgNameFromEmail:
    def test_simple_email(self):
        assert derive_org_name_from_email("john@example.com") == "john"

    def test_preserves_dots_and_plus(self):
        assert derive_org_name_from_email("joas.salvior+tag@example.com") == "joas.salvior+tag"


class TestBootstrapOrganizationForUser:
    def _make_user(self, email="alice@example.com"):
        return User(email=email, name="Alice")

    def test_creates_organization_and_membership_with_owner_role(self):
        org_repo = MagicMock()
        user = self._make_user(email="alice.x+y@example.com")

        org = bootstrap_organization_for_user(org_repo, user)

        assert isinstance(org, Organization)
        assert org.name == "alice.x+y"
        org_repo.save_organization.assert_called_once_with(org)
        saved_membership = org_repo.save_membership.call_args.args[0]
        assert isinstance(saved_membership, OrganizationUser)
        assert saved_membership.role == "owner"
        assert saved_membership.user_id == user.id
        assert saved_membership.organization_id == org.id

    def test_saves_organization_before_membership(self):
        org_repo = MagicMock()
        user = self._make_user()
        calls = []
        org_repo.save_organization.side_effect = lambda _org: calls.append("organization")
        org_repo.save_membership.side_effect = lambda _membership: calls.append("membership")

        bootstrap_organization_for_user(org_repo, user)

        assert calls == ["organization", "membership"]
