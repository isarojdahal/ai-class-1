"""Centralized environment, model, database, and observability settings."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

PACKAGE_DIR = Path(__file__).resolve().parent
BASE_DIR = PACKAGE_DIR.parent
ROOT_DIR = BASE_DIR.parent
GUARDRAILS_CONFIG_DIR = BASE_DIR / "config"
DEFAULT_DB_PATH = BASE_DIR / "data" / "shop.db"

load_dotenv(ROOT_DIR / ".env", override=True)


@dataclass(frozen=True)
class Settings:
    api_key: str | None
    model_name: str
    port: int
    host: str
    db_path: Path
    guardrails_config_dir: Path
    langsmith_enabled: bool
    langsmith_project: str
    langfuse_enabled: bool
    langfuse_base_url: str

    def require_api_key(self) -> str:
        if not self.api_key or self.api_key == "your-gemini-api-key-here":
            raise ValueError("Set a valid GEMINI_API_KEY in root .env")
        return self.api_key


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    langsmith_project = os.getenv("LANGSMITH_PROJECT", "deepagent-agentic-ecommerce")
    if os.getenv("LANGSMITH_API_KEY"):
        os.environ.setdefault("LANGSMITH_TRACING", "true")
        os.environ.setdefault("LANGSMITH_PROJECT", langsmith_project)
    langsmith_enabled = os.getenv("LANGSMITH_TRACING", "").lower() == "true" and bool(
        os.getenv("LANGSMITH_API_KEY")
    )

    langfuse_enabled = bool(
        os.getenv("LANGFUSE_SECRET_KEY") and os.getenv("LANGFUSE_PUBLIC_KEY")
    )
    langfuse_base_url = os.getenv("LANGFUSE_BASE_URL", "http://localhost:3000")
    if langfuse_enabled:
        os.environ.setdefault("LANGFUSE_BASE_URL", langfuse_base_url)

    db_path = Path(os.getenv("SHOP_DB_PATH", str(DEFAULT_DB_PATH)))

    return Settings(
        api_key=api_key,
        model_name=model_name,
        port=int(os.getenv("PORT", "8003")),
        host=os.getenv("HOST", "127.0.0.1"),
        db_path=db_path,
        guardrails_config_dir=GUARDRAILS_CONFIG_DIR,
        langsmith_enabled=langsmith_enabled,
        langsmith_project=langsmith_project,
        langfuse_enabled=langfuse_enabled,
        langfuse_base_url=langfuse_base_url,
    )
