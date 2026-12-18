"""Optional Arize Phoenix (:6008) tracing & eval logger for ShopEasy Phase 5."""

from __future__ import annotations

import os
from typing import Any


def log_eval_run(
    dataset_name: str,
    results: list[dict[str, Any]],
    score: float,
    phoenix_endpoint: str | None = None,
) -> bool:
    """Log Phase 5 evaluation gate metrics to Arize Phoenix (:6008) when reachable."""
    endpoint = phoenix_endpoint or os.getenv("PHOENIX_COLLECTOR_ENDPOINT", "http://127.0.0.1:6008/v1/traces")
    try:
        from opentelemetry import trace
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import SimpleSpanProcessor
    except ImportError:
        print("[SKIP] OpenTelemetry not installed. Install: pip install arize-phoenix opentelemetry-sdk opentelemetry-exporter-otlp")
        return False

    try:
        provider = TracerProvider()
        exporter = OTLPSpanExporter(endpoint=endpoint)
        provider.add_span_processor(SimpleSpanProcessor(exporter))
        tracer = provider.get_tracer("shopeasy.phase5.evals")

        with tracer.start_as_current_span(f"eval_gate:{dataset_name}") as span:
            span.set_attribute("eval.dataset", dataset_name)
            span.set_attribute("eval.score", float(score))
            span.set_attribute("eval.total_cases", len(results))
            span.set_attribute("eval.passed", int(sum(1 for r in results if r.get("ok"))))
            span.set_attribute("eval.gate_pass", bool(score >= 0.80))

        provider.force_flush()
        print(f"[OK] Logged eval run ({score:.2f}) to Arize Phoenix at {endpoint}")
        return True
    except Exception as exc:
        print(f"[SKIP] Arize Phoenix unreachable at {endpoint}: {exc}")
        return False
