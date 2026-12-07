from datetime import datetime
import json
from simple_logger.formatters import TextFormatter, JsonFormatter
from simple_logger.levels import LogLevel


def test_text_formatter():
    formatter = TextFormatter()
    timestamp = datetime(2026, 12, 6, 14, 0, 0)
    result = formatter.format(timestamp, LogLevel.INFO, "App is running")
    assert result == "2026-12-06 14:00:00 | INFO : App is running"

def test_json_formatter():
    formatter = JsonFormatter()
    timestamp = datetime(2026, 12, 6, 14, 0, 0)
    result = formatter.format(timestamp, LogLevel.INFO, "App is running")
    result = json.loads(result)
    assert result == {
        "timestamp": "2026-12-06 14:00:00",
        "level": "INFO",
        "message": "App is running"
    }