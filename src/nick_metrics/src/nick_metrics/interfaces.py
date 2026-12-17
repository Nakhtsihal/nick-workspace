from typing import Protocol
from .models import MetricDefinition

class CounterMetric(Protocol):
    def increment(
            self,
            amount: float= 1.0,
            labels: dict[str, str] | None = None
    ) -> float:
        ...

class GaugeMetric(Protocol):
    def set(self, value: float, labels: dict[str, str] | None = None) -> None:
        ...


class HistogramMetric(Protocol):
    def observe(self, value: float, labels: dict[str, str] | None = None) -> None:
        ...

class MetricsBackend(Protocol):
    def create_counter(self, definition: MetricDefinition) -> CounterMetric:
        ...

    def create_gauge(self, definition: MetricDefinition) -> GaugeMetric:
        ...

    def create_histogram(self, definition: MetricDefinition, buckets: tuple[float, ...] | None = None) -> HistogramMetric:
        ...
