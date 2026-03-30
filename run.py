import argparse
import yaml

from core.benchmark import execute
from core.comparator import compare
from core.reporter import generate_html_report
from utils import load_results, save_results, append_history, load_history

# ── CLI ──────────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(
    description="ESD Benchmark Pipeline — EBRAINS GSoC 2026 Demo"
)
parser.add_argument("--simulator", default=None, help="Simulator: nest | neuron | arbor")
parser.add_argument("--task",      default=None, help="Task: sort | matrix | network_sim | sleep")
parser.add_argument("--size",      default=None, help="Model size: small | medium | large")
parser.add_argument("--runs",      type=int, default=None, help="Number of repeated runs (default: 3)")
parser.add_argument("--report",    action="store_true", help="Generate HTML report")
args = parser.parse_args()

# ── Load config ───────────────────────────────────────────────────────────────
with open("config.yaml") as f:
    config = yaml.safe_load(f)

simulator  = args.simulator or config.get("simulator", "nest")
size       = args.size      or config.get("model_size", "medium")
runs       = args.runs      or config.get("runs", 3)
threshold  = config.get("regression_threshold", 10.0)

# Read hardware config — stored in results for traceability
hw_config  = config.get("hardware", {})
hw_target  = hw_config.get("target", "cpu")
hw_mpi     = hw_config.get("mpi_procs", 1)
hw_gpu     = hw_config.get("gpu", False)

# Pick default task for simulator if not specified
if args.task:
    task = args.task
else:
    sim_tasks = config.get("simulators", {}).get(simulator, {}).get("tasks", ["sort"])
    task = sim_tasks[0]

# ── Run benchmark ─────────────────────────────────────────────────────────────
print(f"\n🔬 Running [{simulator.upper()}] — task: {task}, size: {size}, runs: {runs}")
print(f"   Hardware: target={hw_target}, mpi_procs={hw_mpi}, gpu={hw_gpu}")
print("─" * 50)

metrics = execute(task, size, runs=runs)

# ── Compare — rolling average of last 5 runs as baseline ─────────────────────
history = load_history()
prev_runs = [
    h["time"] for h in history
    if h.get("simulator") == simulator
    and h.get("task") == task
    and h.get("size") == size
][-5:]  # last 5 matching runs

status, diff, is_regression = compare(prev_runs if prev_runs else None, metrics["time"], threshold=threshold)

# ── Save ──────────────────────────────────────────────────────────────────────
results = load_results()
prev_key = f"{simulator}:{task}:{size}"
results[prev_key] = metrics["time"]
save_results(results)

append_history({
    "simulator": simulator,
    "task": task,
    "size": size,
    "time": metrics["time"],
    "memory_mb": metrics["memory_mb"],
    "runs": runs,
    "hardware": {
        "target": hw_target,
        "mpi_procs": hw_mpi,
        "gpu": hw_gpu,
    },
})

# ── Output ────────────────────────────────────────────────────────────────────
print(f"\n{'='*50}")
print(f"  BENCHMARK RESULT — {simulator.upper()}")
print(f"{'='*50}")
print(f"  Task       : {task}")
print(f"  Size       : {size}")
print(f"  Runs       : {runs}")
print(f"  Hardware   : {hw_target} | MPI={hw_mpi} | GPU={hw_gpu}")
print(f"  Avg Time   : {metrics['time']:.4f} sec")
print(f"  Min / Max  : {metrics['min_time']:.4f}s / {metrics['max_time']:.4f}s")
print(f"  Memory     : {metrics['memory_mb']:.2f} MB")
baseline_label = f"avg of last {len(prev_runs)} runs" if prev_runs else "no history"
print(f"  vs Baseline: {diff:+.2f}%  {status}  ({baseline_label})")

if is_regression:
    print(f"\n  ⚠️  REGRESSION: exceeded {threshold}% threshold!")

print(f"{'='*50}\n")

# ── HTML Report ───────────────────────────────────────────────────────────────
if args.report:
    report_path = generate_html_report(
        metrics, status, diff, simulator, size, runs, history
    )
    print(f"📄 HTML report saved → {report_path}\n")