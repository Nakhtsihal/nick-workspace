from contextlib import AbstractContextManager
from opentelemetry.trace import Span
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

class OpenTelemetryTracingBackend:
    def __init__(self, service_name: str, endpoint: str) -> None:
        resource = Resource.create({"service.name": service_name})
        self._provider = TracerProvider(resource=resource)
        exporter = OTLPSpanExporter(endpoint=endpoint)
        processor = BatchSpanProcessor(exporter)
        self._provider.add_span_processor(processor)
        self._tracer = self._provider.get_tracer("simple-logger")

    def start_span(self, name: str) -> AbstractContextManager[Span]:
        return self._tracer.start_as_current_span(name=name)

    def shutdown(self) -> None:
        self._provider.shutdown()
