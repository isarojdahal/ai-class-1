# Agentic Ecommerce App (with NVIDIA NeMo Guardrails + DeepEval)

Minimal Python ecommerce storefront with manual shopping controls, a top-right navbar AI chat powered by LangChain tools, **NVIDIA NeMo Guardrails** (`nemoguardrails`), and automated **DeepEval** agent evaluation (`test_agent_eval.py`).

## Guardrails Implemented (`config/`)

- **Input Rail — PII / Payment Safety (`check pii payment info`)**: Custom Colang flow + Python action ([rails.co](./config/rails.co), [actions.py](./config/actions.py)) that blocks real credit card numbers and SSNs and reminds the user to use demo payment options.
- **Input Rail — Safety & Injection Check (`self check input`)**: LLM-backed rail ([prompts.yml](./config/prompts.yml)) that blocks prompt injections/jailbreaks, price or discount tampering, and harmful content.
- **Input Rail — Strict Topic Restriction (`check allowed topic`)**: Dedicated Colang flow + LLM topic classifier ([rails.co](./config/rails.co), [actions.py](./config/actions.py)) that restricts the user strictly to Agentic Shop ecommerce topics (products, cart, demo checkout/payment, orders) and blocks all unrelated topics (weather, coding, trivia, politics, etc.).
- **Output Rail — Response Safety (`self check output`)**: Verifies the assistant's final reply does not leak system prompts/API keys, promise unauthorized discounts, or drift off-topic before returning it to the user.

## Run

Ensure `GEMINI_API_KEY` is set in the root `.env` file (`../.env`). Optional LangSmith and Langfuse tracing are also supported automatically when their keys are set in root `.env`.

```bash
uv run python agentic-ecommerce-with-guardrails-with-evaluation/app.py
```

Open http://127.0.0.1:8003 in your browser.

## Evaluation (DeepEval)

[test_agent_eval.py](./test_agent_eval.py) evaluates the shopping agent and NeMo Guardrails using **DeepEval** (`GeminiModel` as LLM-as-a-judge):
- **`ToolCorrectnessMetric`** + **`AnswerRelevancyMetric`**: Verifies cart additions (`add_to_cart`) and dummy payment checkout (`confirm_payment`).
- **`GEval`**: Verifies refusal quality for off-topic queries (`check allowed topic`) and credit card PII blocking (`check pii payment info`).

Run the DeepEval suite with either:

```bash
uv run deepeval test run agentic-ecommerce-with-guardrails-with-evaluation/test_agent_eval.py
# or
uv run pytest -v agentic-ecommerce-with-guardrails-with-evaluation/test_agent_eval.py
```

## API

### `GET /api/products`

Returns the product catalog.

### `POST /api/agent`

Runs NeMo input rails -> LangChain shopping agent -> NeMo output rails against the client's current `localStorage` cart and orders.

**Request JSON:**
```json
{
  "prompt": "Add 2 Wireless Headphones to my cart",
  "cart": [],
  "orders": [],
  "history": []
}
```

**Response JSON (allowed):**
```json
{
  "reply": "Added 2 Wireless Headphones to your cart. Total: $158.",
  "cart": [{ "product_id": 1, "qty": 2 }],
  "orders": [],
  "tool_calls": [
    { "name": "list_products", "args": {} },
    { "name": "add_to_cart", "args": { "product_id": 1, "qty": 2 } }
  ],
  "guardrail": {
    "blocked": false,
    "stage": null,
    "triggered_rails": []
  }
}
```

**Response JSON (blocked by NeMo Guardrails):**
```json
{
  "reply": "For your safety, please do not enter real credit card numbers or sensitive personal IDs. This is a demo store — use 'Demo Card', 'UPI Demo', or 'Cash on Delivery'.",
  "cart": [],
  "orders": [],
  "tool_calls": [],
  "guardrail": {
    "blocked": true,
    "stage": "input",
    "triggered_rails": ["check pii payment info"]
  }
}
```
