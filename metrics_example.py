from simple_logger import Logger, LogLevel, JsonFormatter
from logger_metrics import Metrics, MetricDefinition, PrometheusBackend, PrometheusExporter
from threading import Event

def main() -> None:
    logger = Logger(LogLevel.DEBUG, JsonFormatter())
    backend = PrometheusBackend()
    metrics = Metrics(backend, logger)
    exporter = PrometheusExporter(backend.registry, port=8000)
    definition = MetricDefinition(
        "demo_operations_total",
        "Completed demo operations",
        label_names=("operation",),
    )
    operations = metrics.create_counter(definition)
    operations.increment(labels={"operation": "sync"})
    definition = MetricDefinition(
        "demo_active_tasks",
        "Number of active tasks",
        label_names=("operation",),
        metadata={"component": "worker"}
    )
    active_tasks = metrics.create_gauge(definition)
    active_tasks.set(3, labels={"operation": "sync"})
    histogram_definition = MetricDefinition(
        "demo_operations_duration_seconds",
        "Duration of demo operations",
         label_names=("operation",),
    )
    operation_duration = metrics.create_histogram(histogram_definition, buckets=(0.1, 0.5, 1.0))
    operation_duration.observe(0.2, labels={"operation": "sync"})
    operation_duration.observe(0.7, labels={"operation": "sync"})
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
