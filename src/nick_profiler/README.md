# nick-profiler

A reusable Python package for continuous CPU profiling with Grafana Pyroscope. It provides a small backend that configures the Pyroscope SDK and manages its lifecycle without requiring manual instrumentation of individual functions.

## Requirements

- Python 3.13+
- pyroscope-io >= 2.0.1
- A running Pyroscope server for profile collection

## Installation

From the root of Nick Workspace:

```bash
uv sync --all-packages
```

## Usage

```python
from time import perf_counter
from nick_profiler import PyroscopeBackend

profiler = PyroscopeBackend(
    service_name="nick-profiler-test",
    endpoint="http://localhost:4040",
)


def cpu_work() -> int:
    total = 0
    for i in range(1_000_000):
        total += i ** 2
    return total


profiler.start()
try:
    start = perf_counter()
    while perf_counter() - start < 30:
        cpu_work()
finally:
    profiler.shutdown()
```

## Public API

| Method | Description |
| --- | --- |
| `PyroscopeBackend(service_name, endpoint)` | Stores the service name and Pyroscope server address without starting the profiler. |
| `start()` | Initializes the Pyroscope SDK using the stored configuration. |
| `shutdown()` | Shuts down the Pyroscope agent. |

| Parameter | Type | Description |
| --- | --- | --- |
| `service_name` | `str` | Application name used to identify profiles in Pyroscope. |
| `endpoint` | `str` | Pyroscope server base URL, such as `http://localhost:4040`. |

The backend maps `service_name` to the SDK's `application_name` parameter and `endpoint` to `server_address`. It uses the SDK's default profiling configuration.

## Lifecycle

Start the profiler before the workload and shut it down in a `finally` block. The SDK manages a process-wide profiling agent; use one active profiler per process.

## Grafana Integration

1. Ensure Pyroscope is running and accessible at `http://localhost:4040`.
2. From the workspace root, run `uv run python profiling_example.py`.
3. Open Grafana at `http://localhost:3000` and navigate to Drilldown → Profiles.
4. Select the Pyroscope data source, the `nick-profiler-test` service, and a CPU profile type.
5. Select a time range that includes the example execution and inspect the flame graph.

CPU profiles are sampled estimates of CPU activity, not exact measurements of wall-clock execution time. Flame graphs help identify functions and call stacks responsible for CPU consumption.

## Architecture

```text
Application
    └── PyroscopeBackend
            └── Pyroscope Python SDK
                    └── Pyroscope server
                            └── Grafana Profiles
```

| File | Responsibility |
| --- | --- |
| `src/nick_profiler/profiling.py` | Backend configuration and profiler lifecycle. |
| `src/nick_profiler/__init__.py` | Public package exports. |
| `tests/test_profiling.py` | Unit tests for configuration, start, and shutdown. |

## Testing

From the workspace root:

```bash
uv run python -m pytest src/nick_profiler/tests -v
```

The tests verify configuration storage and SDK calls using mocks. They do not require a running Pyroscope server.
