"""Wiring das Lambdas consolidadas por domínio (chore-056 / refactor-052).

Garante que cada handler de domínio expõe exatamente as rotas Clean Arch
esperadas, inclui todos os routers legacy (enquanto houver) e despacha
corretamente. Domínios 100% migrados apontam para `src.main.functions.<d>.api`.
"""
from __future__ import annotations

import importlib
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

DOMAINS = {
    "src.main.functions.auth.public_api": {
        "clean": {
            ("POST", "/auth/login", "LoginController"),
            ("GET", "/auth/google", "GoogleAuthController"),
            ("POST", "/auth/logout", "LogoutController"),
            ("POST", "/auth/refresh", "RefreshController"),
        },
        "legacy": set(),
    },
    "src.main.functions.auth.account_api": {
        "clean": {
            ("POST", "/auth/register", "RegisterController"),
            ("GET", "/auth/me", "MeController"),
            ("GET", "/auth/google/callback", "GoogleCallbackController"),
        },
        "legacy": set(),
    },
    "src.main.functions.approval.api": {
        "clean": {
            ("POST", "/schedules/{schedule_id}/approvers", "AssignApproversController"),
            ("GET", "/schedules/{schedule_id}/approvers", "ListApproversController"),
            ("GET", "/schedules/{schedule_id}/events", "GetApprovalHistoryController"),
            ("POST", "/schedules/{schedule_id}/external-links", "CreateExternalLinkController"),
            ("DELETE", "/schedules/{schedule_id}/external-links/{link_id}", "RevokeExternalLinkController"),
            ("GET", "/external/approval/{token}", "ViewExternalLinkController"),
            ("POST", "/external/approval/{token}/decide", "DecideExternalLinkController"),
        },
        "legacy": set(),
    },
    "src.main.functions.organization.api": {
        "clean": {
            ("GET", "/organizations/me", "GetOrganizationController"),
            ("GET", "/organizations/{org_id}/members", "ListMembersController"),
            ("POST", "/organizations/{org_id}/invites", "SendInviteController"),
            ("GET", "/organizations/{org_id}/invites", "ListInvitesController"),
            ("DELETE", "/organizations/{org_id}/invites/{invite_id}", "RevokeInviteController"),
            ("GET", "/invites/{token}", "PreviewInviteController"),
            ("POST", "/invites/{token}/accept", "AcceptInviteController"),
        },
        "legacy": set(),
    },
    "src.main.functions.billing.api": {
        "clean": {
            ("POST", "/billing/checkout-session", "CreateCheckoutSessionController"),
            ("GET", "/billing/plans", "ListPlansController"),
            ("GET", "/billing/subscription", "GetSubscriptionController"),
            ("POST", "/billing/portal-session", "CreatePortalSessionController"),
            ("POST", "/billing/subscription/change", "ChangeSubscriptionController"),
            ("POST", "/billing/subscription/end-trial", "EndTrialController"),
            ("POST", "/billing/webhooks/stripe", "PaymentWebhookController"),
        },
        "legacy": set(),
    },
    "src.main.functions.workspace.api": {
        "clean": {
            ("GET", "/workspaces", "ListWorkspacesController"),
            ("POST", "/workspaces", "CreateWorkspaceController"),
            ("GET", "/workspaces/{workspaceId}", "GetWorkspaceController"),
            ("PATCH", "/workspaces/{workspaceId}", "UpdateWorkspaceController"),
            ("GET", "/workspaces/{workspace_id}/performance", "GetPerformanceOverviewController"),
        },
        "legacy": set(),
    },
    "src.main.functions.social.api": {
        "clean": {
            ("GET", "/workspaces/{workspace_id}/integrations", "ListSocialAccountsController"),
            ("GET", "/workspaces/{workspace_id}/integrations/{platform}/connect", "SocialConnectStartController"),
            ("GET", "/integrations/oauth/{platform}/callback", "SocialConnectCallbackController"),
            ("DELETE", "/workspaces/{workspace_id}/integrations/{platform}", "SocialAccountDisconnectController"),
        },
        "legacy": set(),
    },
    "src.main.functions.user.api": {
        "clean": {
            ("GET", "/user/data-export", "ExportUserDataController"),
            ("DELETE", "/user/data", "DeleteUserDataController"),
        },
        "legacy": set(),
    },
    "src.main.functions.idea.api": {
        "clean": {
            ("GET", "/ideas", "ListIdeasController"),
            ("POST", "/ideas", "CreateIdeaController"),
            ("GET", "/ideas/{idea_id}", "GetIdeaController"),
            ("PATCH", "/ideas/{idea_id}", "UpdateIdeaController"),
            ("PATCH", "/ideas/{idea_id}/status", "UpdateIdeaStatusController"),
            ("DELETE", "/ideas/{idea_id}", "DeleteIdeaController"),
            ("POST", "/ideas/{idea_id}/reference-files/presigned-url", "CreateReferenceUploadUrlController"),
        },
        "legacy": set(),
    },
    "src.main.functions.schedule.api": {
        "clean": {
            ("GET", "/workspaces/{workspace_id}/calendar", "ListCalendarController"),
            ("POST", "/workspaces/{workspace_id}/schedules", "CreateScheduleController"),
            ("GET", "/workspaces/{workspace_id}/schedules", "ListSchedulesController"),
            ("GET", "/schedules/{schedule_id}", "GetScheduleController"),
            ("PATCH", "/schedules/{schedule_id}", "UpdateScheduleController"),
            ("POST", "/schedules/{schedule_id}/approve", "ApproveScheduleController"),
            ("POST", "/schedules/{schedule_id}/reject", "RejectScheduleController"),
            ("DELETE", "/schedules/{schedule_id}", "CancelScheduleController"),
            ("POST", "/schedules/{schedule_id}/reactivate", "ReactivateScheduleController"),
        },
        "legacy": set(),
    },
    "src.main.functions.content.api": {
        "clean": {
            ("POST", "/content/generate", "GenerateContentController"),
            ("GET", "/content/image-models", "ListImageModelsController"),
            ("GET", "/content/{content_id}", "GetContentController"),
            ("GET", "/workspaces/{workspace_id}/contents", "ListContentsController"),
            ("PATCH", "/content/{content_id}/ready", "MarkContentReadyController"),
            ("POST", "/content-images/{content_image_id}/variants", "CreateImageVariantController"),
            ("PATCH", "/content/{content_id}", "UpdateContentController"),
            ("DELETE", "/content/{content_id}", "DeleteContentController"),
            ("PATCH", "/content/{content_id}/images", "UpdateImagesController"),
            ("POST", "/content/{content_id}/images/regenerate", "RegenerateImagesController"),
            ("POST", "/content/{content_id}/images/retry", "RetryImagesController"),
            ("GET", "/content/{content_id}/export", "ExportContentController"),
        },
        "legacy": set(),
    },
    "src.main.functions.onboarding.api": {
        "clean": {
            ("GET", "/onboarding/status", "OnboardingStatusController"),
            ("PUT", "/onboarding/step/1", "SaveStep1Controller"),
            ("POST", "/media/logo-upload-url", "LogoUploadUrlController"),
            ("GET", "/onboarding/step/2", "GetStep2Controller"),
            ("PUT", "/onboarding/step/2", "SaveStep2Controller"),
            ("GET", "/onboarding/step/3/personas", "ListPersonasController"),
            ("POST", "/onboarding/step/3/personas", "CreatePersonaController"),
            ("PUT", "/onboarding/step/3/personas/{persona_id}", "UpdatePersonaController"),
            ("DELETE", "/onboarding/step/3/personas/{persona_id}", "DeletePersonaController"),
            ("PUT", "/onboarding/step/3", "AdvanceStep3Controller"),
            ("GET", "/onboarding/step/4/channels", "GetChannelsController"),
            ("DELETE", "/onboarding/step/4/channels/{platform}", "DisconnectChannelController"),
            ("PUT", "/onboarding/step/4", "AdvanceStep4Controller"),
            ("GET", "/social/{platform}/connect", "OnboardingSocialConnectController"),
            ("GET", "/social/{platform}/callback", "SocialConnectCallbackController"),
            ("POST", "/onboarding/step/5/generate", "GenerateDemoController"),
            ("GET", "/onboarding/step/5/status", "Step5StatusController"),
            ("GET", "/onboarding/step/5/content", "DemoContentController"),
            ("PUT", "/onboarding/step/5/content/{content_id}/approve", "ApproveDemoContentController"),
            ("POST", "/onboarding/step/5/content/{content_id}/regenerate", "RegenerateDemoContentController"),
            ("PUT", "/onboarding/step/5/complete", "CompleteOnboardingController"),
        },
        "legacy": set(),
    },
    "src.main.functions.media.api": {
        "clean": {
            ("POST", "/media/anchor-upload-url", "AnchorUploadUrlController"),
            ("POST", "/media/anchor-confirm", "AnchorConfirmController"),
            ("DELETE", "/media/anchor", "AnchorDeleteController"),
        },
        "legacy": set(),
    },
    "src.main.functions.editorial.api": {
        "clean": {
            ("GET", "/workspaces/{workspace_id}/editorial-plans", "ListPlansController"),
            ("GET", "/workspaces/{workspace_id}/editorial-plans/unseen", "UnseenPlanController"),
            ("GET", "/editorial-plans/{plan_id}", "GetPlanController"),
            ("POST", "/editorial-plans/{plan_id}/mark-seen", "MarkSeenController"),
            ("POST", "/editorial-plan-items/{item_id}/approve", "ApproveItemController"),
            ("POST", "/editorial-plan-items/{item_id}/reject", "RejectItemController"),
            ("POST", "/editorial-plans/{plan_id}/replan", "ReplanPlanController"),
        },
        "legacy": set(),
    },
}


