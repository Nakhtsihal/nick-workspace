from unittest.mock import Mock
import pytest

from opentelemetry.logs import SeverityNumber
from simple_logger.logger import Logger
from simple_logger.levels import LogLevel
from simple_logger.otel import OpenTelemetryBackend

def test_logger_emits_to_otel():
    backend = Mock(spec=OpenTelemetryBackend)
    logger = Logger(otel_backend=backend)

    logger.info("Test message")

    backend.emit.assert_called_once_with(LogLevel.INFO, "Test message")

def test_logger_filters_otel_logs():
    backend = Mock(spec=OpenTelemetryBackend)
    logger = Logger(min_level=LogLevel.WARNING, otel_backend=backend)

    logger.info("Test message")
    backend.emit.assert_not_called()

def test_logger_shutdown():
    backend = Mock(spec=OpenTelemetryBackend)
    logger = Logger(otel_backend=backend)
    logger.shutdown()
    backend.shutdown.assert_called_once()

@pytest.mark.parametrize(
    "level, expected_severity",
    [
        (LogLevel.DEBUG, SeverityNumber.DEBUG),
        (LogLevel.INFO, SeverityNumber.INFO),
        (LogLevel.WARNING, SeverityNumber.WARN),
        (LogLevel.ERROR, SeverityNumber.ERROR),
    ],
)
def test_otel_severity_mapping(level, expected_severity):
    backend = OpenTelemetryBackend.__new__(OpenTelemetryBackend)
    backend._logger = Mock()
    backend.emit(level, "Test message")
    backend._logger.emit.assert_called_once_with(
        severity_number=expected_severity,
        severity_text=level.name,
        body="Test message",
    )
