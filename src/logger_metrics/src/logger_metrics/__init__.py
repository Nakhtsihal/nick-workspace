from .metrics import Metrics
from .models import MetricDefinition
from .backends.prometheus import PrometheusBackend
from .backends.exporter import PrometheusExporter

def main() -> None:
    print("Hello from logger-metrics!")
