from simple_logger import Logger, JsonFormatter

text_logger = Logger()
json_logger = Logger(formatter=JsonFormatter())

text_logger.info("App is running")
json_logger.info("App is running")


