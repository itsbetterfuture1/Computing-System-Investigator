"""Mission 2: Follow a Computing Task.

Performs a repeatable everyday data-processing task (generating, writing,
reading, sorting, and summarizing a synthetic sensor dataset) while recording
process-level and OS-level resource metrics at Before, During, and After stages.
"""

import csv
import gc
import os
import random
import resource
import subprocess
import time
from pathlib import Path


RESULTS_DIR = Path(__file__).resolve().parent / "results"
DATA_FILE = RESULTS_DIR / "sample_sensor_data.csv"
SUMMARY_FILE = RESULTS_DIR / "sample_summary.txt"


def parse_vm_stat() -> dict[str, int]:
    """Read key page counts from macOS vm_stat output."""
    out = subprocess.check_output(["vm_stat"], text=True)
    metrics: dict[str, int] = {}
    for line in out.splitlines():
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        cleaned = val.strip().rstrip(".")
        if cleaned.isdigit():
            metrics[key.strip()] = int(cleaned)
    return metrics


def read_snapshot(stage: str) -> dict[str, object]:
    """Capture non-sensitive process and OS memory/load indicators."""
    usage = resource.getrusage(resource.RUSAGE_SELF)
    vm = parse_vm_stat()
    load1, load5, load15 = os.getloadavg()
    disk = os.statvfs(RESULTS_DIR)
    avail_mb = (disk.f_bavail * disk.f_frsize) / (1024 * 1024)
    return {
        "stage": stage,
        "wall_time": time.perf_counter(),
        "user_cpu_s": round(usage.ru_utime, 4),
        "sys_cpu_s": round(usage.ru_stime, 4),
        "max_rss_mb": round(usage.ru_maxrss / (1024 * 1024), 2),
        "minor_faults": usage.ru_minflt,
        "major_faults": usage.ru_majflt,
        "vol_ctx_sw": usage.ru_nvcsw,
        "invol_ctx_sw": usage.ru_nivcsw,
        "load_1m": round(load1, 2),
        "vm_free_pages": vm.get("Pages free", -1),
        "vm_active_pages": vm.get("Pages active", -1),
        "vm_compressed_pages": vm.get("Pages occupied by compressor", -1),
        "disk_avail_mb": round(avail_mb, 2),
    }


def format_snapshot(snap: dict[str, object]) -> str:
    """Format a stage snapshot as a concise readable summary."""
    return (
        f"[{snap['stage']}] "
        f"user_cpu={snap['user_cpu_s']}s, sys_cpu={snap['sys_cpu_s']}s, "
        f"max_rss={snap['max_rss_mb']} MB, "
        f"minflt={snap['minor_faults']}, majflt={snap['major_faults']}, "
        f"ctx_sw=(vol:{snap['vol_ctx_sw']}, invol:{snap['invol_ctx_sw']}), "
        f"load_1m={snap['load_1m']}, "
        f"vm_pages(free:{snap['vm_free_pages']}, active:{snap['vm_active_pages']}, "
        f"comp:{snap['vm_compressed_pages']}), "
        f"disk_avail={snap['disk_avail_mb']} MB"
    )


def run_task(row_count: int = 300_000) -> None:
    """Execute the synthetic CSV generation, sorting, and summary task."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)

    before = read_snapshot("BEFORE")
    print(format_snapshot(before))

    # Generate synthetic sensor records and write them to CSV on SSD.
    records = [
        (i, f"sensor_{i % 16:02d}", round(20.0 + rng.uniform(-5.0, 15.0), 3))
        for i in range(row_count)
    ]
    with DATA_FILE.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["record_id", "sensor_id", "temperature_c"])
        writer.writerows(records)

    # Read back, sort by temperature descending, and compute averages.
    loaded: list[tuple[int, str, float]] = []
    with DATA_FILE.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        next(reader)  # skip header
        for row in reader:
            loaded.append((int(row[0]), row[1], float(row[2])))

    loaded.sort(key=lambda item: item[2], reverse=True)
    avg_temp = sum(item[2] for item in loaded) / len(loaded)

    during = read_snapshot("DURING")
    print(format_snapshot(during))

    SUMMARY_FILE.write_text(
        f"Processed rows: {len(loaded)}\n"
        f"Average temperature (C): {avg_temp:.3f}\n"
        f"Max temperature (C): {loaded[0][2]:.3f}\n"
        f"Min temperature (C): {loaded[-1][2]:.3f}\n",
        encoding="utf-8",
    )

    # Release large lists and allow system state to settle briefly.
    del records
    del loaded
    gc.collect()
    time.sleep(1.0)

    after = read_snapshot("AFTER")
    print(format_snapshot(after))
    print(f"Created CSV size: {DATA_FILE.stat().st_size / (1024 * 1024):.2f} MB")


if __name__ == "__main__":
    run_task()
