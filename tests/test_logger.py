import json

from simple_logger.levels import LogLevel
from simple_logger.logger import Logger
from simple_logger.formatters import JsonFormatter


def test_info_below_min_level_is_hidden(capsys):
    logger = Logger(LogLevel.WARNING)
    logger.info('Hidden message')
    captured = capsys.readouterr()
    assert captured.out == ''


def test_warning_at_min_level_is_shown(capsys):
    logger = Logger(LogLevel.WARNING)
    logger.warning('Visible message')
    captured = capsys.readouterr()
    assert "WARNING : Visible message" in captured.out


def test_logger_uses_json_formatter(capsys):
    logger = Logger(formatter=JsonFormatter())
    logger.info('App is running')
    captured = capsys.readouterr()
    captured_json = json.loads(captured.out)
    assert captured_json["level"] == "INFO"
    assert captured_json["message"] == "App is running"
    assert "timestamp" in captured_json

