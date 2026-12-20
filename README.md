# ai-class-2

## Notebooks

- `LangChain_Basics.ipynb`: Basic Gemini chat and tool-calling examples with LangChain.
- `LangChain_Agent.ipynb`: Simple LangChain agent using `create_agent` and `ChatGoogleGenerativeAI`.
- `LangChain_Pipeline_Example.ipynb`: Two-step LCEL pipeline (`summary_chain` -> `actions_chain`) that summarizes meeting notes and extracts action items.
- `LangGraph_Usecase_Example.ipynb`: Stateful LangGraph support ticket router with conditional edges (`classify_ticket` -> `handle_billing` / `handle_technical` / `handle_general`).
- `Reactive_vs_Manual.ipynb`: Side-by-side comparison of a LangChain reactive agent (`create_agent`) and manual tool calling (`bind_tools` + explicit tool execution).

## Apps

- `agentic-todoapp/`: Minimal two-tab Python todo app (Manual Mode + LangChain Agentic Prompt Mode) backed by browser `localStorage`. Run with `uv run python agentic-todoapp/app.py`.
- `agentic-ecommerce/`: Minimal Python ecommerce storefront (manual cart/quantity/dummy payment + top-right navbar AI Chat using LangChain tools) backed by browser `localStorage`. Run with `uv run python agentic-ecommerce/app.py`.
- `agentic-ecommerce-with-guardrails/`: Agentic ecommerce storefront protected by **NVIDIA NeMo Guardrails** (input PII/card blocking, prompt-injection safety, strict ecommerce-only topic restriction, and output safety rails). Run with `uv run python agentic-ecommerce-with-guardrails/app.py`.
- `agentic-ecommerce-with-guardrails-with-evaluation/`: Guardrailed ecommerce app with a **DeepEval** evaluation suite (`ToolCorrectnessMetric`, `AnswerRelevancyMetric`, `GEval`) in `test_agent_eval.py`. Run evaluations with `uv run deepeval test run agentic-ecommerce-with-guardrails-with-evaluation/test_agent_eval.py`.
- `rag-with-ragas/`: Local RAG pipeline (PyMuPDF + Ollama + FlashRank) with **RAGAS** evaluation (`Faithfulness`, `ResponseRelevancy`, `LLMContextPrecisionWithReference`, `LLMContextRecall`) in `rag-with-ragas/main.ipynb`.
- `fastapi-ai-models/`: Simple FastAPI project with `/ping` and `/models` routes and Swagger UI at `/docs`. Run with `cd fastapi-ai-models && uv run uvicorn main:app --reload`.
- `deepagent agentic ecommce (forked from agentic-ecommerce-with-guardrails-with-evaluation)/`: Ecommerce storefront powered by **LangChain Deep Agents** (`deepagents.create_deep_agent` with planning, `catalog_advisor` & `order_analyst` subagents, and ecommerce tools), **NVIDIA NeMo Guardrails**, and **DeepEval**. Run with `uv run python "deepagent agentic ecommce (forked from agentic-ecommerce-with-guardrails-with-evaluation)/app.py"`.

## Environment Setup

Add your Gemini API key to `.env`:

```env
GEMINI_API_KEY=your-gemini-api-key
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your-langsmith-api-key
LANGSMITH_PROJECT=agentic-ecommerce
LANGFUSE_SECRET_KEY=your-langfuse-secret-key
LANGFUSE_PUBLIC_KEY=your-langfuse-public-key
LANGFUSE_BASE_URL=http://localhost:3000
```
