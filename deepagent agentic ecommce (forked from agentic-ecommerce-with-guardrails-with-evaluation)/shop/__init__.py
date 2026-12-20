"""Modular DeepAgent Ecommerce package (LangChain Deep Agents + NVIDIA NeMo Guardrails)."""

from .catalog import COUPONS, PRODUCTS, PRODUCTS_BY_ID
from .deep_agent import run_shop_agent, stream_shop_agent
from .settings import Settings, get_settings

__all__ = [
    "COUPONS",
    "PRODUCTS",
    "PRODUCTS_BY_ID",
    "Settings",
    "get_settings",
    "run_shop_agent",
    "stream_shop_agent",
]
