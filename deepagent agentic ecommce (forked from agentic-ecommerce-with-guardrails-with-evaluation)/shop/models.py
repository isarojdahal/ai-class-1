"""Pydantic domain models for the DeepAgent Ecommerce storefront."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class Product(BaseModel):
    id: int
    sku: str
    name: str
    price: float
    category: str
    emoji: str
    rating: float = Field(ge=0.0, le=5.0)
    stock: int = Field(ge=0)
    description: str
    tags: list[str] = Field(default_factory=list)


class Coupon(BaseModel):
    code: str
    description: str
    discount_type: str  # "percent" | "fixed"
    value: float
    min_order_total: float = 0.0
    active: bool = True


class CartEntry(BaseModel):
    product_id: int
    qty: int = Field(gt=0)


class CartItemSummary(BaseModel):
    product_id: int
    name: str
    price: float
    qty: int
    subtotal: float


class CartSummary(BaseModel):
    items: list[CartItemSummary]
    subtotal: float
    discount: float = 0.0
    coupon_code: str | None = None
    total: float


class Order(BaseModel):
    id: int
    customer_name: str
    payment_method: str
    items: list[dict[str, Any]]
    subtotal: float
    discount: float = 0.0
    coupon_code: str | None = None
    total: float
    status: str
    created_at: str


class GuardrailResult(BaseModel):
    blocked: bool
    stage: str | None = None
    triggered_rails: list[str] = Field(default_factory=list)


class AgentResponse(BaseModel):
    reply: str
    cart: list[dict[str, Any]]
    orders: list[dict[str, Any]]
    wishlist: list[int] = Field(default_factory=list)
    active_coupon: str | None = None
    tool_calls: list[dict[str, Any]] = Field(default_factory=list)
    todos: list[dict[str, Any]] = Field(default_factory=list)
    agent_type: str = "deepagent"
    guardrail: GuardrailResult
