#!/bin/bash
# resumable: rerun to continue; each suite skips finished (tag, seed) tasks
cd "$(dirname "$0")"
for s in service select mac ctrlprio overhead; do python3 -W ignore experiments/ctrl_suites.py $s; done
