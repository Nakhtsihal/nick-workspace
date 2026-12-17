# Nick Workspace

A Python observability workspace providing centralized logging, application metrics, distributed tracing, and continuous CPU profiling.

## Packages

| Package | Version | Description |
| --- | --- | --- |
| nick-logger | 0.4.0 | Structured logging and OpenTelemetry log export |
| nick-metrics | 0.1.0 | Prometheus metrics and HTTP exporter |
| nick-tracers | 0.1.0 | OpenTelemetry tracing and optional AWS instrumentation |
| nick-profiler | 0.1.0 | Continuous CPU profiling with Grafana Pyroscope |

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
│   ├── nick_tracers/
│   │   ├── src/nick_tracers/
│   │   └── tests/
│   └── nick_profiler/
│       ├── src/nick_profiler/
│       └── tests/
├── example.py
├── metrics_example.py
├── otel_example.py
├── tracing_example.py
├── profiling_example.py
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

Metrics are available at http://127.0.0.1:8000/metrics while the exporter is running.

OpenTelemetry logging:

```bash
uv run python otel_example.py
```

OpenTelemetry tracing:

```bash
uv run python tracing_example.py
```

The tracing example demonstrates nested spans, parent-child relationships, and operation duration measurement.

CPU profiling:

```bash
uv run python profiling_example.py
```

The profiling example runs a CPU-intensive workload for approximately 30 seconds and exports sampled CPU profiles to Pyroscope. Open Grafana Drilldown → Profiles and select the `nick-profiler-test` service to inspect the flame graph.

## AWS Instrumentation

The tracing backend supports optional automatic tracing of asynchronous AWS SDK calls through AiobotocoreInstrumentor. Enable it with `instrument_aws=True` after installing the AWS dependencies. See the package documentation for usage and lifecycle details.

## Observability Endpoints

The examples use the following local endpoints. Grafana and its corresponding backends must be running for remote telemetry collection. Prometheus must be configured to scrape the metrics exporter.

| Signal | Endpoint | Grafana Data Source | Transport |
| --- | --- | --- | --- |
| Logs | http://localhost:4318/v1/logs | Loki | OTLP HTTP |
| Metrics | http://127.0.0.1:8000/metrics | Prometheus | HTTP scrape |
| Traces | http://localhost:4318/v1/traces | Tempo | OTLP HTTP |
| Profiles | http://localhost:4040 | Pyroscope | Pyroscope SDK |

Grafana UI: http://localhost:3000.

## Testing

```bash
uv run --all-packages --all-extras python -m pytest src -v
```

## Package Documentation

- [Nick Logger](src/nick_logger/README.md)
- [Nick Metrics](src/nick_metrics/README.md)
- [Nick Tracers](src/nick_tracers/README.md)
- [Nick Profiler](src/nick_profiler/README.md)
