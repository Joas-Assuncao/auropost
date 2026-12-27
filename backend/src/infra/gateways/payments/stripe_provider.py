"""Stripe implementation of PaymentProvider.

All `import stripe` calls are isolated to this file.
Services must depend only on PaymentProvider (base.py).
"""
from __future__ import annotations

import logging
import os
import time
import uuid
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import stripe as _stripe
from sqlalchemy import or_

from src.application.errors.application.coded_error import CodedError
from src.application.errors.error_code import ErrorCode
from src.application.errors.http.bad_request import BadRequest
from src.infra.database.models.legacy.billing import (
    Plan,
    Subscription,
    SubscriptionEvent,
    SubscriptionEventType,
)
from src.infra.database.session import session_scope as get_session
from src.infra.gateways.payments.base import (
    CheckoutResult,
    PaymentProvider,
    TrialSubscriptionResult,
)

logger = logging.getLogger(__name__)

_TTL_SECONDS = 60
_price_cache: dict[str, tuple[dict[str, Any], float]] = {}
_limits_cache: dict[str, tuple[dict[str, int], float]] = {}

_LIMIT_KEYS = (
    "posts_per_month",
    "emails_per_month",
    "blog_articles_per_month",
    "max_workspaces",
    "max_team_members",
    "competitors",
)


def _get_stripe() -> type[_stripe]:
    _stripe.api_key = os.environ.get("STRIPE_SECRET_KEY", "")
    _stripe.api_version = "2026-04-22.dahlia"
    return _stripe


def _to_dict(obj: Any) -> dict:
    """Convert StripeObject (no .get()) to plain dict; pass dicts/None through."""
    if obj is None:
        return {}
    to_dict_fn = getattr(obj, "to_dict", None)
    if callable(to_dict_fn):
        return to_dict_fn()
    return obj


def _resolve_price(lookup_key: str) -> dict[str, Any]:
    now = time.monotonic()
    if lookup_key in _price_cache:
        cached, cached_at = _price_cache[lookup_key]
        if now - cached_at < _TTL_SECONDS:
            return cached

    stripe = _get_stripe()
    prices = stripe.Price.list(
        lookup_keys=[lookup_key],
        active=True,
        expand=["data.product"],
        limit=1,
    )
    if not prices.data:
        raise ValueError(f"No active Stripe price found for lookup_key='{lookup_key}'")

    price = prices.data[0]
    result = {
        "price_id": price.id,
        "product": price.product,
        "unit_amount": price.unit_amount,
        "currency": price.currency,
    }
    _price_cache[lookup_key] = (result, now)
    return result


def clear_price_cache() -> None:
    _price_cache.clear()


def _invoice_subscription_id(invoice: dict) -> str | None:
    """Return the subscription id linked to an invoice, across API versions.

    Stripe moved this from invoice.subscription to
    invoice.parent.subscription_details.subscription.
    """
    parent = _to_dict(invoice.get("parent"))
    subscription_details = _to_dict(parent.get("subscription_details"))
    sub_id = subscription_details.get("subscription")
    if sub_id:
        return sub_id
    return invoice.get("subscription")


def _is_duplicate_event(session, provider_event_id: str) -> bool:
    return (
        session.query(SubscriptionEvent)
        .filter(SubscriptionEvent.data["provider_event_id"].astext == provider_event_id)
        .first()
        is not None
    )


def _dispatch_plans_for_org(session, org_id: uuid.UUID) -> None:
    """Dispatch editorial plan worker for every onboarded workspace in the org."""
    from src.infra.database.models.legacy.organization import Workspace  # noqa: PLC0415
    from src.infra.gateways.jobs.base import WorkerKey  # noqa: PLC0415
    from src.infra.gateways.jobs.factory import get_worker_dispatcher  # noqa: PLC0415

    workspaces = (
        session.query(Workspace)
        .filter(
            Workspace.organization_id == org_id,
            Workspace.deleted_at.is_(None),
            Workspace.onboarding_completed_at.isnot(None),
        )
        .all()
    )
    dispatcher = get_worker_dispatcher()
    for ws in workspaces:
        dispatcher.dispatch(WorkerKey.editorial_plan, {"workspace_id": str(ws.id)})


