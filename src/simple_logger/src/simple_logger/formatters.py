import json
from datetime import datetime
from typing import Protocol

from simple_logger.levels import LogLevel

class Formatter(Protocol):

    def format(self, timestamp: datetime, level: LogLevel, message: str) -> str:
        ...

class TextFormatter:

    def format(self, timestamp: datetime, level: LogLevel, message: str) -> str:
        formatted_time = timestamp.strftime("%Y-%m-%d %H:%M:%S")
        return f"{formatted_time} | {level.name} : {message}"

class JsonFormatter:

    def format(self, timestamp: datetime, level: LogLevel, message: str) -> str:
        log_record = {
            "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "level": level.name,
            "message": message
        }
        return json.dumps(log_record)