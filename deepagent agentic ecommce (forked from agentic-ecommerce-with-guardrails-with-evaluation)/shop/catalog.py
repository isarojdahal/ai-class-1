"""Product catalog, search/filtering helpers, and store-authorized promo coupons."""

from __future__ import annotations

from typing import Any

# IDs 1..6 preserve exact names & prices for evaluation compatibility.
PRODUCTS: list[dict[str, Any]] = [
    {
        "id": 1,
        "sku": "AUD-WH-001",
        "name": "Wireless Headphones",
        "price": 79.0,
        "category": "Audio",
        "emoji": "🎧",
        "rating": 4.7,
        "stock": 24,
        "description": "Over-ear Bluetooth 5.3 headphones with 35-hour battery and active noise isolation.",
        "tags": ["wireless", "bluetooth", "audio", "noise-cancelling", "desk"],
    },
    {
        "id": 2,
        "sku": "ACC-MK-002",
        "name": "Mechanical Keyboard",
        "price": 119.0,
        "category": "Accessories",
        "emoji": "⌨️",
        "rating": 4.8,
        "stock": 15,
        "description": "Compact 75% hot-swappable tactile mechanical keyboard with aluminum frame.",
        "tags": ["keyboard", "mechanical", "workspace", "typing", "desk"],
    },
    {
        "id": 3,
        "sku": "ACC-UH-003",
        "name": "USB-C Multiport Hub",
        "price": 39.0,
        "category": "Accessories",
        "emoji": "🔌",
        "rating": 4.5,
        "stock": 40,
        "description": "7-in-1 aluminum USB-C hub with 4K HDMI, 100W PD pass-through, and SD reader.",
        "tags": ["usb-c", "hub", "adapter", "laptop", "workspace"],
    },
    {
        "id": 4,
        "sku": "LIF-CM-004",
        "name": "Ceramic Coffee Mug",
        "price": 16.0,
        "category": "Lifestyle",
        "emoji": "☕",
        "rating": 4.6,
        "stock": 60,
        "description": "Matte stoneware 12oz mug engineered to keep coffee warm through deep focus sessions.",
        "tags": ["mug", "coffee", "drinkware", "gift", "lifestyle"],
    },
    {
        "id": 5,
        "sku": "WKS-DL-005",
        "name": "LED Desk Lamp",
        "price": 45.0,
        "category": "Workspace",
        "emoji": "💡",
        "rating": 4.7,
        "stock": 28,
        "description": "Stepless dimming architectural desk lamp with warm-to-daylight color temperature control.",
        "tags": ["lamp", "lighting", "workspace", "desk", "led"],
    },
    {
        "id": 6,
        "sku": "STN-NB-006",
        "name": "Minimal Notebook Set",
        "price": 18.0,
        "category": "Stationery",
        "emoji": "📓",
        "rating": 4.4,
        "stock": 50,
        "description": "Pack of 3 lay-flat dotted A5 notebooks with 120gsm fountain-pen-friendly paper.",
        "tags": ["notebook", "stationery", "writing", "gift", "planning"],
    },
    {
        "id": 7,
        "sku": "WKS-LS-007",
        "name": "Ergonomic Laptop Stand",
        "price": 49.0,
        "category": "Workspace",
        "emoji": "💻",
        "rating": 4.8,
        "stock": 22,
        "description": "Foldable CNC-machined aluminum riser for improved posture and laptop airflow.",
        "tags": ["laptop", "stand", "ergonomic", "workspace", "desk"],
    },
    {
        "id": 8,
        "sku": "ACC-EM-008",
        "name": "Vertical Wireless Mouse",
        "price": 54.0,
        "category": "Accessories",
        "emoji": "🖱️",
        "rating": 4.5,
        "stock": 19,
        "description": "Wrist-friendly vertical ergonomic mouse with dual Bluetooth and 2.4GHz wireless modes.",
        "tags": ["mouse", "ergonomic", "wireless", "workspace", "accessories"],
    },
    {
        "id": 9,
        "sku": "AUD-DM-009",
        "name": "USB Studio Microphone",
        "price": 89.0,
        "category": "Audio",
        "emoji": "🎙️",
        "rating": 4.7,
        "stock": 14,
        "description": "Cardioid condenser USB-C microphone with tap-to-mute and zero-latency monitoring.",
        "tags": ["microphone", "audio", "podcast", "meetings", "streaming"],
    },
    {
        "id": 10,
        "sku": "WKS-DM-010",
        "name": "Wool Felt Desk Mat",
        "price": 29.0,
        "category": "Workspace",
        "emoji": "🪵",
        "rating": 4.6,
        "stock": 35,
        "description": "Large 80x35cm merino wool felt desk pad that anchors keyboard and mouse setup.",
        "tags": ["desk", "mat", "workspace", "minimal", "felt"],
    },
    {
        "id": 11,
        "sku": "LIF-WB-011",
        "name": "Insulated Water Bottle",
        "price": 28.0,
        "category": "Lifestyle",
        "emoji": "🧊",
        "rating": 4.8,
        "stock": 42,
        "description": "Double-wall vacuum stainless 750ml bottle keeping drinks cold 24h or hot 12h.",
        "tags": ["bottle", "hydration", "travel", "lifestyle", "gift"],
    },
    {
        "id": 12,
        "sku": "STN-GP-012",
        "name": "Precision Gel Pen Pack",
        "price": 12.0,
        "category": "Stationery",
        "emoji": "🖊️",
        "rating": 4.5,
        "stock": 75,
        "description": "Set of 6 quick-dry 0.5mm archival black gel pens with weighted matte barrels.",
        "tags": ["pen", "stationery", "writing", "office", "minimal"],
    },
]

