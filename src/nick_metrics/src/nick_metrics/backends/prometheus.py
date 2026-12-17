from prometheus_client import Counter, CollectorRegistry, Gauge, Histogram
from ..models import MetricDefinition

class PrometheusCounter:
    def __init__(self, counter: Counter) -> None:
        self._counter = counter

    def increment(
            self,
            amount: float = 1.0,
            labels: dict[str, str] | None = None,
    ) -> None:
        if labels:
            target = self._counter.labels(**labels)
        else:
            target = self._counter
        target.inc(amount)

class PrometheusGauge:
    def __init__(self, gauge: Gauge) -> None:
        self._gauge = gauge

    def set(self, value:float, labels: dict[str, str] | None = None) -> None:
        if labels:
            target = self._gauge.labels(**labels)
        else:
            target = self._gauge
        target.set(value)


class PrometheusHistogram:
    def __init__(self, histogram: Histogram) -> None:
        self._histogram = histogram

    def observe(self, value: float, labels: dict[str, str] | None = None) -> None:
        if labels:
            target = self._histogram.labels(**labels)
        else:
            target = self._histogram
        target.observe(value)


class PrometheusBackend:
    def __init__(self) -> None:
        self.registry = CollectorRegistry()

    def create_counter(self, definition: MetricDefinition) -> PrometheusCounter:
        counter = Counter(
            name=definition.metric_name,
            documentation=definition.metric_description,
            unit=definition.metric_unit,
            labelnames=definition.label_names,
            registry=self.registry,
        )
        prometheus_counter = PrometheusCounter(counter)
        return prometheus_counter

    def create_gauge(self, definition: MetricDefinition) -> PrometheusGauge:
        gauge = Gauge(
            name=definition.metric_name,
            documentation=definition.metric_description,
            unit=definition.metric_unit,
            labelnames=definition.label_names,
            registry=self.registry,
        )
        prometheus_gauge = PrometheusGauge(gauge)
        return prometheus_gauge

    def create_histogram(self, definition: MetricDefinition, buckets: tuple[float, ...] | None = None) -> PrometheusHistogram:
        if buckets is None:
            selected_buckets = Histogram.DEFAULT_BUCKETS
        else:
            selected_buckets = buckets
        histogram = Histogram(
            name=definition.metric_name,
            documentation=definition.metric_description,
            unit=definition.metric_unit,
            labelnames=definition.label_names,
            registry=self.registry,
            buckets=selected_buckets,
        )
        prometheus_histogram = PrometheusHistogram(histogram)
        return prometheus_histogram
