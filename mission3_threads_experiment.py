"""Mission 3 (Option 2): Can multiple threads make a program faster?

Compares sequential execution against multi-threaded execution (threading)
and multi-process execution (multiprocessing) across three workload types:
  1. CPU-bound heavy computation (pure Python arithmetic loop)
  2. CPU-bound tiny computation (isolates thread creation/join overhead)
  3. I/O-bound waiting task (simulates network/disk latency via time.sleep)

All runs execute locally and record wall-clock and CPU timings to CSV.
"""

import csv
import multiprocessing as mp
import os
import statistics
import threading
import time
from pathlib import Path
from typing import Callable


RESULTS_CSV = Path(__file__).resolve().parent / "results" / "mission3_results.csv"
NUM_WORKERS = 4
TRIALS = 5


def cpu_chunk(iterations: int) -> int:
    """Perform a deterministic pure-Python CPU-bound integer calculation."""
    total = 0
    for i in range(1, iterations + 1):
        total += (i * i) % 97
    return total


def io_chunk(delay_seconds: float) -> int:
    """Simulate a blocking I/O wait (e.g., disk or network response)."""
    time.sleep(delay_seconds)
    return 1


def run_sequential(fn: Callable, tasks: list) -> int:
    """Execute each task sequentially in the main thread."""
    return sum(fn(arg) for arg in tasks)


def run_threaded(fn: Callable, tasks: list) -> int:
    """Execute tasks concurrently using one Python Thread per task."""
    results = [0] * len(tasks)

    def worker(index: int, arg) -> None:
        results[index] = fn(arg)

    threads = [
        threading.Thread(target=worker, args=(idx, arg))
        for idx, arg in enumerate(tasks)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return sum(results)


def run_multiprocess(fn: Callable, tasks: list) -> int:
    """Execute tasks in parallel using separate OS processes."""
    ctx = mp.get_context("spawn")
    with ctx.Pool(processes=len(tasks)) as pool:
        results = pool.map(fn, tasks)
    return sum(results)


def benchmark(
    workload_name: str,
    mode: str,
    runner: Callable[[Callable, list], int],
    fn: Callable,
    tasks: list,
    trials: int = TRIALS,
) -> dict[str, object]:
    """Run multiple trials and measure wall-clock time and process CPU time."""
    wall_times: list[float] = []
    cpu_times: list[float] = []
    checksum = 0

    for _ in range(trials):
        t0 = time.perf_counter()
        c0 = time.process_time()
        checksum = runner(fn, tasks)
        c1 = time.process_time()
        t1 = time.perf_counter()
        wall_times.append(t1 - t0)
        cpu_times.append(c1 - c0)

    return {
        "workload": workload_name,
        "mode": mode,
        "workers": len(tasks) if mode != "sequential" else 1,
        "trials": trials,
        "mean_wall_s": round(statistics.mean(wall_times), 5),
        "stdev_wall_s": round(statistics.stdev(wall_times), 5),
        "min_wall_s": round(min(wall_times), 5),
        "max_wall_s": round(max(wall_times), 5),
        "mean_proc_cpu_s": round(statistics.mean(cpu_times), 5),
        "checksum": checksum,
    }


def main() -> None:
    """Run all experiment conditions, print a comparison table, and save CSV."""
    RESULTS_CSV.parent.mkdir(parents=True, exist_ok=True)
    print(f"Environment: local | Logical CPUs visible to Python: {os.cpu_count()}")
    print(f"Workers per concurrent run: {NUM_WORKERS} | Trials per condition: {TRIALS}\n")

    experiments = [
        ("CPU-heavy (4 x 2,000,000 iters)", cpu_chunk, [2_000_000] * NUM_WORKERS, True),
        ("CPU-tiny (4 x 1,000 iters)", cpu_chunk, [1_000] * NUM_WORKERS, False),
        ("IO-wait (4 x 0.15s sleep)", io_chunk, [0.15] * NUM_WORKERS, False),
    ]

    rows: list[dict[str, object]] = []
    for name, fn, tasks, include_mp in experiments:
        seq_row = benchmark(name, "sequential", run_sequential, fn, tasks)
        thr_row = benchmark(name, "threading", run_threaded, fn, tasks)
        seq_row["speedup_vs_seq"] = 1.0
        thr_row["speedup_vs_seq"] = round(
            seq_row["mean_wall_s"] / thr_row["mean_wall_s"], 3
        )
        rows.extend([seq_row, thr_row])

        if include_mp:
            mp_row = benchmark(name, "multiprocessing", run_multiprocess, fn, tasks)
            mp_row["speedup_vs_seq"] = round(
                seq_row["mean_wall_s"] / mp_row["mean_wall_s"], 3
            )
            rows.append(mp_row)

    # Verify equivalent outputs within each workload.
    for name, _, _, _ in experiments:
        checksums = {r["checksum"] for r in rows if r["workload"] == name}
        assert len(checksums) == 1, f"Mismatch in results for {name}: {checksums}"

    header = (
        f"{'Workload':<32} | {'Mode':<15} | {'Mean Wall (s)':>13} | "
        f"{'Stdev (s)':>9} | {'Proc CPU (s)':>12} | {'Speedup':>7}"
    )
    print(header)
    print("-" * len(header))
    for r in rows:
        print(
            f"{r['workload']:<32} | {r['mode']:<15} | {r['mean_wall_s']:>13.5f} | "
            f"{r['stdev_wall_s']:>9.5f} | {r['mean_proc_cpu_s']:>12.5f} | "
            f"{r['speedup_vs_seq']:>6.3f}x"
        )

    fieldnames = list(rows[0].keys())
    with RESULTS_CSV.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nSaved detailed results to: {RESULTS_CSV.name}")


if __name__ == "__main__":
    main()
