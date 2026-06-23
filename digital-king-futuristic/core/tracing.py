from __future__ import annotations

import logging
import os
from typing import Any, Dict, Optional

from opentelemetry import trace

try:
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
except ModuleNotFoundError:  # pragma: no cover - exercised only before install.sh
    OTLPSpanExporter = None  # type: ignore[assignment]
    Resource = None  # type: ignore[assignment]
    TracerProvider = None  # type: ignore[assignment]
    BatchSpanProcessor = None  # type: ignore[assignment]
    ConsoleSpanExporter = None  # type: ignore[assignment]

from core.utils import as_dict, coerce_bool


DEFAULT_OTLP_ENDPOINT = "http://localhost:4318/v1/traces"
_CONFIGURED = False
logger = logging.getLogger(__name__)


def configure_tracing(config: Optional[Dict[str, Any]] = None) -> trace.Tracer:
    global _CONFIGURED

    config = config or {}
    tracing_cfg = as_dict(config.get("tracing"))
    service_name = tracing_cfg.get("service_name", "digital-king-futuristic")
    enabled = coerce_bool(tracing_cfg.get("enabled"), False)

    # If no collector is running, OTLP exporter will spam retries.
    # Allow users to disable export while keeping tracing IDs/console spans.
    if os.environ.get("DIGITAL_KING_DISABLE_OTLP", "").strip().lower() in {"1", "true", "yes"}:
        tracing_cfg = {**tracing_cfg, "otlp_enabled": False}

    if not enabled:
        return trace.get_tracer(service_name)

    if TracerProvider is None or Resource is None or BatchSpanProcessor is None:
        logger.warning("Tracing requested, but OpenTelemetry SDK/exporter dependencies are not installed.")
        return trace.get_tracer(service_name)


    if _CONFIGURED:
        return trace.get_tracer(service_name)

    endpoint = (
        tracing_cfg.get("otlp_endpoint")
        or os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT")
        or DEFAULT_OTLP_ENDPOINT
    )

    try:
        provider = TracerProvider(resource=Resource.create({"service.name": service_name}))
        if coerce_bool(tracing_cfg.get("otlp_enabled"), False):
            provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint)))
        if coerce_bool(tracing_cfg.get("console_exporter"), False):
            provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
        trace.set_tracer_provider(provider)
        _CONFIGURED = True
    except Exception as exc:  # pragma: no cover - defensive fallback for host envs
        logger.warning("Tracing disabled after configuration failure: %s", exc)

    return trace.get_tracer(service_name)
