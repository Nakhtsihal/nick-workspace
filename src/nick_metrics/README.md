# nick-metrics

A Python package for metrics with labels, metadata, and structured logging.

Supports Counter, Gauge, and Histogram metrics. The current backend uses
Prometheus. A shared backend protocol allows additional implementations.
The package shares a uv workspace with nick-logger.

## Requirements

- Python 3.13+
- uv

Run the commands below from the root of the nick-workspace repository.

## Development setup

```bash
uv sync --all-packages
```

## Metric types

| Type | Method | Purpose |
|---|---|---|
| Counter | increment(amount=1.0, labels=None) | Count completed operations with non-negative increments |
| Gauge | set(value, labels=None) | Set a current value |
| Histogram | observe(value, labels=None) | Record observations such as operation durations |

Gauge values can increase or decrease. Histograms track observation counts,
sums, and cumulative buckets.

## Quick start

```python
from threading import Event

from nick_logger import JsonFormatter, Logger, LogLevel
from nick_metrics import (
    MetricDefinition,
    Metrics,
    PrometheusBackend,
    PrometheusExporter,
)


def main() -> None:
    logger = Logger(
        min_level=LogLevel.DEBUG,
        formatter=JsonFormatter(),
    )
    backend = PrometheusBackend()
    metrics = Metrics(backend, logger)

    definition = MetricDefinition(
        metric_name="app_operations_total",
        metric_description="Completed operations",
        label_names=("operation",),
        metadata={"component": "worker"},
    )
    operations = metrics.create_counter(definition)
    operations.increment(labels={"operation": "sync"})

    exporter = PrometheusExporter(
        registry=backend.registry,
        host="127.0.0.1",
        port=8000,
    )
    exporter.start()
    try:
        print("Metrics: http://127.0.0.1:8000/metrics")
        Event().wait()
    except KeyboardInterrupt:
        print("Stopping metrics server")
    finally:
        exporter.stop()


if __name__ == "__main__":
    main()
```

Pass the registry of the backend that created your metrics to the exporter.

## Metric definitions

MetricDefinition accepts the following parameters:

| Parameter | Purpose | Default |
|---|---|---|
| metric_name | Metric name | Required |
| metric_description | Metric description | Required |
| metric_unit | Measurement unit | "" |
| label_names | Tuple of label names | () |
| metadata | Additional information included in creation logs | None |

An empty or whitespace-only name raises ValueError.

The metadata dictionary is shallow-copied. Changing a top-level entry in the
original dictionary does not change the stored dictionary. Nested mutable
objects remain shared.

## Labels and metadata

Labels distinguish separate series within a metric. For a fresh counter:

```python
operations.increment(3, labels={"operation": "sync"})
operations.increment(1, labels={"operation": "export"})
```

Prometheus exposes two series:

```text
app_operations_total{operation="sync"} 3.0
app_operations_total{operation="export"} 1.0
```

If these calls follow the quick-start example, the sync value will be 4,
since that example already records one operation.

Declare label names through label_names when creating the metric. Provide
the matching label names when recording values.

Use labels with a bounded set of values, such as operation types or statuses.
Unique request IDs or user IDs can create excessive numbers of series.

Metadata describes the metric and is included in its creation log. It is not
converted into Prometheus labels and does not create separate series.

When using JsonFormatter, metadata values must be JSON-serializable.
The dict[str, object] annotation does not enforce this requirement.

## Gauge

The following examples use the metrics object from the quick start.
Place them before starting the exporter and calling Event().wait().

```python
definition = MetricDefinition(
    "app_active_tasks",
    "Number of active tasks",
    label_names=("operation",),
)
active_tasks = metrics.create_gauge(definition)
active_tasks.set(5, labels={"operation": "sync"})
active_tasks.set(3, labels={"operation": "sync"})
```

The current value for sync is 3. Each set() call replaces the previous value.

## Histogram

```python
definition = MetricDefinition(
    "app_operation_duration_seconds",
    "Duration of operations",
    label_names=("operation",),
)
duration = metrics.create_histogram(
    definition,
    buckets=(0.1, 0.5, 1.0),
)
duration.observe(0.2, labels={"operation": "sync"})
duration.observe(0.7, labels={"operation": "sync"})
```

These observations produce:

| Sample | Value |
|---|---:|
| Bucket <= 0.1 | 0 |
| Bucket <= 0.5 | 1 |
| Bucket <= 1.0 | 2 |
| Bucket +Inf | 2 |
| Observation count | 2 |
| Observation sum | Approximately 0.9 |

Buckets are cumulative: an observation contributes to every bucket whose
upper bound is greater than or equal to its value.

Omitting buckets or passing None uses the default prometheus-client boundaries.

## Logging

Metrics emits a DEBUG message after successfully creating a metric:

```json
{
  "timestamp": "2026-12-10 14:36:56",
  "level": "DEBUG",
  "message": {
    "action": "metric_created",
    "metric_name": "app_operations_total",
    "metric_type": "counter",
    "metadata": {
      "component": "worker"
    }
  }
}
```

Set the logger's minimum level to DEBUG to see these records.
The current implementation logs metric creation. Calls to increment(), set(),
and observe() do not emit logs themselves.

## HTTP exporter

PrometheusExporter provides:

- start(): starts an HTTP server in a background thread.
- stop(): shuts down the server, closes its socket, and joins its thread.
- port: returns the actual port of the running server.

The default address is 127.0.0.1 and the default port is 8000, making the
server accessible only from the local machine.

Passing port=0 lets the operating system select an available port.
Read exporter.port after starting the exporter to discover that port.

Calling start() while the exporter is running raises RuntimeError.
Calling stop() before startup or after shutdown has no effect.
The exporter can be started again after stop().

Reading exporter.port before startup or after shutdown raises RuntimeError.

The exporter exposes the current metric state. Collecting and storing
historical data requires a separately configured Prometheus server.

## Architecture

| Component | Responsibility |
|---|---|
| MetricDefinition | Metric configuration and metadata |
| CounterMetric, GaugeMetric, HistogramMetric | Protocols for recording metric values |
| MetricsBackend | Protocol for creating metrics |
| Metrics | Backend delegation and metric creation logging |
| PrometheusBackend | Creates Prometheus metrics in its own registry |
| PrometheusCounter, PrometheusGauge, PrometheusHistogram | Adapters around prometheus-client objects |
| PrometheusExporter | Exposes a registry over HTTP |

Metrics depends on the MetricsBackend protocol. Additional backends must
provide compatible creation methods and return objects implementing the
corresponding metric protocols.

PrometheusExporter is specific to Prometheus and its registry.

## Demo

The repository root contains metrics_example.py. It demonstrates all three
metric types, labels, metadata, and the HTTP exporter.

```bash
uv run --all-packages python metrics_example.py
```

Open http://127.0.0.1:8000/metrics and press Ctrl+C to stop the application.

## Tests

Run both the logger and metrics test suites:

```bash
uv run --all-packages python -m pytest src/nick_logger/tests src/nick_metrics/tests
```

The tests cover metric updates, labels, custom buckets, metadata, logging,
and the HTTP exporter.
