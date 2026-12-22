"""Controlled burstiness experiment (supervisor point 7: test the explanation, do not assume it).
Question: at the SAME mean offered load, does the queueing/collision damage of replication-based background
traffic come from copies being injected simultaneously (burst) rather than from the load itself?
Arms (primary-only foreground, 120 s, calibration seeds 1-10, collision model off and on):
  burst    : r copies per foreground message start together at the generation time
  uniform  : the same r copies per message spread evenly over the following message interval
  random   : same copies, start times uniform random over the interval (stream 4)
  A-match  : no background; the foreground interval is shortened so the offered packet rate equals the
             burst arm (the original Axis A)
Routes of background copies are recomputed on the true graph at each copy's own start time in all arms.
Usage: python burstiness.py [OUTDIR] ; env FANET_WORKERS (default 2)."""
import sys, os, csv, time
ROOT = os.environ.get("FANET_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from concurrent.futures import ProcessPoolExecutor
from fanet.config import Config
from fanet.runner import prepare, run_strategy

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "runs", "burstiness")
SEEDS = list(range(1, 11)); WINDOW = 120.0
RS = [16, 64, 256, 512]
ARMS = os.environ.get("BURST_ARMS", "burst,uniform,random,Amatch").split(",")
TIE = os.environ.get("FANET_TIE", "random")     # tie-break of same-instant packets: bg_first | fg_first | random


def task(a):
    seed, coll, r, arm = a
    cfg = Config(seed=seed, collisions=coll, tieBreak=TIE)
    t = time.time()
    if arm == "Amatch":
        nfg = int(WINDOW / 2.0) + 1
        lam = (nfg * (1 + r)) / WINDOW
        ex = prepare(cfg, 1.0 / lam, WINDOW, 0, "burst")
    else:
        ex = prepare(cfg, 2.0, WINDOW, r, arm)
    s, _ = run_strategy(ex, "primary_only", False)
    s.update(arm=arm, rParam=r, tie=TIE, offeredPktPerS=(s["nMsgs"] + s["bgJobs"]) / WINDOW, runSeconds=round(time.time() - t, 1))
    return s


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "results.csv")
    done = set()
    if os.path.exists(path):
        for row in csv.DictReader(open(path)):
            done.add((int(row["seed"]), row["collisions"] == "True", int(row["rParam"]), row["arm"]))
    jobs = [(s, c, r, arm) for r in RS for arm in ARMS for c in (False, True) for s in SEEDS if (s, c, r, arm) not in done]
    # slowest (largest r) last so partial results are usable early
    with open(path, "a", newline="") as f, ProcessPoolExecutor(int(os.environ.get("FANET_WORKERS", "2"))) as ex:
        w = None
        for s in ex.map(task, jobs):
            if w is None:
                w = csv.DictWriter(f, fieldnames=list(s))
                if not done: w.writeheader()
            w.writerow(s); f.flush()
            print(s["arm"], s["rParam"], s["collisions"], s["seed"], round(s["TDR"], 3), s["runSeconds"], flush=True)
    print("DONE")
