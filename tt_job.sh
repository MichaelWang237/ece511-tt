#!/bin/bash
#SBATCH --job-name=tt-hello
#SBATCH --partition=student
#SBATCH --gres=tt:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=00:01:00
#SBATCH --output=tt-hello-%j.out

source /opt/tenstorrent/tt_env/bin/activate
python ~/ece511_tt/tt_hello.py > hello.out
python ~/ece511_tt/tt_demo.py > demo.out