def _event(method: str, path: str) -> dict:
    return {
        "version": "2.0",
        "routeKey": f"{method} {path}",
        "rawPath": path,
        "rawQueryString": "",
        "headers": {"host": "localhost"},
        "requestContext": {
            "http": {"method": method, "path": path, "sourceIp": "127.0.0.1"},
            "stage": "$default",
        },
        "body": None,
        "isBase64Encoded": False,
        "pathParameters": None,
        "queryStringParameters": None,
    }


def _legacy_routes(app) -> set[tuple[str, str]]:
    # starlette >= 1.x registra routers incluídos como `_IncludedRouter` (lazy), não achata
    found: set[tuple[str, str]] = set()
    for route in app.routes:
        nested = getattr(route, "original_router", None)
        if nested is not None:
            found |= _legacy_routes(nested)
            continue
        for method in getattr(route, "methods", None) or set():
            if method not in {"HEAD", "OPTIONS"}:
                found.add((method, route.path))
    return found


@pytest.mark.parametrize("module_name", sorted(DOMAINS))
class TestDomainApiWiring:
    def test_clean_arch_routes_match_expected_table(self, module_name):
        module = importlib.import_module(module_name)

        routes = {(r.method, r.path, r.controller.__name__) for r in getattr(module, "ROUTES", [])}

        assert routes == DOMAINS[module_name]["clean"]

    def test_legacy_routers_are_all_included(self, module_name):
        module = importlib.import_module(module_name)
        if not DOMAINS[module_name]["legacy"]:
            assert not hasattr(module, "app")
            return

        assert DOMAINS[module_name]["legacy"] <= _legacy_routes(module.app)

    def test_unknown_route_returns_404(self, module_name):
        module = importlib.import_module(module_name)

        result = module.handler(_event("PUT", "/definitely/not/a/route"), None)

        assert result["statusCode"] == 404

    def test_clean_arch_route_dispatches_to_controller(self, module_name):
        module = importlib.import_module(module_name)
        if not DOMAINS[module_name]["clean"]:
            pytest.skip("domínio sem rotas Clean Arch")
        route = module.ROUTES[0]
        concrete_path = route.path.replace("{", "").replace("}", "")

        with patch(
            "src.main.adapters.lambda_router_adapter.handle_http_event",
            return_value={"statusCode": 200, "body": ""},
        ) as handle:
            result = module.handler(_event(route.method, concrete_path), None)

        assert result["statusCode"] == 200
        assert handle.call_args.args[1] is route.controller
