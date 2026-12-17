import pyroscope


class PyroscopeBackend:
    def __init__(self, service_name: str, endpoint: str) -> None:
        self.service_name = service_name
        self.endpoint = endpoint

    def start(self) -> None:
        pyroscope.configure(application_name=self.service_name, server_address=self.endpoint)

    def shutdown(self) -> None:
        pyroscope.shutdown()
