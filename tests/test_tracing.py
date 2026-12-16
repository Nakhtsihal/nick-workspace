from unittest.mock import Mock, patch
from simple_logger.tracing import OpenTelemetryTracingBackend
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.trace import get_current_span

def test_aws_instrumentation_enabled():
    with patch(
            "opentelemetry.instrumentation.botocore.AiobotocoreInstrumentor"
    ) as mock_instrumentor:
        backend = OpenTelemetryTracingBackend(
            service_name="test-service",
            endpoint="http://localhost:4318/v1/traces",
            instrument_aws=True
        )
        try:
            mock_instrumentor.assert_called_once_with()
            assert backend._aws_instrumentor is mock_instrumentor.return_value
            mock_instrumentor.return_value.instrument.assert_called_once_with(tracer_provider=backend._provider)
        finally:
            backend.shutdown()


def test_start_span():
    backend = OpenTelemetryTracingBackend.__new__(OpenTelemetryTracingBackend)
    backend._tracer = Mock()
    result = backend.start_span("test-operation")
    backend._tracer.start_as_current_span.assert_called_once_with(name="test-operation")
    assert result is backend._tracer.start_as_current_span.return_value


def test_shutdown():
    backend = OpenTelemetryTracingBackend.__new__(OpenTelemetryTracingBackend)
    backend._aws_instrumentor = None
    backend._provider = Mock()
    backend.shutdown()
    backend._provider.shutdown.assert_called_once_with()

def test_nested_spans():
    backend = OpenTelemetryTracingBackend.__new__(OpenTelemetryTracingBackend)
    backend._aws_instrumentor = None
    backend._provider = TracerProvider()
    backend._tracer = backend._provider.get_tracer("test")
    try:
        with backend.start_span("parent") as parent:
            with backend.start_span("child") as child:
                assert parent.get_span_context().trace_id == child.get_span_context().trace_id
                assert parent.get_span_context().span_id != child.get_span_context().span_id
                assert parent.get_span_context().span_id == child.parent.span_id
                assert get_current_span() is child
    finally:
        backend.shutdown()

def test_aws_instrumentation_disabled():
    backend = OpenTelemetryTracingBackend(
        service_name="test-service",
        endpoint="http://localhost:4318/v1/traces"
    )
    try:
        assert backend._aws_instrumentor is None
    finally:
        backend.shutdown()

def test_aws_instrumentation_shutdown():
    backend = OpenTelemetryTracingBackend.__new__(OpenTelemetryTracingBackend)
    backend._provider = Mock()
    backend._aws_instrumentor = Mock()
    backend.shutdown()
    backend._aws_instrumentor.uninstrument.assert_called_once_with()
    backend._provider.shutdown.assert_called_once_with()