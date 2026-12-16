# simple-logger

A lightweight Python observability package with configurable logging
severity levels, text and JSON formatting, and OpenTelemetry logging
and tracing integration.

## Features

- DEBUG, INFO, WARNING, and ERROR severity levels
- Configurable minimum logging level
- Text and JSON formatters
- String and dictionary messages
- Optional OpenTelemetry logging backend
- Batched OTLP HTTP log export
- OpenTelemetry tracing backend
- Nested spans and automatic context propagation
- Operation duration measurement
- Batched OTLP HTTP trace export

## Requirements

- Python 3.13+
- uv

## Installation

Install directly from GitHub:

```bash
uv add "simple-logger @ git+https://github.com/Nakhtsihal/simple-logger.git#subdirectory=src/simple_logger"
```

## Basic Usage

```python
from simple_logger import Logger, LogLevel, JsonFormatter

logger = Logger(
    min_level=LogLevel.DEBUG,
    formatter=JsonFormatter(),
)

logger.debug("Debug message")
logger.info("Application started")
logger.warning("Warning message")
logger.error("Operation failed")
```

Messages below the configured minimum level are ignored.

## Formatters

TextFormatter produces human-readable console output.

JsonFormatter produces structured JSON output containing
the timestamp, severity level, and message.

## OpenTelemetry Logging

```python
from simple_logger import Logger, LogLevel, JsonFormatter
from simple_logger.otel import OpenTelemetryBackend

backend = OpenTelemetryBackend(
    service_name="my-service",
    endpoint="http://localhost:4318/v1/logs",
)

logger = Logger(
    min_level=LogLevel.DEBUG,
    formatter=JsonFormatter(),
    otel_backend=backend,
)

try:
    logger.info("Application started")
    logger.error("Example error")
finally:
    logger.shutdown()
```

The backend exports log records using OTLP over HTTP.
BatchLogRecordProcessor handles batched export.

The shutdown method flushes pending records and shuts down
the OpenTelemetry provider.

## OpenTelemetry Tracing

The tracing backend measures operation durations and captures
relationships between operations within a trace.

```python
from time import sleep
from simple_logger.tracing import OpenTelemetryTracingBackend

backend = OpenTelemetryTracingBackend(
    service_name="my-service",
    endpoint="http://localhost:4318/v1/traces",
)

try:
    with backend.start_span("main"):
        with backend.start_span("operation_1"):
            sleep(0.1)

        with backend.start_span("operation_2"):
            sleep(0.2)

        with backend.start_span("operation_3"):
            sleep(0.3)
finally:
    backend.shutdown()
```

The example produces the following trace hierarchy:

```text
main
├── operation_1
├── operation_2
└── operation_3
```

### Trace Context

Each span contains a unique span ID and a trace ID.

Nested spans share the same trace ID and reference their
parent span through the parent span ID.

The start_span method creates an active span using
start_as_current_span, enabling automatic context propagation
within nested operations.

Spans are automatically ended when their context managers exit.

### Trace Export

The tracing backend uses the following OpenTelemetry components:

| Component | Responsibility |
| --- | --- |
| Resource | Identifies the application or service |
| TracerProvider | Manages tracer configuration and lifecycle |
| Tracer | Creates spans and manages active span context |
| BatchSpanProcessor | Batches completed spans for export |
| OTLPSpanExporter | Sends spans to an OTLP HTTP endpoint |

The shutdown method flushes pending spans and shuts down
the TracerProvider.

Call shutdown after all span context managers have exited.

## Local Grafana Environment

Start Grafana LGTM:

```bash
docker run -d --name grafana-lgtm \
  -p 127.0.0.1:3000:3000 \
  -p 127.0.0.1:4317:4317 \
  -p 127.0.0.1:4318:4318 \
  grafana/otel-lgtm
```

Open http://localhost:3000 and navigate to Explore.

### Viewing Logs

Select Loki and run the following LogQL query:

```logql
{service_name="my-service"}
```

### Viewing Traces

Select Tempo and run the following TraceQL query:

```traceql
{ resource.service.name = "my-service" }
```

Select a trace to inspect its span hierarchy, individual
operation durations, and execution timeline.

## Architecture

| Module | Responsibility |
| --- | --- |
| logger.py | Logging, severity filtering, and backend delegation |
| levels.py | Logging severity levels |
| formatters.py | Text and JSON formatting |
| otel.py | OpenTelemetry log provider, severity mapping, and OTLP log export |
| tracing.py | OpenTelemetry tracer provider, span creation, context management, and OTLP trace export |
| __init__.py | Public package exports |

## Testing

Run from the workspace root:

```bash
uv run --all-packages python -m pytest -v tests
```

Tracing tests cover:

- Span creation and tracer delegation
- Provider shutdown
- Shared trace IDs between nested spans
- Unique span IDs
- Parent-child span relationships
- Active span context

The unit tests do not require a running Grafana instance
or an external OTLP endpoint.
