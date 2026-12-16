from time import sleep
from simple_logger.tracing import OpenTelemetryTracingBackend

backend = OpenTelemetryTracingBackend(service_name="simple-logger-tracing-test", endpoint="http://localhost:4318/v1/traces")

try:
    with backend.start_span("main"):
        with backend.start_span("operation_1"):
            sleep(0.1)

        with backend.start_span("operation_2"):
            sleep(0.2)

        with backend.start_span("operation_3"):
            sleep(0.3)
finally:
    backend.shutdown()