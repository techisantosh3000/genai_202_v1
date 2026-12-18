"""Arize Phoenix & OpenTelemetry Observability Adapter for ShopEasy Labs."""

from __future__ import annotations

from typing import Any

from labs.config import PHOENIX_TRACES_ENDPOINT, PHOENIX_UI_URL

_TRACER_INITIALIZED: bool = False
_OTEL_TRACER: Any = None


def get_phoenix_tracer(project_name: str = "genai-201-v1-labs") -> Any:
    """Initializes and returns an OpenTelemetry tracer wired to local Arize Phoenix.

    Args:
        project_name (str): Project workspace name displayed in the Phoenix web UI.

    Returns:
        Any: Configured OpenTelemetry `Tracer` instance.
    """
    global _TRACER_INITIALIZED, _OTEL_TRACER
    if _TRACER_INITIALIZED and _OTEL_TRACER is not None:
        return _OTEL_TRACER

    from phoenix.otel import register  # type: ignore

    provider = register(
        project_name=project_name,
        endpoint=PHOENIX_TRACES_ENDPOINT,
        auto_instrument=True,
    )
    _OTEL_TRACER = provider.get_tracer("shopeasy.curriculum")
    _TRACER_INITIALIZED = True
    print(f"[Telemetry] Streaming traces to {PHOENIX_UI_URL} (Project: {project_name})")
    return _OTEL_TRACER
