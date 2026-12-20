"""SQLite persistence layer for orders and agent audit events."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any


class ShopRepository:
    """Lightweight SQLite store backing confirmed orders and guardrail/agent audit logs."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY,
                    customer_name TEXT NOT NULL,
                    payment_method TEXT NOT NULL,
                    items_json TEXT NOT NULL,
                    subtotal REAL NOT NULL,
                    discount REAL NOT NULL DEFAULT 0.0,
                    coupon_code TEXT,
                    total REAL NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS agent_audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    prompt TEXT NOT NULL,
                    blocked INTEGER NOT NULL DEFAULT 0,
                    stage TEXT,
                    triggered_rails_json TEXT NOT NULL,
                    tool_calls_count INTEGER NOT NULL DEFAULT 0,
                    todos_count INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );
                """
            )

    def save_order(self, order: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO orders (
                    id, customer_name, payment_method, items_json,
                    subtotal, discount, coupon_code, total, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    int(order["id"]),
                    str(order["customer_name"]),
                    str(order["payment_method"]),
                    json.dumps(order.get("items", [])),
                    float(order.get("subtotal", order["total"])),
                    float(order.get("discount", 0.0)),
                    order.get("coupon_code"),
                    float(order["total"]),
                    str(order["status"]),
                    str(order["created_at"]),
                ),
            )

    def update_order_status(self, order_id: int, status: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE orders SET status = ? WHERE id = ?",
                (status, int(order_id)),
            )
            return cur.rowcount > 0

    def list_orders(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM orders ORDER BY id DESC LIMIT ?",
                (int(limit),),
            ).fetchall()
        return [
            {
                "id": row["id"],
                "customer_name": row["customer_name"],
                "payment_method": row["payment_method"],
                "items": json.loads(row["items_json"]),
                "subtotal": row["subtotal"],
                "discount": row["discount"],
                "coupon_code": row["coupon_code"],
                "total": row["total"],
                "status": row["status"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def log_agent_event(
        self,
        *,
        prompt: str,
        blocked: bool,
        stage: str | None,
        triggered_rails: list[str],
        tool_calls_count: int,
        todos_count: int,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO agent_audit_logs (
                    prompt, blocked, stage, triggered_rails_json,
                    tool_calls_count, todos_count, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    prompt,
                    1 if blocked else 0,
                    stage,
                    json.dumps(triggered_rails),
                    int(tool_calls_count),
                    int(todos_count),
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
