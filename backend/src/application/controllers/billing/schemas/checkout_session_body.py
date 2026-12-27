from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class CheckoutSessionBody(BaseModel):
    plan_lookup_key: Literal[
        "starter_monthly",
        "starter_yearly",
        "growth_monthly",
        "growth_yearly",
        "scale_monthly",
        "scale_yearly",
    ]
    success_url: str
    cancel_url: str