def _on_checkout_completed(event: dict) -> None:
    session_obj = _to_dict(event["data"]["object"])
    ext_sub_id = session_obj.get("subscription")
    if not ext_sub_id:
        return

    with get_session() as session:
        if _is_duplicate_event(session, event["id"]):
            return

        existing = (
            session.query(Subscription)
            .filter(Subscription.external_subscription_id == ext_sub_id)
            .first()
        )
        if existing:
            return

        ext_customer_id = session_obj.get("customer", "")
        metadata = session_obj.get("metadata") or {}
        org_id_str = metadata.get("organization_id") or (session_obj.get("subscription_data") or {}).get("metadata", {}).get("organization_id")
        plan_id_str = metadata.get("plan_id") or (session_obj.get("subscription_data") or {}).get("metadata", {}).get("plan_id")

        if not org_id_str or not plan_id_str:
            stripe = _get_stripe()
            sub_obj = _to_dict(stripe.Subscription.retrieve(ext_sub_id))
            sub_meta = sub_obj.get("metadata") or {}
            org_id_str = org_id_str or sub_meta.get("organization_id")
            plan_id_str = plan_id_str or sub_meta.get("plan_id")

        if not org_id_str or not plan_id_str:
            logger.error(
                "checkout.session.completed missing organization_id or plan_id in metadata for sub %s",
                ext_sub_id,
            )
            return

        stripe = _get_stripe()
        sub_obj = _to_dict(stripe.Subscription.retrieve(ext_sub_id))
        trial_end_ts = sub_obj.get("trial_end")

        # current_period_start/end moved to items.data[0] in newer Stripe API versions
        items_data = sub_obj.get("items", {})
        if isinstance(items_data, dict):
            items_list = items_data.get("data", [])
        else:
            items_list = list(items_data) if items_data else []
        first_item = _to_dict(items_list[0]) if items_list else {}

        period_start = sub_obj.get("current_period_start") or first_item.get("current_period_start")
        period_end = sub_obj.get("current_period_end") or first_item.get("current_period_end")

        if not period_start or not period_end:
            logger.error(
                "checkout.session.completed: could not resolve current_period for sub %s",
                ext_sub_id,
            )
            return

        sub = Subscription(
            organization_id=uuid.UUID(org_id_str),
            plan_id=uuid.UUID(plan_id_str),
            payment_provider="stripe",
            external_customer_id=ext_customer_id,
            external_subscription_id=ext_sub_id,
            status=sub_obj["status"],
            current_period_start=datetime.fromtimestamp(period_start, tz=UTC),
            current_period_end=datetime.fromtimestamp(period_end, tz=UTC),
            trial_end=datetime.fromtimestamp(trial_end_ts, tz=UTC) if trial_end_ts else None,
        )
        session.add(sub)
        session.flush()

        ev = SubscriptionEvent(
            subscription_id=sub.id,
            type=SubscriptionEventType.created,
            data={"provider_event_id": event["id"]},
        )
        session.add(ev)

        _dispatch_plans_for_org(session, uuid.UUID(org_id_str))


