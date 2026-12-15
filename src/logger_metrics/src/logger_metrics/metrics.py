from .interfaces import MetricsBackend, CounterMetric, GaugeMetric, HistogramMetric
from .models import MetricDefinition
from simple_logger import Logger



class Metrics:
    def __init__(self, metrics_backend: MetricsBackend, logger: Logger) -> None:
        self._metrics_backend = metrics_backend
        self._logger = logger

    def create_counter(self, definition: MetricDefinition) -> CounterMetric:
        counter = self._metrics_backend.create_counter(definition)
        self._log_metric_created(definition, "counter")
        return counter

    def create_gauge(self, definition: MetricDefinition) -> GaugeMetric:
        create_gauge = self._metrics_backend.create_gauge(definition)
        log_record: dict[str, object] = {
            "action": "metric_created",
            "metric_name": definition.metric_name,
            "metric_type": "gauge",
        }
        self._logger.debug(log_record)
        return create_gauge

    def create_histogram(self, definition: MetricDefinition, buckets: tuple[float, ...] | None = None) -> HistogramMetric:
        create_histogram = self._metrics_backend.create_histogram(definition, buckets=buckets)
        log_record: dict[str, object] = {
            "action": "metric_created",
            "metric_name": definition.metric_name,
            "metric_type": "histogram",
        }
        self._logger.debug(log_record)
        return create_histogram

    def _log_metric_created(self, definition: MetricDefinition, metric_type: str) -> None:
        log_record: dict[str, object] = {
            "action": "metric_created",
            "metric_name": definition.metric_name,
            "metric_type": metric_type,
            "metadata": definition.metadata,
        }
        self._logger.debug(log_record)
