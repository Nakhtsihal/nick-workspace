from datetime import datetime
from .otel import OpenTelemetryBackend
from .levels import LogLevel
from .formatters import Formatter, TextFormatter


class Logger:
    def __init__(self,
                 min_level: LogLevel = LogLevel.INFO,
                 formatter: Formatter | None = None,
                 otel_backend: OpenTelemetryBackend | None = None
                 ) -> None:
        self.min_level = min_level
        self.formatter: Formatter
        self._otel_backend = otel_backend

        if formatter is None:
            self.formatter = TextFormatter()
        else:
            self.formatter = formatter

    def info(self, message: str | dict[str, object]) -> None:
        self._log(LogLevel.INFO, message)

    def debug(self, message: str | dict[str, object]) -> None:
        self._log(LogLevel.DEBUG, message)

    def warning(self, message: str | dict[str, object]) -> None:
        self._log(LogLevel.WARNING, message)

    def error(self, message: str | dict[str, object]) -> None:
        self._log(LogLevel.ERROR, message)

    def _log(self, level: LogLevel, message: str | dict[str, object]) -> None:
        if self.min_level <= level:
            current_time = datetime.now()
            formatted_message = self.formatter.format(current_time, level, message)
            print(formatted_message)
            if self._otel_backend is not None:
                self._otel_backend.emit(level, message)

    def shutdown(self) -> None:
        if self._otel_backend is not None:
            self._otel_backend.shutdown()
