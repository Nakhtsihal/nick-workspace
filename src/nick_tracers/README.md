# nick-tracers

OpenTelemetry tracing with nested spans, OTLP HTTP export, and optional asynchronous AWS SDK instrumentation.

## Requirements

- Python 3.13+
- uv

## Installation

From the workspace root:

```bash
uv sync --all-packages
```

To include AWS instrumentation:

```bash
uv sync --all-packages --all-extras
```

## OpenTelemetry Tracing

The tracing backend measures operation durations and captures relationships between operations within a trace.

```python
from time import sleep
from nick_tracers import OpenTelemetryTracingBackend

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

Nested spans share the same trace ID and reference their parent span through the parent span ID.

The start_span method creates an active span using start_as_current_span, enabling automatic context propagation within nested operations.

Spans are automatically ended when their context managers exit.

### Trace Export

| Component | Responsibility |
| --- | --- |
| Resource | Identifies the application or service |
| TracerProvider | Manages tracer configuration and lifecycle |
| Tracer | Creates spans and manages active span context |
| BatchSpanProcessor | Batches completed spans for export |
| OTLPSpanExporter | Sends spans to an OTLP HTTP endpoint |

The shutdown method flushes pending spans and shuts down the TracerProvider. Call shutdown after all span context managers have exited.

## AWS Instrumentation

Automatic instrumentation of asynchronous AWS SDK calls is available through AiobotocoreInstrumentor. It is disabled by default and requires the optional `aws` extra.

```python
from nick_tracers import OpenTelemetryTracingBackend

backend = OpenTelemetryTracingBackend(
    service_name="my-aws-service",
    endpoint="http://localhost:4318/v1/traces",
    instrument_aws=True,
)

try:
    with backend.start_span("aws-workflow"):
        # Execute asynchronous AWS SDK operations here.
        pass
finally:
    backend.shutdown()
```

| Parameter | Type | Description |
| --- | --- | --- |
| service_name | str | Service name attached to exported traces |
| endpoint | str | OTLP HTTP trace endpoint |
| instrument_aws | bool | Enables AWS instrumentation; defaults to False |

The backend connects the instrumentor to its existing TracerProvider. Supported asynchronous AWS SDK calls automatically create spans with operation names, durations, and available request metadata. For example, an SQS workflow can produce:

```text
aws-workflow
├── STS.AssumeRole
├── SQS.CreateQueue
├── SQS.SendMessage
└── SQS.ReceiveMessage
```

AWS instrumentation applies at the process level. Use one active AWS-instrumented tracing backend per process. Shutdown disables instrumentation before shutting down the TracerProvider. Complete AWS operations and exit all span context managers before calling shutdown.

## Local Grafana Environment

Start the local Grafana LGTM environment with OTLP HTTP port 4318 exposed (see the [logger documentation](../nick_logger/README.md)). Open Grafana at http://localhost:3000, select Tempo in Explore, and run:

```traceql
{ resource.service.name = "my-service" }
```

For the workspace tracing example, use `nick-tracers-test`.

## Architecture

| Module | Responsibility |
| --- | --- |
| tracing.py | Tracer provider, span creation, OTLP export and optional AWS instrumentation |
| __init__.py | Public package exports |

## Testing

```bash
uv run --all-packages --all-extras python -m pytest src/nick_tracers/tests -v
```

Tests cover span creation, nested span context, provider shutdown, and AWS instrumentation initialization and cleanup. No running Grafana instance is required.
