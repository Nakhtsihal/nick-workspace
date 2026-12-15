import pytest
from prometheus_client import CollectorRegistry
from logger_metrics.backends.exporter import PrometheusExporter
from logger_metrics.backends.prometheus import PrometheusBackend
from logger_metrics.models import MetricDefinition
from urllib.request import urlopen

def test_exporter_rejects_double_start():
    exporter = PrometheusExporter(CollectorRegistry(), port=0)
    exporter.start()
    try:
        with pytest.raises(RuntimeError):
            exporter.start()
    finally:
        exporter.stop()


def test_exporter_can_restart():
    exporter = PrometheusExporter(CollectorRegistry(), port=0)
    try:
        exporter.start()
        exporter.stop()
        exporter.start()
    finally:
        exporter.stop()

def test_exporter_exposes_metrics():
    backend = PrometheusBackend()
    definition = MetricDefinition(
        "exported_operations_total",
        "Exported operations total",
    )
    counter = backend.create_counter(definition)
    counter.increment(3)
    prometheus_exporter = PrometheusExporter(backend.registry, port=0)
    prometheus_exporter.start()
    try:
        url = f"http://127.0.0.1:{prometheus_exporter.port}/metrics"
        with urlopen(url, timeout=5) as response:
            body = response.read().decode("utf-8")
        assert "exported_operations_total 3.0" in body
    finally:
        prometheus_exporter.stop()
