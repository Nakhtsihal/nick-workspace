from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.logs import LoggerProvider
from opentelemetry.sdk.logs.export import BatchLogRecordProcessor
from opentelemetry.exporter.otlp.proto.http.log_exporter import OTLPLogExporter
from opentelemetry.logs import SeverityNumber
from .levels import LogLevel


class OpenTelemetryBackend:
    def __init__(
            self,
            service_name: str,
            endpoint: str,
    ) -> None:
        resource = Resource.create({"service.name": service_name})
        self._provider = LoggerProvider(resource=resource)
        exporter = OTLPLogExporter(endpoint=endpoint)
        processor = BatchLogRecordProcessor(exporter)
        self._provider.add_log_record_processor(processor)
        self._logger = self._provider.get_logger("simple-logger")

    def emit(
            self,
            level: LogLevel,
            message: str | dict[str, object]
    ) -> None:
        severity_map = {
            LogLevel.DEBUG: SeverityNumber.DEBUG,
            LogLevel.INFO: SeverityNumber.INFO,
            LogLevel.WARNING: SeverityNumber.WARN,
            LogLevel.ERROR: SeverityNumber.ERROR
        }
        severity = severity_map[level]
        self._logger.emit(
            severity_number=severity,
            severity_text=level.name,
            body=message
        )

    def shutdown(self) -> None:
        self._provider.shutdown()