def _on_subscription_updated(event: dict) -> None:
    sub_obj = _to_dict(event["data"]["object"])
    ext_sub_id = sub_obj["id"]

    with get_session() as session:
        if _is_duplicate_event(session, event["id"]):
            return

        sub = (
            session.query(Subscription)
            .filter(Subscription.external_subscription_id == ext_sub_id)
            .first()
        )
        if not sub:
            logger.warning("subscription.updated: no local sub found for %s", ext_sub_id)
            return

        items_data = sub_obj.get("items", {})
        if isinstance(items_data, dict):
            items_list = items_data.get("data", [])
        else:
            items_list = list(items_data) if items_data else []
        first_item = _to_dict(items_list[0]) if items_list else {}

        period_start = sub_obj.get("current_period_start") or first_item.get("current_period_start")
        period_end = sub_obj.get("current_period_end") or first_item.get("current_period_end")

        sub.status = sub_obj["status"]
        if period_start:
            sub.current_period_start = datetime.fromtimestamp(period_start, tz=UTC)
        if period_end:
            sub.current_period_end = datetime.fromtimestamp(period_end, tz=UTC)

        trial_end_ts = sub_obj.get("trial_end")
        sub.trial_end = datetime.fromtimestamp(trial_end_ts, tz=UTC) if trial_end_ts else None

        # Cancelamento agendado: Stripe mantém status=active até current_period_end
        # quando o usuário cancela no portal, com cancel_at_period_end=true e
        # cancel_at apontando para o fim do período. Reativar volta ambos para
        # false/None nesse mesmo evento.
        sub.cancel_at_period_end = bool(sub_obj.get("cancel_at_period_end"))
        cancel_at_ts = sub_obj.get("cancel_at")
        sub.cancel_at = datetime.fromtimestamp(cancel_at_ts, tz=UTC) if cancel_at_ts else None

        price_obj = _to_dict(first_item.get("price") or {})
        lookup_key = price_obj.get("lookup_key")
        if not lookup_key and price_obj.get("id"):
            try:
                stripe = _get_stripe()
                fetched_price = _to_dict(stripe.Price.retrieve(price_obj["id"]))
                lookup_key = fetched_price.get("lookup_key")
            except Exception:
                logger.warning("subscription.updated: could not fetch price %s", price_obj.get("id"))
        if lookup_key:
            plan = (
                session.query(Plan)
                .filter(
                    or_(
                        Plan.lookup_key_monthly == lookup_key,
                        Plan.lookup_key_yearly == lookup_key,
                    )
                )
                .first()
            )
            if plan:
                sub.plan_id = plan.id
            else:
                logger.warning("subscription.updated: no Plan found for lookup_key=%s", lookup_key)

        ev = SubscriptionEvent(
            subscription_id=sub.id,
            type=SubscriptionEventType.updated,
            data={"provider_event_id": event["id"], "status": sub_obj["status"]},
        )
        session.add(ev)


def _on_subscription_deleted(event: dict) -> None:
    sub_obj = _to_dict(event["data"]["object"])
    ext_sub_id = sub_obj["id"]

    with get_session() as session:
        if _is_duplicate_event(session, event["id"]):
            return

        sub = (
            session.query(Subscription)
            .filter(Subscription.external_subscription_id == ext_sub_id)
            .first()
        )
        if not sub:
            return

        sub.status = "canceled"
        ev = SubscriptionEvent(
            subscription_id=sub.id,
            type=SubscriptionEventType.canceled,
            data={"provider_event_id": event["id"]},
        )
        session.add(ev)


def _on_trial_will_end(event: dict) -> None:
    sub_obj = _to_dict(event["data"]["object"])
    ext_sub_id = sub_obj["id"]

    with get_session() as session:
        if _is_duplicate_event(session, event["id"]):
            return

        sub = (
            session.query(Subscription)
            .filter(Subscription.external_subscription_id == ext_sub_id)
            .first()
        )
        if not sub:
            return

        ev = SubscriptionEvent(
            subscription_id=sub.id,
            type=SubscriptionEventType.trial_ended,
            data={"provider_event_id": event["id"]},
        )
        session.add(ev)


def _on_invoice_paid(event: dict) -> None:
    invoice = _to_dict(event["data"]["object"])
    ext_sub_id = _invoice_subscription_id(invoice)
    if not ext_sub_id:
        return

    with get_session() as session:
        if _is_duplicate_event(session, event["id"]):
            return

        sub = (
            session.query(Subscription)
            .filter(Subscription.external_subscription_id == ext_sub_id)
            .first()
        )
        if not sub:
            return

        ev = SubscriptionEvent(
            subscription_id=sub.id,
            type=SubscriptionEventType.payment_succeeded,
            data={"provider_event_id": event["id"], "invoice_id": invoice["id"]},
        )
        session.add(ev)

        # Dispatch new editorial plan on subscription renewal cycle
        if invoice.get("billing_reason") == "subscription_cycle":
            _dispatch_plans_for_org(session, sub.organization_id)


def _on_invoice_payment_failed(event: dict) -> None:
    invoice = _to_dict(event["data"]["object"])
    ext_sub_id = _invoice_subscription_id(invoice)
    if not ext_sub_id:
        return

    with get_session() as session:
        if _is_duplicate_event(session, event["id"]):
            return

        sub = (
            session.query(Subscription)
            .filter(Subscription.external_subscription_id == ext_sub_id)
            .first()
        )
        if not sub:
            return

        ev = SubscriptionEvent(
            subscription_id=sub.id,
            type=SubscriptionEventType.payment_failed,
            data={"provider_event_id": event["id"], "invoice_id": invoice["id"]},
        )
        session.add(ev)


