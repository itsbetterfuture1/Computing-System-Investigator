# The Computing Systems Investigator — Project & Artefacts

Local investigation project for **Computing Systems (BSc 1st Semester – Data Science & AI)** conducted on an Apple MacBook Air (M1, 2020) running macOS 15.6.1 (`arm64`) with Python 3.9.6.

## Files

- `mission1_profile.sh` — Collects non-sensitive hardware, OS, memory, storage, and network interface names locally.
- `mission2_task.py` — Everyday Python data-processing task (generates, writes, reads, sorts, and summarizes 300,000 synthetic CSV rows) while recording `resource.getrusage`, `vm_stat`, load average, and disk space across `BEFORE`, `DURING`, and `AFTER` stages.
- `observe_mission2.sh` — Runs Mission 1 and Mission 2 (with `/usr/bin/time -l` and `On closing` checks) and saves outputs to `results/`.
- `mission3_threads_experiment.py` — **Mission 3 (Option 2) Working Artefact**: benchmarks `sequential`, `threading` (4 threads), and `multiprocessing` (4 processes) across CPU-heavy, CPU-tiny, and I/O-wait workloads over 5 trials each, verifying equivalent checksums and saving `results/mission3_results.csv`.
- `Computing_Systems_Investigator_Report.md` — Consolidated assignment report (ready to personalize with your Name & Roll Number and convert to Word/PDF).
- `results/` — Captured genuine outputs (`mission1_system_info.txt`, `mission2_observations.txt`, `mission3_output.txt`, `mission3_results.csv`, `sample_summary.txt`).

## How to Reproduce Locally

```zsh
# 1. Mission 1 & Mission 2
zsh observe_mission2.sh

# 2. Mission 3 (Option 2 — Threading vs Sequential vs Multiprocessing)
python3 mission3_threads_experiment.py
```

## Optional: Publish Source Code to GitHub

1. Create a new **public** repository on GitHub.
2. Inside this folder, run:
   ```zsh
   git init
   git add README.md mission1_profile.sh mission2_task.py observe_mission2.sh mission3_threads_experiment.py results/mission3_results.csv
   git commit -m "Add Computing Systems Investigator scripts and benchmark results"
   git branch -M main
   git remote add origin <YOUR_PUBLIC_GITHUB_REPO_URL>
   git push -u origin main
   ```
