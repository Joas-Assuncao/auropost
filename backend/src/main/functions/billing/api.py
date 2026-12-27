"""api.py — Lambda única do domínio billing.

Routes:
  POST /billing/checkout-session
  GET  /billing/plans
  GET  /billing/subscription
  POST /billing/portal-session
  POST /billing/subscription/change
  POST /billing/subscription/end-trial
  POST /billing/webhooks/stripe   (público; assinatura do provider)
"""

from __future__ import annotations

import src.application.controllers.billing.stripe_webhook_controller  # noqa: F401
import src.main.functions.billing.checkout_create  # noqa: F401
import src.main.functions.billing.plans_list  # noqa: F401
import src.main.functions.billing.portal_session_create  # noqa: F401
import src.main.functions.billing.subscription_change  # noqa: F401
import src.main.functions.billing.subscription_end_trial  # noqa: F401
import src.main.functions.billing.subscription_get  # noqa: F401
from src.application.controllers.billing.change_subscription_controller import (
    ChangeSubscriptionController,
)
from src.application.controllers.billing.create_checkout_session_controller import (
    CreateCheckoutSessionController,
)
from src.application.controllers.billing.create_portal_session_controller import (
    CreatePortalSessionController,
)
from src.application.controllers.billing.end_trial_controller import (
    EndTrialController,
)
from src.application.controllers.billing.get_subscription_controller import (
    GetSubscriptionController,
)
from src.application.controllers.billing.list_plans_controller import (
    ListPlansController,
)
from src.application.controllers.billing.stripe_webhook_controller import (
    PaymentWebhookController,
)
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter

ROUTES = [
    Route("POST", "/billing/checkout-session", CreateCheckoutSessionController),
    Route("GET", "/billing/plans", ListPlansController),
    Route("GET", "/billing/subscription", GetSubscriptionController),
    Route("POST", "/billing/portal-session", CreatePortalSessionController),
    Route("POST", "/billing/subscription/change", ChangeSubscriptionController),
    Route("POST", "/billing/subscription/end-trial", EndTrialController),
    Route("POST", "/billing/webhooks/stripe", PaymentWebhookController),
]

handler = lambda_router_adapter(ROUTES)
