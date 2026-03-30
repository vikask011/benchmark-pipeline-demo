import time
import tracemalloc
from tasks import run_task


def execute_once(task, size):
    tracemalloc.start()

    start = time.perf_counter()
    run_task(task, size)
    elapsed = time.perf_counter() - start

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "time": elapsed,
        "memory_mb": peak / (1024 * 1024),  
    }


def execute(task, size, runs=3):
    """Run benchmark `runs` times and return averaged metrics."""
    times = []
    memories = []

    for i in range(runs):
        result = execute_once(task, size)
        times.append(result["time"])
        memories.append(result["memory_mb"])

    avg_time = sum(times) / len(times)
    avg_mem = sum(memories) / len(memories)
    min_time = min(times)
    max_time = max(times)

    return {
        "time": avg_time,
        "memory_mb": avg_mem,
        "min_time": min_time,
        "max_time": max_time,
        "runs": runs,
        "all_times": times,
    }