from simple_logger import Logger
from simple_logger.otel import OpenTelemetryBackend
from simple_logger.levels import LogLevel

backend = OpenTelemetryBackend(
    service_name="simple-logger-test",
    endpoint="http://localhost:4318/v1/logs",
)
logger = Logger(
    min_level=LogLevel.DEBUG,
    otel_backend=backend,
)

logger.debug("Hello World")
logger.info("Hello World")
logger.warning("Hello World")
logger.error("Hello World")

logger.shutdown()