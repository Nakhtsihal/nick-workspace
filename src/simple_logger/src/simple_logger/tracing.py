from contextlib import AbstractContextManager
from opentelemetry.trace import Span
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

class OpenTelemetryTracingBackend:
    def __init__(
            self,
            service_name: str,
            endpoint: str,
            instrument_aws: bool = False,
    ) -> None:
        resource = Resource.create({"service.name": service_name})
        self._provider = TracerProvider(resource=resource)
        exporter = OTLPSpanExporter(endpoint=endpoint)
        processor = BatchSpanProcessor(exporter)
        self._provider.add_span_processor(processor)
        self._tracer = self._provider.get_tracer("simple-logger")
        self._aws_instrumentor = None
        if instrument_aws:
            from opentelemetry.instrumentation.botocore import AiobotocoreInstrumentor
            self._aws_instrumentor = AiobotocoreInstrumentor()
            self._aws_instrumentor.instrument(tracer_provider=self._provider)

    def start_span(self, name: str) -> AbstractContextManager[Span]:
        return self._tracer.start_as_current_span(name=name)

    def shutdown(self) -> None:
        if self._aws_instrumentor is not None:
            self._aws_instrumentor.uninstrument()
        self._provider.shutdown()
