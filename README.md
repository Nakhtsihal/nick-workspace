# Nick Workspace

A Python observability workspace providing centralized logging, application metrics, and distributed tracing.

## Packages

| Package | Version | Description |
| --- | --- | --- |
| nick-logger | 0.4.0 | Structured logging and OpenTelemetry log export |
| nick-metrics | 0.1.0 | Prometheus metrics and HTTP exporter |
| nick-tracers | 0.1.0 | OpenTelemetry tracing and optional AWS instrumentation |

## Requirements

- Python 3.13+
- uv
- Docker (for local Grafana integration)

## Installation

```bash
uv sync --all-packages
```

Include optional AWS dependencies:

```bash
uv sync --all-packages --all-extras
```

## Project Structure

```text
nick-workspace/
├── src/
│   ├── nick_logger/
│   │   ├── src/nick_logger/
│   │   └── tests/
│   ├── nick_metrics/
│   │   ├── src/nick_metrics/
│   │   └── tests/
│   └── nick_tracers/
│       ├── src/nick_tracers/
│       └── tests/
├── example.py
├── metrics_example.py
├── otel_example.py
├── tracing_example.py
├── pyproject.toml
└── uv.lock
```

## Running Examples

Basic logging:

```bash
uv run python example.py
```

Prometheus metrics:

```bash
uv run --all-packages python metrics_example.py
```

Metrics are available at http://127.0.0.1:8000/metrics.

OpenTelemetry logging:

```bash
uv run python otel_example.py
```

OpenTelemetry tracing:

```bash
uv run python tracing_example.py
```

The tracing example demonstrates nested spans, parent-child relationships, and operation duration measurement.

## AWS Instrumentation

The tracing backend supports optional automatic tracing of asynchronous AWS SDK calls through AiobotocoreInstrumentor. Enable it with `instrument_aws=True` after installing the AWS dependencies. See the package documentation for usage and lifecycle details.

## OpenTelemetry Endpoints

The OpenTelemetry examples require a running OTLP HTTP endpoint.

| Signal | Endpoint | Grafana Data Source |
| --- | --- | --- |
| Logs | http://localhost:4318/v1/logs | Loki |
| Traces | http://localhost:4318/v1/traces | Tempo |

## Testing

```bash
uv run --all-packages --all-extras python -m pytest src -v
```

## Package Documentation

- [Nick Logger](src/nick_logger/README.md)
- [Nick Metrics](src/nick_metrics/README.md)
- [Nick Tracers](src/nick_tracers/README.md)
