# ESD Benchmark Pipeline Demo

> A prototype benchmarking framework inspired by the EBRAINS Software Distribution (ESD) performance verification system — built as a GSoC 2026 demo for Project #37.

---

## Overview

The EBRAINS Software Distribution (ESD) hosts tools for computational neuroscience across heterogeneous hardware — CPUs, GPUs, and HPC clusters. This project demonstrates a **unified, parameterized benchmarking pipeline** capable of:

- Running configurable benchmarks for multiple neural simulators (NEST, NEURON, Arbor)
- Averaging results across multiple runs for statistical reliability
- Detecting performance regressions against previous baselines
- Generating structured JSON results and HTML reports

---

## Project Structure

```
benchmark-pipeline-demo/
│
├── run.py                  # Main CLI entry point
├── tasks.py                # Benchmark workloads (sort, matrix, network_sim)
├── utils.py                # I/O helpers (load/save results, history)
├── config.yaml             # Simulator & benchmark configuration
├── requirements.txt
│
├── core/
│   ├── benchmark.py        # Multi-run executor with timing + memory
│   ├── comparator.py       # Regression detection with threshold
│   └── reporter.py         # HTML report generator
│
├── data/
│   └── history.json        # Persistent run history
│
└── reports/
    └── report_<sim>_<ts>.html   # Generated HTML reports
```

---

## Quickstart

```bash
pip install -r requirements.txt

# Run with config defaults
python run.py

# Run specific simulator + task + size
python run.py --simulator nest --task network_sim --size medium

# Run with 5 repetitions and generate HTML report
python run.py --simulator arbor --task matrix --size large --runs 5 --report
```

---

## Configuration

`config.yaml` controls defaults and per-simulator task mappings:

```yaml
simulator: nest
model_size: medium
runs: 3
regression_threshold: 10.0   # warn if >10% slower than previous run

simulators:
  nest:
    tasks: [network_sim, sort, sleep]
  neuron:
    tasks: [matrix, sort, sleep]
  arbor:
    tasks: [matrix, network_sim, sleep]

hardware:
  target: cpu
  mpi_procs: 1
  gpu: false
```

---

## Example Output

```
🔬 Running [NEST] — task: network_sim, size: medium, runs: 3
──────────────────────────────────────────────────
==================================================
  BENCHMARK RESULT — NEST
==================================================
  Task       : network_sim
  Size       : medium
  Runs       : 3
  Avg Time   : 1.8423 sec
  Min / Max  : 1.8211s / 1.8704s
  Memory     : 1.24 MB
  vs Last    : -5.31%  ✅ Faster
==================================================

📄 HTML report saved → reports/report_nest_20260328_120000.html
```

---

## Benchmark Tasks

| Task | Description | Simulates |
|---|---|---|
| `network_sim` | Leaky integrate-and-fire neuron network | NEST / Arbor |
| `matrix` | Dense matrix multiplication | NEURON / Arbor |
| `sort` | Large array sort | General CPU |
| `sleep` | Timed sleep | Baseline / latency |

Model sizes: `small`, `medium`, `large` — scale neuron count, array size, and matrix dimension.

---

## Regression Detection

If the current run is more than `regression_threshold`% slower than the previous baseline, the pipeline raises a warning:

```
⚠️  REGRESSION: exceeded 10.0% threshold!
```

This mirrors CI-style performance gating used in HPC pipelines.

---

## HTML Reports

Run with `--report` to generate a self-contained HTML dashboard in `reports/`. Includes:
- Summary metrics cards
- Per-run timing breakdown
- Historical run table for that simulator

---

## Extensibility

This prototype is designed to extend to real ESD scenarios:

| Current (Demo) | Real ESD Target |
|---|---|
| Mock network simulation | Actual NEST / NEURON / Arbor executables |
| Local execution | SLURM job submission |
| CPU timing | GPU profiling via NVIDIA tools |
| JSON history | Database / InfluxDB backend |
| HTML report | Grafana dashboard integration |
| Single node | Multi-node MPI benchmark (OSU Micro-Benchmarks) |

---

## Relevance to GSoC Project #37

This demo addresses the core technical objectives of the EBRAINS project:

- ✅ **Unified benchmark framework** — single runner for NEST, NEURON, Arbor
- ✅ **Parameterized configuration** — YAML-driven model size, hardware targets, run counts
- ✅ **Performance regression detection** — threshold-based comparison against baselines
- ✅ **Structured reporting** — JSON results + HTML reports
- 🔜 **SLURM integration** — job script generation (planned for GSoC)
- 🔜 **Spack package hooks** — benchmark triggers from spack package descriptions
- 🔜 **OSU Micro-Benchmarks / nccl-test** — MPI and multi-GPU profiling

---

## Author

**Vikas K** — CSE Final Year, MVJ College of Engineering, Bengaluru  
GitHub: [github.com/vikask011](https://github.com/vikask011)  
