#!/bin/bash
# docs/19 ablation of the backup feasibility condition on DIAG3 seeds 5071-5100 (resumable), local information, 3 replicates
cd "$(dirname "$0")"; PY=${PY:-/tmp/ns3probe/v/bin/python}
for WL in mf96 mf144 mf24; do
  $PY suite19.py --name abl --seeds 5071-5100 --workloads $WL --info local --workers 2 --reps 0,1,2 --strategies "lt3:ph,lt3:wr,lt3:wd"
done
echo ABL19_DONE
