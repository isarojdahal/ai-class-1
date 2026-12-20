"""Modular LangChain ecommerce tools bound to a per-request session state."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from langchain.tools import tool

from .catalog import (
    COUPONS,
    PRODUCTS,
    PRODUCTS_BY_ID,
    build_cart_summary,
    calculate_coupon_discount,
    list_categories,
    search_products,
)
from .repository import ShopRepository


@dataclass
class ShopSessionState:
    cart: list[dict[str, Any]] = field(default_factory=list)
    orders: list[dict[str, Any]] = field(default_factory=list)
    wishlist: list[int] = field(default_factory=list)
    active_coupon: str | None = None


def build_shop_tools(
    state: ShopSessionState,
    repository: ShopRepository | None = None,
) -> dict[str, Any]:
    """Create all ecommerce tools bound to `state`, grouped for main agent & subagents."""

    @tool
    def list_products() -> list[dict[str, Any]]:
        """List all available products in Agentic Shop with id, sku, name, price, category, rating, and stock."""
        return PRODUCTS

    @tool
    def search_catalog(
        query: str = "",
        category: str = "",
        max_price: float | None = None,
        min_price: float | None = None,
    ) -> dict[str, Any]:
        """Search and filter the product catalog by keyword, category, or price bounds."""
        matches = search_products(
            query=query or None,
            category=category or None,
            min_price=min_price,
            max_price=max_price,
            in_stock_only=True,
        )
        return {
            "count": len(matches),
            "available_categories": list_categories(),
            "products": matches,
        }

    @tool
    def get_product_details(product_id: int) -> dict[str, Any]:
        """Get full specifications, description, stock level, rating, and tags for a single product."""
        product = PRODUCTS_BY_ID.get(product_id)
        if not product:
            return {"error": f"Product {product_id} not found"}
        return product

    @tool
    def list_store_coupons() -> list[dict[str, Any]]:
        """List all official store-authorized promo codes and their minimum subtotal requirements."""
        return [c for c in COUPONS.values() if c.get("active", False)]

    @tool
    def view_cart() -> dict[str, Any]:
        """View current shopping cart items, quantities, subtotals, active coupon discount, and total price."""
        return build_cart_summary(state.cart, coupon_code=state.active_coupon)

    @tool
    def add_to_cart(product_id: int, qty: int = 1) -> dict[str, Any]:
        """Add a product to the cart or increase its quantity by qty."""
        product = PRODUCTS_BY_ID.get(product_id)
        if not product:
            return {"error": f"Product {product_id} not found"}
        if qty <= 0:
            return {"error": "qty must be positive"}
        for entry in state.cart:
            if entry["product_id"] == product_id:
                new_qty = entry["qty"] + qty
                if new_qty > product["stock"]:
                    return {"error": f"Only {product['stock']} units of {product['name']} are in stock."}
                entry["qty"] = new_qty
                return build_cart_summary(state.cart, coupon_code=state.active_coupon)
        if qty > product["stock"]:
            return {"error": f"Only {product['stock']} units of {product['name']} are in stock."}
        state.cart.append({"product_id": product_id, "qty": qty})
        return build_cart_summary(state.cart, coupon_code=state.active_coupon)

    @tool
    def update_cart_qty(product_id: int, qty: int) -> dict[str, Any]:
        """Set the exact quantity of a product in the cart. If qty <= 0, removes the item."""
        product = PRODUCTS_BY_ID.get(product_id)
        if not product:
            return {"error": f"Product {product_id} not found"}
        if qty > product["stock"]:
            return {"error": f"Only {product['stock']} units of {product['name']} are in stock."}
        for i, entry in enumerate(state.cart):
            if entry["product_id"] == product_id:
                if qty <= 0:
                    state.cart.pop(i)
                else:
                    entry["qty"] = qty
                return build_cart_summary(state.cart, coupon_code=state.active_coupon)
        if qty > 0:
            state.cart.append({"product_id": product_id, "qty": qty})
        return build_cart_summary(state.cart, coupon_code=state.active_coupon)

    @tool
    def remove_from_cart(product_id: int) -> dict[str, Any]:
        """Remove a product completely from the cart."""
        for i, entry in enumerate(state.cart):
            if entry["product_id"] == product_id:
                state.cart.pop(i)
                break
        return build_cart_summary(state.cart, coupon_code=state.active_coupon)

    @tool
    def apply_coupon(coupon_code: str) -> dict[str, Any]:
        """Validate and apply an official store-authorized promo code to the current cart."""
        summary = build_cart_summary(state.cart)
        discount, applied_code, err = calculate_coupon_discount(coupon_code, summary["subtotal"])
        if err:
            return {"error": err, "available_coupons": list(COUPONS.keys())}
        state.active_coupon = applied_code
        updated = build_cart_summary(state.cart, coupon_code=state.active_coupon)
        updated["message"] = f"Applied coupon {applied_code} (-${discount:.2f})."
        return updated

    @tool
    def clear_coupon() -> dict[str, Any]:
        """Remove any currently applied promo code from the cart."""
        state.active_coupon = None
        return build_cart_summary(state.cart, coupon_code=None)

    @tool
    def manage_wishlist(action: str, product_id: int | None = None) -> dict[str, Any]:
        """Manage saved wishlist items. action must be 'list', 'add', or 'remove'."""
        act = action.strip().lower()
        if act == "add":
            if product_id is None or product_id not in PRODUCTS_BY_ID:
                return {"error": f"Valid product_id is required to add to wishlist."}
            if product_id not in state.wishlist:
                state.wishlist.append(product_id)
        elif act == "remove":
            if product_id in state.wishlist:
                state.wishlist.remove(product_id)
        elif act != "list":
            return {"error": "action must be one of: 'list', 'add', 'remove'"}

        items = [PRODUCTS_BY_ID[pid] for pid in state.wishlist if pid in PRODUCTS_BY_ID]
        return {"count": len(items), "wishlist_ids": list(state.wishlist), "items": items}

    @tool
    def confirm_payment(
        customer_name: str = "Guest",
        payment_method: str = "Demo Card",
        coupon_code: str | None = None,
    ) -> dict[str, Any]:
        """Confirm dummy payment for all items currently in the cart, creating a paid order and clearing the cart."""
        effective_coupon = coupon_code if coupon_code is not None else state.active_coupon
        summary = build_cart_summary(state.cart, coupon_code=effective_coupon)
        if not summary["items"]:
            return {"error": "Cart is empty. Add items before confirming payment."}
        next_id = max((int(o.get("id", 0)) for o in state.orders), default=1000) + 1
        order = {
            "id": next_id,
            "customer_name": customer_name.strip() or "Guest",
            "payment_method": payment_method.strip() or "Demo Card",
            "items": summary["items"],
            "subtotal": summary["subtotal"],
            "discount": summary["discount"],
            "coupon_code": summary["coupon_code"],
            "total": summary["total"],
            "status": "Paid (Demo)",
            "created_at": datetime.now().strftime("%H:%M:%S"),
        }
        state.orders.insert(0, order)
        state.cart.clear()
        state.active_coupon = None
        if repository is not None:
            try:
                repository.save_order(order)
            except Exception:
                pass
        return order

    @tool
    def list_orders() -> list[dict[str, Any]]:
        """List past confirmed orders."""
        return state.orders

    @tool
    def get_order_status(order_id: int) -> dict[str, Any]:
        """Look up details and status for a specific order by its order_id."""
        for order in state.orders:
            if int(order.get("id", -1)) == int(order_id):
                return order
        return {"error": f"Order #{order_id} not found."}

    @tool
    def cancel_order(order_id: int) -> dict[str, Any]:
        """Cancel an existing demo order if it has not already been cancelled."""
        for order in state.orders:
            if int(order.get("id", -1)) == int(order_id):
                if order.get("status") == "Cancelled":
                    return {"message": f"Order #{order_id} is already cancelled.", "order": order}
                order["status"] = "Cancelled"
                if repository is not None:
                    try:
                        repository.update_order_status(order_id, "Cancelled")
                    except Exception:
                        pass
                return {"message": f"Order #{order_id} has been cancelled.", "order": order}
        return {"error": f"Order #{order_id} not found."}

    @tool
    def get_spending_summary() -> dict[str, Any]:
        """Summarize total spending, active order count, cancelled orders, and savings from store coupons."""
        active_orders = [o for o in state.orders if o.get("status") != "Cancelled"]
        cancelled_orders = [o for o in state.orders if o.get("status") == "Cancelled"]
        total_spent = round(sum(float(o.get("total", 0.0)) for o in active_orders), 2)
        total_saved = round(sum(float(o.get("discount", 0.0)) for o in active_orders), 2)
        return {
            "active_orders": len(active_orders),
            "cancelled_orders": len(cancelled_orders),
            "total_spent": total_spent,
            "total_coupon_savings": total_saved,
            "current_cart_total": build_cart_summary(state.cart, coupon_code=state.active_coupon)["total"],
        }

    return {
        "main": [
            list_products,
            search_catalog,
            get_product_details,
            list_store_coupons,
            view_cart,
            add_to_cart,
            update_cart_qty,
            remove_from_cart,
            apply_coupon,
            clear_coupon,
            manage_wishlist,
            confirm_payment,
            list_orders,
            get_order_status,
            cancel_order,
        ],
        "catalog_advisor": [
            list_products,
            search_catalog,
            get_product_details,
            list_store_coupons,
        ],
        "checkout_specialist": [
            view_cart,
            list_store_coupons,
            apply_coupon,
            clear_coupon,
        ],
        "order_analyst": [
            view_cart,
            list_orders,
            get_order_status,
            get_spending_summary,
        ],
    }
