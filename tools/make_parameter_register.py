"""Regenerate docs/04_parameter_register.csv from PARAM_REGISTRY (single source) plus experiment-design parameters."""
import sys, os, csv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dataclasses import asdict
from fanet.config import Config, PARAM_REGISTRY

cfg = asdict(Config())
rows = []
for k, (tag, unit, src, why) in PARAM_REGISTRY.items():
    rows.append([k, cfg.get(k, ""), unit, tag, src, why])
extra = [
 ["bgReplicationLevel_r", "grid 0,16,64,256,512", "copies/message", "IMPL", "none: STRESS design", "replication-based background traffic, identical for all strategies; copies follow routes of the backup pool of the TRUE graph"],
 ["bgSpread", "burst | uniform | random", "-", "IMPL", "none: STRESS design", "start times of the r copies: all at generation time (burst), evenly over the next message interval (uniform), random over it (random); the burstiness experiment tests which one drives congestion"],
 ["fgMessageInterval", "2.0 (LIT-REF side) / grid", "s", "IMPL", "LIT-REF: JarmRout CBR 1-3 pkt/s per flow; QTAR 2 Mbps CBR", "axis A of the congestion design"],
 ["deadlineGrid", "0.05,0.1,0.25,0.5,1,2", "s", "CAL", "none", "predeclared, identical for all strategies, fixed before the final runs; 2 s is the T0 value"],
 ["thetaMGrid", "0,0.5,1,2,5", "s", "CAL", "none; pilot 1 s", "swept on calibration seeds, then frozen"],
 ["helloMaxInterval", "tau x linkCap = 15", "s", "IMPL", "derived: QTAR interval rule with the Predictive-Q-Dual 30 s cap", "isolated or slow-relative-motion nodes beacon at most this rarely"],
 ["rreqSearchTime", "2 x hops(dest) x hop_mean", "s", "IMPL", "JarmRout names a wait time; its value was not recorded here, so none is used", "flood/reply air time is analytic (not injected into the simulator), optimistic under load"],
 ["hopMean", "txTime + mean first access delay", "s", "IMPL", "derived", "predicted unloaded hop time; backlog model adds sender backlog x hopMean"],
 ["linkDisseminationToSource", "instantaneous, lossless", "-", "IMPL", "none", "optimistic simplification of how Hello reports reach the source; Hello air time not injected"],
 ["calibrationSeeds", "1-10", "list", "IMPL", "protocol", "development and calibration only"],
 ["regressionSeeds", "9001-9100", "list", "IMPL", "protocol", "validation of the port; never used for tuning"],
 ["finalSeeds", "to be drawn from 1001-1030, unused", "list", "IMPL", "protocol", "30 new seeds, untouched until the design is frozen"],
 ["trafficWindow", "120", "s", "IMPL", "none (JarmRout 3000 s; Dong 2026 50 s)", "experiments now use the full 120 s window (the first sweep used 10 s)"],
]
rows += extra
with open(os.path.join(ROOT, "docs", "04_parameter_register.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["parameter", "value", "unit", "tag", "source_and_exact_location", "justification_or_status"]); w.writerows(rows)
print(len(rows), "rows")
