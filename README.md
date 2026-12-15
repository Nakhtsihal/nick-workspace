# Simple Logger Workspace

A Python observability workspace providing centralized logging
and application metrics.

## Packages

| Package | Version | Description |
| --- | --- | --- |
| simple-logger | 0.2.0 | Structured logging and OpenTelemetry integration |
| logger-metrics | 0.1.0 | Prometheus metrics and HTTP exporter |

## Requirements

- Python 3.13+
- uv
- Docker (for local Grafana integration)

## Installation

```bash
uv sync --all-packages
```

## Project Structure

```text
simple-logger/
├── src/
│   ├── simple_logger/
│   └── logger_metrics/
├── tests/
├── example.py
├── metrics_example.py
├── otel_example.py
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

The OpenTelemetry example requires a running OTLP endpoint
at http://localhost:4318/v1/logs.

## Testing

```bash
uv run --all-packages python -m pytest -v
```

## Package Documentation

- [Simple Logger](src/simple_logger/README.md)
- [Logger Metrics](src/logger_metrics/README.md)
