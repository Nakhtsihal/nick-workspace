from time import sleep
from nick_tracers import OpenTelemetryTracingBackend

backend = OpenTelemetryTracingBackend(
    service_name="nick-tracers-test",
    endpoint="http://localhost:4318/v1/traces"
)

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