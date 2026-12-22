"""Exploratory congestion sweep on calibration seeds (strategy-independent: foreground primaries only
plus identical background copies).  Axis A: foreground message interval.  Axis B: replication-based
background copies per foreground message at the LIT-REF foreground rate.  Collision model off and on.
Rows are appended to the CSV as they finish."""
import sys, os, csv, time, json
ROOT = os.environ.get("FANET_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from fanet.config import Config
from fanet.stress import run_primary_only

OUT = os.environ.get("FANET_OUT") or os.path.join(ROOT, "runs", "stress_primary_only")
os.makedirs(OUT, exist_ok=True)
SEEDS = [1, 2, 3]
WINDOW = 10.0
A = [2.0, 1.0, 0.5, 0.333, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.004, 0.003, 0.0025, 0.002, 0.0015]
B = [0, 1, 4, 16, 64, 256, 512, 1024]
grid = [("A", itv, 0) for itv in A] + [("B", 2.0, r) for r in B if r > 0]
cfg0 = Config()
open(os.path.join(OUT, "config.json"), "w").write(cfg0.to_json())
json.dump(dict(window=WINDOW, seeds=SEEDS, axisA_intervals=A, axisB_r=B), open(os.path.join(OUT, "grid.json"), "w"))
path = os.path.join(OUT, "results.csv"); first = not os.path.exists(path)
with open(path, "a", newline="") as f:
    w = None
    for axis, itv, r in grid:
        for coll in (False, True):
            for s in SEEDS:
                scen = "LIT-REF" if (r == 0 and itv >= 0.333) else "STRESS"
                t = time.time()
                row = run_primary_only(cfg0.replace(seed=s, collisions=coll), itv, r, WINDOW, scen)
                row.update(axis=axis, runSeconds=round(time.time() - t, 1))
                if w is None:
                    w = csv.DictWriter(f, fieldnames=list(row)); 
                    if first: w.writeheader()
                w.writerow(row); f.flush()
                print(axis, itv, r, coll, s, scen, round(time.time() - t, 1), "s", flush=True)
print("DONE")
