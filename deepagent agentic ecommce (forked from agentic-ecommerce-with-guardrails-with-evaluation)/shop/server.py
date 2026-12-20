"""HTTP server and REST API router for the DeepAgent Ecommerce storefront."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .catalog import COUPONS, PRODUCTS, list_categories, search_products
from .deep_agent import run_shop_agent, stream_shop_agent
from .repository import ShopRepository
from .settings import BASE_DIR, get_settings


class ShopHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        if path in ("/", "/index.html"):
            html = (BASE_DIR / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if path == "/api/health":
            settings = get_settings()
            self._send_json(
                200,
                {
                    "status": "ok",
                    "agent_type": "deepagent",
                    "model": settings.model_name,
                    "product_count": len(PRODUCTS),
                    "categories": list_categories(),
                    "guardrails": "nvidia-nemo-guardrails",
                    "langsmith_enabled": settings.langsmith_enabled,
                    "langfuse_enabled": settings.langfuse_enabled,
                },
            )
            return

        if path == "/api/products":
            q = params.get("q", [None])[0]
            category = params.get("category", [None])[0]
            min_price_raw = params.get("min_price", [None])[0]
            max_price_raw = params.get("max_price", [None])[0]
            try:
                min_price = float(min_price_raw) if min_price_raw else None
                max_price = float(max_price_raw) if max_price_raw else None
            except ValueError:
                self._send_json(400, {"error": "min_price and max_price must be numbers"})
                return

            filtered = search_products(
                query=q,
                category=category,
                min_price=min_price,
                max_price=max_price,
            )
            self._send_json(
                200,
                {
                    "count": len(filtered),
                    "categories": list_categories(),
                    "products": filtered,
                },
            )
            return

        if path == "/api/coupons":
            self._send_json(
                200,
                {"coupons": [c for c in COUPONS.values() if c.get("active", False)]},
            )
            return

        if path == "/api/orders":
            settings = get_settings()
            repo = ShopRepository(settings.db_path)
            self._send_json(200, {"orders": repo.list_orders()})
            return

        self._send_json(404, {"error": "Not found"})

    def _send_sse_event(self, event_name: str, payload: dict) -> None:
        chunk = f"event: {event_name}\ndata: {json.dumps(payload)}\n\n".encode("utf-8")
        self.wfile.write(chunk)
        self.wfile.flush()

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path not in ("/api/agent", "/api/agent/stream"):
            self._send_json(404, {"error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length) or b"{}")
            prompt = str(data.get("prompt", "")).strip()
            if not prompt:
                self._send_json(400, {"error": "Prompt is required"})
                return
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})
            return

        if parsed.path == "/api/agent/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "close")
            self.send_header("X-Accel-Buffering", "no")
            self.end_headers()
            self.close_connection = True
            try:
                for item in stream_shop_agent(
                    prompt=prompt,
                    cart=data.get("cart", []),
                    orders=data.get("orders", []),
                    history=data.get("history", []),
                    wishlist=data.get("wishlist", []),
                    active_coupon=data.get("active_coupon"),
                ):
                    event_name = item.get("event", "status")
                    if event_name == "done":
                        self._send_sse_event("done", item.get("data", {}))
                    else:
                        self._send_sse_event("status", {"message": item.get("message", "")})
            except BrokenPipeError:
                return
            except Exception as exc:
                try:
                    self._send_sse_event("error", {"error": str(exc)})
                except BrokenPipeError:
                    pass
            return

        try:
            result = run_shop_agent(
                prompt=prompt,
                cart=data.get("cart", []),
                orders=data.get("orders", []),
                history=data.get("history", []),
                wishlist=data.get("wishlist", []),
                active_coupon=data.get("active_coupon"),
            )
            self._send_json(200, result)
        except Exception as exc:
            self._send_json(500, {"error": str(exc)})


def run_server() -> None:
    settings = get_settings()
    ShopRepository(settings.db_path)
    server = ThreadingHTTPServer((settings.host, settings.port), ShopHandler)
    print(
        f"DeepAgent Ecommerce (LangChain Deep Agents + NeMo Guardrails) "
        f"running at http://{settings.host}:{settings.port}"
    )
    print(f"Catalog: {len(PRODUCTS)} products across {', '.join(list_categories())}")
    print(f"SQLite store: {settings.db_path}")
    print(f"NVIDIA NeMo Guardrails: enabled (config={settings.guardrails_config_dir})")
    if settings.langsmith_enabled:
        print(f"LangSmith tracing: enabled (project={settings.langsmith_project})")
    else:
        print("LangSmith tracing: disabled (set LANGSMITH_API_KEY in root .env to enable)")
    if settings.langfuse_enabled:
        print(f"Langfuse tracing: enabled (host={settings.langfuse_base_url})")
    else:
        print("Langfuse tracing: disabled (set LANGFUSE_SECRET_KEY & LANGFUSE_PUBLIC_KEY in root .env to enable)")
    server.serve_forever()
