#!/bin/bash
# docs/17 TEST phase: one suite at a time (never overlap invocations).  TEST seeds 5011-5030 only.  Resumable.
cd "$(dirname "$0")"
PY=${PY:-/tmp/ns3probe/v/bin/python}
$PY suite17.py --name b1_paced --seeds 5011-5030 --strategies primary_only,lifetime_rule,always_copy,rand_A,adm_pace_A,fixpace@A,rand_B,adm_pace_B,fixpace@B --workloads single,bg64,bg128 --info oracle
$PY suite17.py --name b2_mf --seeds 5011-5030 --strategies primary_only,lifetime_rule,always_copy,rand@b1,rand@b3,pf@b1,pf@b3,rapid@b1,rapid@b3,cond@b1,cond@b3 --workloads mf24,mf96,mf144 --info oracle
$PY suite17.py --name b2_mf --seeds 5011-5030 --strategies primary_only,lifetime_rule,always_copy,rand@b1,rand@b3,rapid@b1,rapid@b3,cond@b1,cond@b3 --workloads mf24,mf96,mf144 --info local
$PY suite17.py --name b3_period --seeds 5011-5030 --strategies primary_only,lifetime_rule,cond@b3 --workloads mf96 --info local1,local4
echo ALL_DONE
