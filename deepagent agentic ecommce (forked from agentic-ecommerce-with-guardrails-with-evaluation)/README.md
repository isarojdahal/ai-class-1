# DeepAgent Ecommerce App (LangChain Deep Agents + NVIDIA NeMo Guardrails + DeepEval)

Modular, medium-sized Python ecommerce application powered by **LangChain Deep Agents** (`deepagents.create_deep_agent`), **NVIDIA NeMo Guardrails** (`nemoguardrails`), SQLite order/audit persistence, and **DeepEval** agent evaluation.

## Architecture & Project Structure

```text
deepagent agentic ecommce (forked from agentic-ecommerce-with-guardrails-with-evaluation)/
├── app.py                  # Entrypoint & compatibility facade
├── index.html              # Storefront UI (search, category filters, wishlist, coupons, right-sidebar Deep Agent chat with SSE status stream & voice input)
├── test_agent_eval.py      # DeepEval automated evaluation suite
├── config/                 # NVIDIA NeMo Guardrails configuration (Colang flows, actions, prompts)
└── shop/                   # Modular backend package
    ├── settings.py         # Centralized env, Gemini, SQLite, LangSmith & Langfuse configuration
    ├── models.py           # Pydantic domain & API response schemas
    ├── catalog.py          # 12-item catalog (SKUs, ratings, stock, tags), search/filter & promo engine
    ├── repository.py       # SQLite persistence layer for confirmed orders & agent audit logs
    ├── guardrails.py       # Lazy-initialized NeMo Guardrails input/output rail service
    ├── tools.py            # 16 LangChain ecommerce tools bound to per-request session state
    ├── deep_agent.py       # LangChain Deep Agent orchestrator with 3 specialized subagents
    └── server.py           # ThreadingHTTPServer & REST API router
```

## Deep Agent Design (`shop/deep_agent.py`)

Built on [`deepagents`](https://www.langchain.com/deep-agents) (`create_deep_agent`):
- **Planning & Context Management**: Built-in Deep Agent planning (`write_todos`) and virtual filesystem middleware for complex multi-step workflows.
- **3 Specialized Subagents (`task` tool delegation)**:
  - **`catalog_advisor`**: Searches/filters products (`search_catalog`, `list_products`, `get_product_details`, `list_store_coupons`) and designs budget-constrained bundles.
  - **`checkout_specialist`**: Audits the cart and optimizes official store-authorized promo codes (`WELCOME5`, `SAVE10`, `WORKSPACE15`).
  - **`order_analyst`**: Reviews order history, order statuses, and total spending/coupon savings (`list_orders`, `get_order_status`, `get_spending_summary`).
- **Direct Ecommerce Tools**: `list_products`, `search_catalog`, `get_product_details`, `list_store_coupons`, `view_cart`, `add_to_cart`, `update_cart_qty`, `remove_from_cart`, `apply_coupon`, `clear_coupon`, `manage_wishlist`, `confirm_payment`, `list_orders`, `get_order_status`, `cancel_order`.

## Guardrails Implemented (`config/`)

- **Input Rail — PII / Payment Safety (`check pii payment info`)**: Blocks real credit card numbers and SSNs.
- **Input Rail — Safety & Injection Check (`self check input`)**: Blocks prompt injections, jailbreaks, price tampering, and unauthorized discounts.
- **Input Rail — Strict Topic Restriction (`check allowed topic`)**: Restricts queries strictly to Agentic Shop ecommerce topics.
- **Output Rail — Response Safety (`self check output`)**: Prevents leaking internal instructions/secrets or promising unauthorized discounts.

## Run

Ensure `GEMINI_API_KEY` is set in the root `.env` file (`../.env`). Optional LangSmith and Langfuse tracing are enabled automatically when their keys are set in root `.env`.

```bash
uv run python "deepagent agentic ecommce (forked from agentic-ecommerce-with-guardrails-with-evaluation)/app.py"
```

Open http://127.0.0.1:8003 in your browser.

## Evaluation (DeepEval)

```bash
uv run deepeval test run "deepagent agentic ecommce (forked from agentic-ecommerce-with-guardrails-with-evaluation)/test_agent_eval.py"
# or
uv run pytest -v "deepagent agentic ecommce (forked from agentic-ecommerce-with-guardrails-with-evaluation)/test_agent_eval.py"
```

## REST API

- `GET /api/health` — Service health, model, Deep Agent status, and observability flags.
- `GET /api/products?q=&category=&min_price=&max_price=` — Search and filter the 12-item product catalog.
- `GET /api/coupons` — List official store-authorized promo codes (`WELCOME5`, `SAVE10`, `WORKSPACE15`).
- `GET /api/orders` — List persisted orders from SQLite (`data/shop.db`).
- `POST /api/agent` — Runs NeMo input rails -> LangChain Deep Agent -> NeMo output rails and returns a single JSON response.
- `POST /api/agent/stream` — Server-Sent Events (`text/event-stream`) endpoint streaming sanitized, user-friendly status logs (`event: status`) for every guardrail, planning, subagent delegation, and tool step, followed by a final `event: done` payload.

**`POST /api/agent` Request JSON:**
```json
{
  "prompt": "Plan a workspace bundle under $150, add it to my cart, and apply the best promo code",
  "cart": [],
  "orders": [],
  "wishlist": [],
  "active_coupon": null,
  "history": []
}
```

**`POST /api/agent` Response JSON:**
```json
{
  "reply": "Added LED Desk Lamp, Ergonomic Laptop Stand, and Wool Felt Desk Mat ($123.00) and applied SAVE10 (-$12.30). Total: $110.70.",
  "cart": [
    { "product_id": 5, "qty": 1 },
    { "product_id": 7, "qty": 1 },
    { "product_id": 10, "qty": 1 }
  ],
  "orders": [],
  "wishlist": [],
  "active_coupon": "SAVE10",
  "tool_calls": [],
  "todos": [],
  "agent_type": "deepagent",
  "guardrail": {
    "blocked": false,
    "stage": null,
    "triggered_rails": []
  }
}
```
