from time import perf_counter
from nick_profiler import PyroscopeBackend


profiler = PyroscopeBackend(
    service_name="nick-profiler-test",
    endpoint="http://localhost:4040"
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