def _on_price_updated(event: dict) -> None:
    price = _to_dict(event["data"]["object"])
    lookup_key = price.get("lookup_key")
    if not lookup_key:
        logger.warning("price.updated for '%s' has no lookup_key, skipping sync", price.get("id"))
        return

    with get_session() as session:
        plan = (
            session.query(Plan)
            .filter(
                or_(
                    Plan.lookup_key_monthly == lookup_key,
                    Plan.lookup_key_yearly == lookup_key,
                )
            )
            .first()
        )
        if not plan:
            return
        unit_amount = price.get("unit_amount")
        if unit_amount is None:
            return
        if plan.lookup_key_monthly == lookup_key:
            plan.price_monthly = Decimal(unit_amount) / 100
        elif plan.lookup_key_yearly == lookup_key:
            plan.price_yearly = Decimal(unit_amount) / 100

    clear_price_cache()


def _on_product_updated(event: dict) -> None:
    stripe = _get_stripe()
    product = _to_dict(event["data"]["object"])
    try:
        prices = stripe.Price.list(product=product["id"], active=True, limit=10)
    except _stripe.InvalidRequestError:
        logger.warning("product.updated for '%s': product not found on Stripe, skipping sync", product.get("id"))
        return
    lookup_keys = {_to_dict(p).get("lookup_key") for p in prices.data}
    lookup_keys.discard(None)
    if not lookup_keys:
        return

    with get_session() as session:
        plan = (
            session.query(Plan)
            .filter(
                or_(
                    Plan.lookup_key_monthly.in_(lookup_keys),
                    Plan.lookup_key_yearly.in_(lookup_keys),
                )
            )
            .first()
        )
        if not plan:
            return
        plan.name = product.get("name") or plan.name

    clear_price_cache()


_WEBHOOK_HANDLERS = {
    "checkout.session.completed": _on_checkout_completed,
    "customer.subscription.updated": _on_subscription_updated,
    "customer.subscription.deleted": _on_subscription_deleted,
    "customer.subscription.trial_will_end": _on_trial_will_end,
    "invoice.paid": _on_invoice_paid,
    "invoice.payment_failed": _on_invoice_payment_failed,
    "product.updated": _on_product_updated,
    "price.updated": _on_price_updated,
    "price.created": _on_price_updated,
}


