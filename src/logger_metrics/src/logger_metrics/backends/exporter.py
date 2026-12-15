from prometheus_client import CollectorRegistry, start_http_server
from threading import Thread
from wsgiref.simple_server import WSGIServer

class PrometheusExporter:
    def __init__(self, registry: CollectorRegistry, port: int = 8000, host: str = "127.0.0.1") -> None:
        self._registry = registry
        self._port = port
        self._host = host
        self._server: WSGIServer | None = None
        self._thread: Thread | None = None

    def start(self) -> None:
        if self._server is not None:
            raise RuntimeError("Metrics server is already running")
        self._server, self._thread = start_http_server(
            port=self._port,
            addr=self._host,
            registry=self._registry,
        )

    def stop(self) -> None:
        if self._server is None:
            return
        else:
            self._server.shutdown()
            self._server.server_close()

        if self._thread is not None:
            self._thread.join()

        self._thread = None
        self._server = None

    @property
    def port(self) -> int:
        if self._server is None:
            raise RuntimeError("Metrics server is not running")
        else:
            return self._server.server_port
