#!/bin/bash
# docs/18 one-shot evaluation on TEST2 seeds 5041-5070 (resumable).  Calibration file ns3env/models18/lt2_cal.json must come from fit18.py (FIT2 only).
cd "$(dirname "$0")"; PY=${PY:-/tmp/ns3probe/v/bin/python}
for WL in mf96 mf144 mf24 single; do
  R1="lt2:th1:R1@$WL"; R2="lt2:th0:R2@$WL"
  $PY suite18.py --name test2 --seeds 5041-5070 --workloads $WL --info local --workers 2 \
     --strategies "primary_only,always_copy,lifetime_rule,lt2:th0.5:none,lt2:th0:none,lt2:th1:T,lt2:th0:T,lt2:th1:E,lt2:th1:Y,$R1,$R2"
done
echo TEST2_DONE
