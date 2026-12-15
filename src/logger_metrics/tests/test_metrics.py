from logger_metrics.backends.prometheus import PrometheusBackend
from logger_metrics.metrics import Metrics
from logger_metrics.models import MetricDefinition
from simple_logger import Logger, LogLevel, JsonFormatter
import json


def test_metrics_passes_histogram_buckets() -> None:
    backend = PrometheusBackend()
    logger = Logger()
    metrics = Metrics(backend, logger)
    definition = MetricDefinition("operation_duration_seconds", "Duration of operation")
    histogram = metrics.create_histogram(definition, buckets=(0.2, 0.8))
    histogram.observe(0.1)
    count = backend.registry.get_sample_value("operation_duration_seconds_bucket", labels={"le": "0.2"})
    assert count == 1

def test_counter_creation_is_logged(capsys) -> None:
    backend = PrometheusBackend()
    logger = Logger(
        min_level=LogLevel.DEBUG,
        formatter=JsonFormatter(),
    )
    metrics = Metrics(backend, logger)
    definition = MetricDefinition("completed_operations_total", "Completed operations", metadata={"owner": "payments"})
    metrics.create_counter(definition)
    captured = capsys.readouterr()
    log_record = json.loads(captured.out)
    assert log_record["level"] == "DEBUG"
    assert log_record["message"]["metric_name"] == "completed_operations_total"
    assert log_record["message"]["metric_type"] == "counter"
    assert log_record["message"]["metadata"] == {"owner": "payments"}

def test_metadata_is_copied():
    metadata = {"owner": "payments"}
    definition = MetricDefinition("completed_operations_total", "Completed operations", metadata=metadata)
    metadata['owner'] = "billing"
    assert definition.metadata["owner"] == "payments"
