"""Entrypoint and compatibility facade for the DeepAgent Ecommerce application."""

from __future__ import annotations

from typing import Any

from shop.catalog import COUPONS, PRODUCTS, PRODUCTS_BY_ID, build_cart_summary
from shop.deep_agent import run_shop_agent as _run_shop_agent
from shop.guardrails import get_guardrails_service
from shop.server import ShopHandler, run_server
from shop.settings import BASE_DIR, GUARDRAILS_CONFIG_DIR, ROOT_DIR, get_settings

_settings = get_settings()

API_KEY = _settings.api_key
MODEL_NAME = _settings.model_name
LANGSMITH_ENABLED = _settings.langsmith_enabled
LANGFUSE_ENABLED = _settings.langfuse_enabled


def run_shop_agent(
    prompt: str,
    cart: list[dict[str, Any]],
    orders: list[dict[str, Any]],
    history: list[dict[str, Any]],
    wishlist: list[int] | None = None,
    active_coupon: str | None = None,
) -> dict[str, Any]:
    """Run the guarded LangChain Deep Agent while respecting module-level LANGFUSE_ENABLED."""
    return _run_shop_agent(
        prompt=prompt,
        cart=cart,
        orders=orders,
        history=history,
        wishlist=wishlist,
        active_coupon=active_coupon,
        langfuse_enabled=LANGFUSE_ENABLED,
    )


__all__ = [
    "API_KEY",
    "BASE_DIR",
    "COUPONS",
    "GUARDRAILS_CONFIG_DIR",
    "LANGFUSE_ENABLED",
    "LANGSMITH_ENABLED",
    "MODEL_NAME",
    "PRODUCTS",
    "PRODUCTS_BY_ID",
    "ROOT_DIR",
    "ShopHandler",
    "build_cart_summary",
    "get_guardrails_service",
    "run_server",
    "run_shop_agent",
]


if __name__ == "__main__":
    run_server()
