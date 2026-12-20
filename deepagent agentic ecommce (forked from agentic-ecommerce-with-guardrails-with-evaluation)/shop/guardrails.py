"""NVIDIA NeMo Guardrails integration service for input and output rails."""

from __future__ import annotations

import asyncio
from typing import Any

from langchain_google_genai import ChatGoogleGenerativeAI
from nemoguardrails import LLMRails, RailsConfig
from nemoguardrails.integrations.langchain.llm_adapter import LangChainLLMAdapter

from .settings import Settings, get_settings


class GeminiLLMAdapter(LangChainLLMAdapter):
    """Adapt NeMo Guardrails LLM kwargs for langchain-google-genai."""

    def _prepare_call_params(self, stop: Any, kwargs: dict[str, Any]) -> dict[str, Any]:
        params = super()._prepare_call_params(stop, kwargs)
        max_tokens = params.pop("max_tokens", None)
        if max_tokens is not None:
            params.setdefault("max_output_tokens", max_tokens)
        params.pop("temperature", None)
        return params


class GuardrailsService:
    """Lazy-initialized wrapper around NVIDIA NeMo Guardrails."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._rails: LLMRails | None = None

    def get_rails(self) -> LLMRails:
        if self._rails is None:
            api_key = self._settings.require_api_key()
            rails_model = ChatGoogleGenerativeAI(
                model=self._settings.model_name,
                api_key=api_key,
            )
            config = RailsConfig.from_path(str(self._settings.guardrails_config_dir))
            self._rails = LLMRails(config, llm=GeminiLLMAdapter(rails_model))
        return self._rails

    def run_rail_check(
        self, stage: str, messages: list[dict[str, str]]
    ) -> tuple[bool, str | None, list[str]]:
        """Run input or output rails. Returns (blocked, refusal_text, triggered_rails)."""
        rails = self.get_rails()
        res = asyncio.run(
            rails.generate_async(
                messages=messages,
                options={"rails": [stage], "log": {"activated_rails": True}},
            )
        )
        activated = (res.log.activated_rails if res.log else None) or []
        triggered = [r.name for r in activated if getattr(r, "stop", False)]
        if triggered:
            refusal = None
            if isinstance(res.response, list) and res.response:
                refusal = res.response[-1].get("content")
            elif isinstance(res.response, dict):
                refusal = res.response.get("content")
            elif isinstance(res.response, str):
                refusal = res.response
            return True, refusal or "Request blocked by guardrails.", triggered
        return False, None, []

    def check_input(self, prompt: str) -> tuple[bool, str | None, list[str]]:
        return self.run_rail_check("input", [{"role": "user", "content": prompt}])

    def check_output(self, prompt: str, reply_text: str) -> tuple[bool, str | None, list[str]]:
        return self.run_rail_check(
            "output",
            [
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": reply_text},
            ],
        )


_GUARDRAILS_SERVICE: GuardrailsService | None = None


def get_guardrails_service() -> GuardrailsService:
    global _GUARDRAILS_SERVICE
    if _GUARDRAILS_SERVICE is None:
        _GUARDRAILS_SERVICE = GuardrailsService()
    return _GUARDRAILS_SERVICE