class StripePaymentProvider(PaymentProvider):
    def create_customer(self, email: str, metadata: dict) -> str:
        stripe = _get_stripe()
        customer = stripe.Customer.create(email=email, metadata=metadata)
        return customer.id

    def customer_exists(self, customer_id: str) -> bool:
        stripe = _get_stripe()
        try:
            customer = stripe.Customer.retrieve(customer_id)
        except _stripe.InvalidRequestError:
            return False
        return not _to_dict(customer).get("deleted", False)

    def create_checkout_session(
        self,
        customer_id: str,
        lookup_key: str,
        trial_days: int,
        metadata: dict,
        success_url: str,
        cancel_url: str,
    ) -> CheckoutResult:
        stripe = _get_stripe()
        price_id = _resolve_price(lookup_key)["price_id"]
        session = stripe.checkout.Session.create(
            mode="subscription",
            customer=customer_id,
            line_items=[{"price": price_id, "quantity": 1}],
            subscription_data={
                "trial_period_days": trial_days,
                "metadata": metadata,
            },
            success_url=success_url + ("&session_id={CHECKOUT_SESSION_ID}" if "?" in success_url else "?session_id={CHECKOUT_SESSION_ID}"),
            cancel_url=cancel_url,
            locale="pt-BR",
            allow_promotion_codes=True,
        )
        return CheckoutResult(checkout_url=session.url, session_id=session.id)

    def create_trial_subscription(
        self,
        customer_id: str,
        lookup_key: str,
        trial_days: int,
        metadata: dict,
    ) -> TrialSubscriptionResult:
        stripe = _get_stripe()
        price_id = _resolve_price(lookup_key)["price_id"]
        sub = _to_dict(
            stripe.Subscription.create(
                customer=customer_id,
                items=[{"price": price_id, "quantity": 1}],
                trial_period_days=trial_days,
                trial_settings={"end_behavior": {"missing_payment_method": "pause"}},
                metadata=metadata,
            )
        )

        items_data = sub.get("items", {})
        items_list = items_data.get("data", []) if isinstance(items_data, dict) else list(items_data or [])
        first_item = _to_dict(items_list[0]) if items_list else {}
        period_start = sub.get("current_period_start") or first_item.get("current_period_start")
        period_end = sub.get("current_period_end") or first_item.get("current_period_end")
        trial_end = sub.get("trial_end")

        return TrialSubscriptionResult(
            external_subscription_id=sub["id"],
            status=sub["status"],
            trial_end=datetime.fromtimestamp(trial_end, tz=UTC),
            current_period_start=datetime.fromtimestamp(period_start, tz=UTC),
            current_period_end=datetime.fromtimestamp(period_end, tz=UTC),
        )

    def create_portal_session(self, customer_id: str, return_url: str) -> str:
        stripe = _get_stripe()
        portal = stripe.billing_portal.Session.create(customer=customer_id, return_url=return_url)
        return portal.url

    def change_subscription(self, external_subscription_id: str, new_lookup_key: str) -> None:
        stripe = _get_stripe()
        new_price_id = _resolve_price(new_lookup_key)["price_id"]
        stripe_sub = stripe.Subscription.retrieve(external_subscription_id)
        current_item_id = stripe_sub["items"]["data"][0]["id"]
        stripe.Subscription.modify(
            external_subscription_id,
            items=[{"id": current_item_id, "price": new_price_id}],
            proration_behavior="create_prorations",
        )

    def end_trial(self, external_subscription_id: str) -> None:
        stripe = _get_stripe()
        try:
            stripe.Subscription.modify(external_subscription_id, trial_end="now")
        except _stripe.CardError as exc:
            raise CodedError(
                402, ErrorCode.PAYMENT_FAILED, f"Payment failed ending trial: {exc}"
            ) from exc
        except _stripe.InvalidRequestError as exc:
            raise BadRequest(f"Invalid Stripe request: {exc}") from exc

    def process_webhook(self, payload: bytes, signature: str) -> None:
        webhook_secret = os.environ.get("STRIPE_WEBHOOK_SECRET", "")
        try:
            event = _stripe.Webhook.construct_event(payload, signature, webhook_secret)
        except _stripe.SignatureVerificationError as exc:
            raise BadRequest(f"Invalid Stripe signature: {exc}") from exc
        except ValueError as exc:
            raise BadRequest(f"Invalid payload: {exc}") from exc

        handler = _WEBHOOK_HANDLERS.get(event["type"])
        if handler:
            handler(event)
        else:
            logger.debug("Unhandled Stripe event type: %s", event["type"])

    def get_plan_limits(self, lookup_key: str) -> dict[str, int]:
        now = time.monotonic()
        if lookup_key in _limits_cache:
            limits, cached_at = _limits_cache[lookup_key]
            if now - cached_at < _TTL_SECONDS:
                return limits

        product = _resolve_price(lookup_key)["product"]
        metadata = _to_dict(getattr(product, "metadata", None) or {})
        limits: dict[str, int] = {}
        for key in _LIMIT_KEYS:
            raw = metadata.get(key)
            if raw is None:
                logger.warning(
                    "Stripe Product '%s' missing metadata key '%s', defaulting to 0",
                    product.id,
                    key,
                )
                limits[key] = 0
            else:
                try:
                    limits[key] = int(raw)
                except (ValueError, TypeError):
                    logger.warning(
                        "Stripe Product '%s' metadata key '%s' is not an int ('%s'), defaulting to 0",
                        product.id,
                        key,
                        raw,
                    )
                    limits[key] = 0

        _limits_cache[lookup_key] = (limits, now)
        return limits

    def get_price_amount(self, lookup_key: str) -> float:
        info = _resolve_price(lookup_key)
        return (info["unit_amount"] or 0) / 100

    def get_product_name(self, lookup_key: str) -> str:
        info = _resolve_price(lookup_key)
        return _to_dict(info["product"]).get("name", "")
