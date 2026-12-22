#!/bin/bash
# docs/18 amendments A2/A3 (after run_test2.sh): FIT2 runs of the T variants -> matched random controls R1b/R2b, then TEST2 controls and replicates 1-2
cd "$(dirname "$0")"; PY=${PY:-/tmp/ns3probe/v/bin/python}
[ -n "$NOWAIT" ] || while ! grep -q TEST2_DONE /tmp/test2.log; do sleep 20; done   # NOWAIT=1: run directly after run_test2.sh (notebook)
$PY suite18.py --name fit2 --seeds 5031-5040 --strategies lt2:th1:T,lt2:th0:T --workloads single,mf24,mf96,mf144 --info local --workers 2
$PY fit18.py rand_b
for WL in mf96 mf144 mf24 single; do
  $PY suite18.py --name test2 --seeds 5041-5070 --workloads $WL --info local --workers 2 --strategies "lt2:th1:R1b@$WL,lt2:th0:R2b@$WL"
done
for WL in mf96 mf144 mf24; do
  $PY suite18.py --name test2 --seeds 5041-5070 --workloads $WL --info local --workers 2 --reps 1,2 --strategies "primary_only,lifetime_rule,lt2:th0:none,lt2:th1:T,lt2:th0:T,lt2:th1:R1b@$WL,lt2:th0:R2b@$WL"
done
echo TEST2B_DONE
