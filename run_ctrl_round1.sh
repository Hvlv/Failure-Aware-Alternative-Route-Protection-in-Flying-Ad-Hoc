#!/bin/bash
# resumable: rerun to continue; each suite skips finished (tag, seed) tasks
cd "$(dirname "$0")"
python3 -W ignore experiments/ctrl_suites.py info_channel
python3 -W ignore experiments/ctrl_suites.py queue_info
FANET_STRATS=primary_only,lifetime_rule,always_copy python3 -W ignore experiments/ctrl_suites.py queue_flows
python3 -W ignore experiments/ctrl_suites.py noroute
