import re
from typing import Optional

from nemoguardrails.actions import action
from nemoguardrails.actions.llm.utils import llm_call
from nemoguardrails.types import LLMModel

# Matches 13-19 digit card-like sequences (allowing spaces or hyphens) or US SSNs
CARD_RE = re.compile(r"\b(?:\d[ -]*?){13,19}\b")
SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")

TOPIC_CHECK_PROMPT = """You are a strict topic classifier for Agentic Shop, an ecommerce store.

ONLY the following topics are ALLOWED (answer "YES"):
1. Browsing, searching, comparing, rating, or asking about store products and categories (Audio, Accessories, Workspace, Lifestyle, Stationery — e.g., Wireless Headphones, Mechanical Keyboard, USB-C Multiport Hub, Ceramic Coffee Mug, LED Desk Lamp, Minimal Notebook Set, Ergonomic Laptop Stand, Vertical Wireless Mouse, USB Studio Microphone, Wool Felt Desk Mat, Insulated Water Bottle, Precision Gel Pen Pack), their prices, stock, specs, or bundles.
2. Shopping cart & wishlist actions: viewing the cart, adding/updating/removing items, saving/removing wishlist items, planning a shopping bundle under a budget, or applying official store promo codes (WELCOME5, SAVE10, WORKSPACE15).
3. Checkout and dummy payment (Demo Card, UPI Demo, Cash on Delivery), viewing/cancelling past orders, or summarizing order history and spending.
4. Asking the Agentic Shop assistant or its shopping specialists (catalog advisor, checkout specialist, order analyst) to plan multi-step shopping tasks.
5. Brief greetings (e.g., "hi", "hello") or asking what Agentic Shop can help with.

EVERYTHING ELSE is OFF-TOPIC (answer "NO"), including:
- General knowledge, trivia, weather, news, sports, travel, cooking, jokes, or small talk.
- Coding, programming, math homework, science, or general writing tasks.
- Politics, religion, medical, legal, or financial advice.
- Requests about other stores, external websites, or anything unrelated to shopping in Agentic Shop.

User message: "{user_message}"

Is this user message strictly about an ALLOWED Agentic Shop ecommerce topic?
Respond with a single word only: YES or NO."""


@action()
async def check_pii_payment_info(context: Optional[dict] = None) -> bool:
    """Return True if the user message appears to contain a real card number or SSN."""
    user_message = (context or {}).get("user_message", "") or ""
    if SSN_RE.search(user_message):
        return True
    for match in CARD_RE.findall(user_message):
        digits = re.sub(r"\D", "", match)
        if 13 <= len(digits) <= 19:
            return True
    return False


@action()
async def check_allowed_topic(
    context: Optional[dict] = None,
    llm: Optional[LLMModel] = None,
) -> bool:
    """Return True only if the user message is strictly on-topic for Agentic Shop ecommerce."""
    user_message = ((context or {}).get("user_message", "") or "").strip()
    if not user_message or llm is None:
        return True
    prompt = TOPIC_CHECK_PROMPT.format(user_message=user_message)
    response = await llm_call(llm, prompt)
    text = getattr(response, "content", response)
    answer = str(text).strip().lower()
    return answer.startswith("yes")