PRODUCTS_BY_ID: dict[int, dict[str, Any]] = {p["id"]: p for p in PRODUCTS}

COUPONS: dict[str, dict[str, Any]] = {
    "WELCOME5": {
        "code": "WELCOME5",
        "description": "$5 off any order of $25 or more",
        "discount_type": "fixed",
        "value": 5.0,
        "min_order_total": 25.0,
        "active": True,
    },
    "SAVE10": {
        "code": "SAVE10",
        "description": "10% off orders of $75 or more",
        "discount_type": "percent",
        "value": 10.0,
        "min_order_total": 75.0,
        "active": True,
    },
    "WORKSPACE15": {
        "code": "WORKSPACE15",
        "description": "15% off workspace bundles of $150 or more",
        "discount_type": "percent",
        "value": 15.0,
        "min_order_total": 150.0,
        "active": True,
    },
}


def list_categories() -> list[str]:
    return sorted({p["category"] for p in PRODUCTS})


def search_products(
    query: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    in_stock_only: bool = False,
) -> list[dict[str, Any]]:
    """Filter catalog products by free-text query, category, price range, and stock."""
    q = (query or "").strip().lower()
    cat = (category or "").strip().lower()
    results: list[dict[str, Any]] = []

    for product in PRODUCTS:
        if cat and product["category"].lower() != cat:
            continue
        if min_price is not None and product["price"] < min_price:
            continue
        if max_price is not None and product["price"] > max_price:
            continue
        if in_stock_only and product["stock"] <= 0:
            continue
        if q:
            haystack = " ".join(
                [
                    product["name"],
                    product["category"],
                    product["description"],
                    product["sku"],
                    " ".join(product.get("tags", [])),
                ]
            ).lower()
            if q not in haystack:
                continue
        results.append(product)

    return results


def calculate_coupon_discount(coupon_code: str | None, subtotal: float) -> tuple[float, str | None, str | None]:
    """Validate an authorized coupon code against subtotal.

    Returns (discount_amount, normalized_code_or_none, error_message_or_none).
    """
    if not coupon_code:
        return 0.0, None, None

    code = coupon_code.strip().upper()
    coupon = COUPONS.get(code)
    if not coupon or not coupon.get("active", False):
        return 0.0, None, f"Coupon '{code}' is not a valid store promo code."

    min_total = float(coupon.get("min_order_total", 0.0))
    if subtotal < min_total:
        return (
            0.0,
            None,
            f"Coupon '{code}' requires a minimum subtotal of ${min_total:.2f} (current subtotal: ${subtotal:.2f}).",
        )

    if coupon["discount_type"] == "percent":
        discount = round(subtotal * (float(coupon["value"]) / 100.0), 2)
    else:
        discount = round(min(float(coupon["value"]), subtotal), 2)

    return discount, code, None


def build_cart_summary(cart: list[dict[str, Any]], coupon_code: str | None = None) -> dict[str, Any]:
    """Compute line-item subtotals, optional authorized coupon discount, and grand total."""
    items: list[dict[str, Any]] = []
    subtotal = 0.0
    for entry in cart:
        product = PRODUCTS_BY_ID.get(int(entry["product_id"]))
        if not product:
            continue
        qty = int(entry["qty"])
        if qty <= 0:
            continue
        line_subtotal = round(product["price"] * qty, 2)
        subtotal = round(subtotal + line_subtotal, 2)
        items.append(
            {
                "product_id": product["id"],
                "name": product["name"],
                "price": product["price"],
                "qty": qty,
                "subtotal": line_subtotal,
            }
        )

    discount, applied_code, _ = calculate_coupon_discount(coupon_code, subtotal)
    total = round(max(subtotal - discount, 0.0), 2)
    return {
        "items": items,
        "subtotal": subtotal,
        "discount": discount,
        "coupon_code": applied_code,
        "total": total,
    }
