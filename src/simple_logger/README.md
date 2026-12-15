# simple-logger

A lightweight Python logging package with configurable severity
levels, text and JSON formatting, and OpenTelemetry integration.

## Features

- DEBUG, INFO, WARNING, and ERROR severity levels
- Configurable minimum logging level
- Text and JSON formatters
- String and dictionary messages
- Optional OpenTelemetry backend
- Batched OTLP HTTP log export

## Requirements

- Python 3.13+
- uv

## Installation

Install directly from GitHub:

```bash
uv add "simple-logger @ git+https://github.com/Nakhtsihal/simple-logger.git#subdirectory=src/simple_logger"
```

## Basic Usage

```python
from simple_logger import Logger, LogLevel, JsonFormatter

logger = Logger(
    min_level=LogLevel.DEBUG,
    formatter=JsonFormatter(),
)

logger.debug("Debug message")
logger.info("Application started")
logger.warning("Warning message")
logger.error("Operation failed")
```

Messages below the configured minimum level are ignored.

## Formatters

TextFormatter produces human-readable console output.

JsonFormatter produces structured JSON output containing
the timestamp, severity level, and message.

## OpenTelemetry Integration

```python
from simple_logger import Logger, LogLevel, JsonFormatter
from simple_logger.otel import OpenTelemetryBackend

backend = OpenTelemetryBackend(
    service_name="my-service",
    endpoint="http://localhost:4318/v1/logs",
)

logger = Logger(
    min_level=LogLevel.DEBUG,
    formatter=JsonFormatter(),
    otel_backend=backend,
)

try:
    logger.info("Application started")
    logger.error("Example error")
finally:
    logger.shutdown()
```

The backend exports log records using OTLP over HTTP.
BatchLogRecordProcessor handles batched export.

The shutdown method flushes pending records and shuts down
the OpenTelemetry provider.

## Local Grafana Environment

Start Grafana LGTM:

```bash
docker run -d --name grafana-lgtm \
  -p 127.0.0.1:3000:3000 \
  -p 127.0.0.1:4317:4317 \
  -p 127.0.0.1:4318:4318 \
  grafana/otel-lgtm
```

Open http://localhost:3000, navigate to Explore,
select Loki, and run the following LogQL query:

```logql
{service_name="my-service"}
```

## Architecture

| Module | Responsibility |
| --- | --- |
| logger.py | Logging, severity filtering, and backend delegation |
| levels.py | Logging severity levels |
| formatters.py | Text and JSON formatting |
| otel.py | OpenTelemetry provider, severity mapping, and OTLP export |
| __init__.py | Public package exports |

## Testing

Run from the workspace root:

```bash
uv run --all-packages python -m pytest -v tests
```
