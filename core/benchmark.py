import time
import psutil
from tasks import run_task


def execute_once(task, size):
    process = psutil.Process()
    mem_before = process.memory_info().rss

    start = time.perf_counter()
    run_task(task, size)
    elapsed = time.perf_counter() - start

    mem_after = process.memory_info().rss

    mem_delta = (mem_after - mem_before) / (1024 * 1024)

    return {
        "time": elapsed,
        "memory_mb": max(0.0, mem_delta),  # clamp — negative delta is a GC artifact on Windows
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