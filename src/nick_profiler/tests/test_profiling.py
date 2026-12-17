from unittest.mock import patch
from nick_profiler import PyroscopeBackend

def test_init():
    backend = PyroscopeBackend(
        service_name="test-service",
        endpoint="http://localhost:4040",
    )
    assert backend.service_name == "test-service"
    assert backend.endpoint == "http://localhost:4040"

def test_start():
    backend = PyroscopeBackend(
        service_name="test-service",
        endpoint="http://localhost:4040",
    )
    with patch("nick_profiler.profiling.pyroscope.configure") as mock_configure:
        backend.start()
        mock_configure.assert_called_once_with(
            application_name="test-service",
            server_address="http://localhost:4040",
        )

def test_shutdown():
    backend = PyroscopeBackend(
        service_name="test-service",
        endpoint="http://localhost:4040",
    )
    with patch("nick_profiler.profiling.pyroscope.shutdown") as mock_shutdown:
        backend.shutdown()
        mock_shutdown.assert_called_once_with()