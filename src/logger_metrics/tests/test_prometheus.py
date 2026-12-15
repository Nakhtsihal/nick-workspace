from prometheus_client import Counter, CollectorRegistry
from logger_metrics.backends.prometheus import PrometheusCounter, PrometheusBackend
from logger_metrics.models import MetricDefinition


def test_counter_increment():
    registry = CollectorRegistry()
    raw_counter = Counter(
        "test_operations_total",
        "Total number of operations",
        registry=registry,
    )
    counter = PrometheusCounter(raw_counter)
    counter.increment()
    counter.increment(3)
    total_operation = registry.get_sample_value("test_operations_total")
    assert total_operation == 4

def test_counter_separates_labels():
    registry = CollectorRegistry()
    raw_counter = Counter(
        "test_operations_total",
        "Total number of operations",
        labelnames=("status",),
        registry=registry
    )
    counter = PrometheusCounter(raw_counter)
    counter.increment(3, labels={"status": "success"})
    counter.increment(1, labels={"status": "error"})
    success_value = registry.get_sample_value("test_operations_total", labels={"status": "success"})
    error_value = registry.get_sample_value("test_operations_total", labels={"status": "error"})
    assert success_value == 3
    assert error_value == 1


def test_backend_creates_counter():
    prometheus_backend = PrometheusBackend()
    metric = MetricDefinition(
        "backend_operations_total",
        "Completed operations",
    )
    counter = prometheus_backend.create_counter(metric)
    counter.increment(2)
    backend_operations = prometheus_backend.registry.get_sample_value("backend_operations_total")
    assert backend_operations == 2

def test_gauge_replaces_value():
    prometheus_backend = PrometheusBackend()
    metric = MetricDefinition(
        "active_tasks",
        "Number of active tasks",
    )
    gauge = prometheus_backend.create_gauge(metric)
    gauge.set(5)
    gauge.set(3)
    backend_operations = prometheus_backend.registry.get_sample_value("active_tasks")
    assert backend_operations == 3

def test_gauge_separates_labels():
    prometheus_backend = PrometheusBackend()
    metric = MetricDefinition(
        "active_tasks",
        "Number of active tasks",
        label_names=("operation",)
    )
    gauge = prometheus_backend.create_gauge(metric)
    gauge.set(5, labels={"operation": "sync"})
    gauge.set(3, labels={"operation": "export"})
    gauge.set(1, labels={"operation": "sync"})
    backend_operations_sync = prometheus_backend.registry.get_sample_value("active_tasks", labels={"operation": "sync"})
    backend_operations_export = prometheus_backend.registry.get_sample_value("active_tasks", labels={"operation": "export"})
    assert backend_operations_sync == 1
    assert backend_operations_export == 3

def test_histogram_records_observation():
    prometheus_backend = PrometheusBackend()
    metric = MetricDefinition(
        "operation_duration_seconds",
        "Duration of operations",
    )
    histogram = prometheus_backend.create_histogram(metric)
    histogram.observe(0.5)
    histogram.observe(1.0)
    bucket_le_05 = prometheus_backend.registry.get_sample_value("operation_duration_seconds_bucket", labels={"le": "0.5"})
    bucket_le_10 = prometheus_backend.registry.get_sample_value("operation_duration_seconds_bucket", labels={"le": "1.0"})
    backend_operations_count = prometheus_backend.registry.get_sample_value("operation_duration_seconds_count")
    backend_operations_sum = prometheus_backend.registry.get_sample_value("operation_duration_seconds_sum")
    assert backend_operations_count == 2
    assert backend_operations_sum == 1.5
    assert bucket_le_05 == 1
    assert bucket_le_10 == 2

def test_histogram_uses_custom_buckets():
    prometheus_backend = PrometheusBackend()
    metric = MetricDefinition(
        "operation_duration_seconds",
        "Duration of operations",
    )
    histogram = prometheus_backend.create_histogram(metric, buckets=(0.2, 0.8))
    histogram.observe(0.1)
    histogram.observe(0.5)
    custom_bucket_01 = prometheus_backend.registry.get_sample_value("operation_duration_seconds_bucket", labels={"le": "0.2"})
    custom_bucket_05 = prometheus_backend.registry.get_sample_value("operation_duration_seconds_bucket", labels={"le": "0.8"})
    assert custom_bucket_01 == 1
    assert custom_bucket_05 == 2

def test_histogram_separates_labels():
    prometheus_backend = PrometheusBackend()
    metric = MetricDefinition(
        "operation_duration_seconds",
        "Duration of operations",
        label_names=("operation",)
    )
    histogram = prometheus_backend.create_histogram(metric)
    histogram.observe(0.2, labels={"operation": "sync"})
    histogram.observe(0.4, labels={"operation": "sync"})
    histogram.observe(1.0, labels={"operation": "export"})
    sync_count = prometheus_backend.registry.get_sample_value("operation_duration_seconds_count", labels={"operation": "sync"})
    export_count = prometheus_backend.registry.get_sample_value("operation_duration_seconds_count", labels={"operation": "export"})
    assert sync_count == 2
    assert export_count == 1
