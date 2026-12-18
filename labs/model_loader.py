"""Unified LLM loader supporting local Ollama (default) and Bodhi Auth V3 gateway."""

from __future__ import annotations

import os
from typing import Any

from langchain_ollama import ChatOllama


class GatewayAuthError(RuntimeError):
    """Raised when Bodhi Auth V3 is selected without required environment tokens."""


def load_chat_model(
    provider: str | None = None,
    model_name: str | None = None,
    temperature: float = 0.0,
    num_ctx: int = 4096,
    json_mode: bool = False,
) -> Any:
    """Return a LangChain chat model for Ollama (default) or Bodhi Auth V3.

    Environment variables:
        LLM_PROVIDER: "ollama" (default) or "bodhi"
        OLLAMA_BASE_URL: default "http://127.0.0.1:11434"
        OLLAMA_MODEL: default "qwen2.5-coder:1.5b"
        BODHI_BASE_URL: default "https://uat.sapientaiproducts.com/api/v1/llm"
        BODHI_MODEL: default "gpt-4o-mini"
        BODHI_ACCESS_TOKEN: user Bearer token (without "Bearer " prefix)
        BODHI_APP_TOKEN: app Bearer token (without "Bearer " prefix)
    """
    active_provider = (provider or os.getenv("LLM_PROVIDER", "ollama")).strip().lower()

    if active_provider == "ollama":
        kwargs: dict[str, Any] = {
            "model": model_name or os.getenv("OLLAMA_MODEL", "qwen2.5-coder:1.5b"),
            "base_url": os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
            "temperature": temperature,
            "num_ctx": num_ctx,
        }
        if json_mode:
            kwargs["format"] = "json"
        return ChatOllama(**kwargs)

    if active_provider == "bodhi":
        if os.getenv("ENABLE_BODHI_GATEWAY", "false").strip().lower() not in {"1", "true", "yes"}:
            raise GatewayAuthError(
                "Bodhi gateway is disabled (ENABLE_BODHI_GATEWAY=false). "
                "Set ENABLE_BODHI_GATEWAY=true in .env to enable."
            )
        access_token = os.getenv("BODHI_ACCESS_TOKEN", "").strip()
        app_token = os.getenv("BODHI_APP_TOKEN", "").strip()
        if not access_token or not app_token:
            raise GatewayAuthError(
                "LLM_PROVIDER=bodhi requires both BODHI_ACCESS_TOKEN and "
                "BODHI_APP_TOKEN in your .env file (never hardcode tokens)."
            )

        from langchain_openai import ChatOpenAI

        base_url = os.getenv(
            "BODHI_BASE_URL", "https://uat.sapientaiproducts.com/api/v1/llm"
        ).rstrip("/")
        model = model_name or os.getenv("BODHI_MODEL", "gpt-4o-mini")
        default_headers = {
            "Authorization": f"Bearer {access_token}",
            "X-App-Authorization": f"Bearer {app_token}",
        }
        model_kwargs: dict[str, Any] = {}
        if json_mode:
            model_kwargs["response_format"] = {"type": "json_object"}

        return ChatOpenAI(
            model=model,
            base_url=base_url,
            api_key=access_token,
            temperature=temperature,
            default_headers=default_headers,
            model_kwargs=model_kwargs,
        )

    raise ValueError(f"Unsupported LLM_PROVIDER: {active_provider!r}. Use 'ollama' or 'bodhi'.")
