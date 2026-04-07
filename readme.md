# Tenstorrent Blackhole - Student Setup Guide

## Quick Start

### 1. Activate the shared TT environment
The installation script for Tenstorrent packages requires sudo. As a workaround, we've provided an environment with these packages pre-installed. You can activate it as follows:

```bash
source /opt/tenstorrent/tt_env/bin/activate
```

### 2. Verify device access

```bash
tt-smi
```

You should see both Blackhole cards listed with device info. Run this outside of Slurm; it will throw an error if used inside.
### 3. Submit a job via Slurm

To ensure fairness for everyone, we'll be using SLURM to manage the jobs. Please submit jobs via Slurm instead of running them directly.
You can submit a test job to slurm with the provided example job: `sbatch tt_job.sh`.
To create your own job, you can create a shell script. Use `#SBATCH` comments to define the job's resource demands. `gres=tt:1` allocates one Tenstorrent card for your job.
Run the shell script with `sbatch` to add it to the Slurm queue.

```bash
#!/bin/bash
#SBATCH --job-name=tt-test
#SBATCH --partition=student
#SBATCH --gres=tt:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --time=01:00:00

source /opt/tenstorrent/tt_env/bin/activate
python <your script>
```

### 4. Or run interactively

```bash
srun --partition=student --gres=tt:1 --cpus-per-task=8 --mem=128G --pty bash
```

---

## Installing Your Own Packages

The shared environment at `/opt/tenstorrent/tt_env/` is **read-only**. To install
your own packages while keeping access to all TT tools (tt-smi, tt-flash, pyluwen,
etc.), create a personal virtual environment layered on top.

### Create a personal environment

```bash
# Create a personal venv that inherits all TT packages
/opt/tenstorrent/tt_env/bin/python -m venv --system-site-packages ~/my_tt_env

# Activate YOUR env (not the shared one)
source ~/my_tt_env/bin/activate

# Verify TT packages are still available
tt-smi --version        # should print 5.0.0
python -c "import pyluwen; print('OK')"

# Install whatever you need -- goes to ~/my_tt_env only
pip install torch transformers numpy
```

**How it works:** `--system-site-packages` makes your venv inherit packages from
the shared TT env. Any `pip install` you run writes only to `~/my_tt_env/`,
leaving the shared environment untouched.

### Use your personal env in Slurm jobs

```bash
#!/bin/bash
#SBATCH --gres=tt:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --time=01:00:00

source ~/my_tt_env/bin/activate
python my_tt_program.py
```
---

## Resource Limits

| Resource            | Per Job  | Per User (across jobs) |
|---------------------|----------|------------------------|
| TT Blackhole cards  | 1        | 1                      |
| CPUs                | 8        | 16 (2 jobs max)        |
| RAM                 | 128 GB   | 256 GB                 |
| Walltime            | 4 hours  | --                     |
| Concurrent jobs     | --       | 2                      |

---

## Useful Commands

| Command                        | Description                        |
|--------------------------------|------------------------------------|
| `tt-smi`                       | Monitor TT device status           |
| `squeue`                       | View job queue                     |
| `squeue -u $USER`              | View your jobs                     |
| `scancel <job_id>`             | Cancel a job                       |
| `sinfo`                        | View partition/node status         |
| `sacct -j <job_id> --format=JobID,Elapsed,MaxRSS,State` | Job resource usage |

---

## Shared Environment Contents

The shared TT environment includes:

- **tt-smi** 5.0.0 -- device monitoring
- **tt-flash** 3.6.2 -- firmware management (admin only)
- **tt-umd** 0.9.4 -- userspace driver
- **pyluwen** 0.8.5 -- Python bindings for device access
- **Python** 3.10.12

---

## Troubleshooting

**tt-smi shows no devices**
- Make sure you are on sprc00 (devices are only on this node).
- Check with `ls /dev/tenstorrent/`.

**Job stuck in queue (PD state)**
- Both TT cards may be in use. Check with `squeue`.
- You may have hit your concurrent job limit (max 2).

**"ModuleNotFoundError" for a TT package**
- Make sure you activated the correct environment.
- If using a personal venv, ensure it was created with `--system-site-packages`.
