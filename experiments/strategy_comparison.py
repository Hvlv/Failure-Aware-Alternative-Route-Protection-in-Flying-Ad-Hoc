"""Six-strategy comparison under identical external conditions (supervisor: same conditions for all strategies,
report results regardless of which strategy wins).  Every task = one (seed, scenario variant): the external
conditions are built ONCE (mobility trace, foreground messages, replication background, Hello schedule,
backoff table) and all six strategies are run on them.

Scenario labels: LIT-REF = literature-based foreground rate (0.5 msg/s here; JarmRout 1-3 pkt/s per flow) without
background; STRESS = designed by us (replication-based background r copies per foreground message).

Suites (predeclared before running; calibration seeds 1-10 only, 120 s traffic window):
  main      info=hello, delayModel=backlog, deadline 2 s, r in {0,16,64,256}, collisions off and on
  deadline  info=hello, collisions on, r in {0,64,256}, deadline in {0.05,0.1,0.25,0.5,1,2} s
  info      collisions on, r in {0,64}, deadline in {0.25,2}, info in {oracle,rreq}  (hello is in main/deadline)
  policy    hello, collisions on, r in {0,64}, deadline in {0.25,2}: noRoute wait / primary feasible_first
  delay     hello, collisions on, r in {64,256}: delayModel unloaded
  budget    hello, collisions on, r in {0,64,256}, deadline 0.25: always_copy/others capped at the proposed rule's extra hops
Usage: python strategy_comparison.py SUITE [OUTDIR]"""
import sys, os, csv, time, json
ROOT = os.environ.get("FANET_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from concurrent.futures import ProcessPoolExecutor
from fanet.config import Config
from fanet.runner import prepare, with_cfg, run_strategy
from fanet.strategies import STRATEGIES

SEEDS = list(range(1, 11)); WINDOW = 120.0
DEADLINES = [0.05, 0.1, 0.25, 0.5, 1.0, 2.0]


def variants(suite):
    """yield dicts: r, coll, plus decision settings (cfg overrides)."""
    v = []
    if suite == "main":
        for coll in (False, True):
            for r in (0, 16, 64, 256):
                v.append(dict(r=r, coll=coll, over=dict(infoModel="hello", messageDeadline=2.0)))
    elif suite == "deadline":
        for r in (0, 64, 256):
            for dl in DEADLINES:
                v.append(dict(r=r, coll=True, over=dict(infoModel="hello", messageDeadline=dl)))
    elif suite == "info":
        for r in (0, 64):
            for dl in (0.25, 2.0):
                for im in ("oracle", "rreq"):
                    v.append(dict(r=r, coll=True, over=dict(infoModel=im, messageDeadline=dl)))
    elif suite == "policy":
        for r in (0, 64):
            for dl in (0.25, 2.0):
                v.append(dict(r=r, coll=True, over=dict(infoModel="hello", messageDeadline=dl, noRoutePolicy="wait")))
                v.append(dict(r=r, coll=True, over=dict(infoModel="hello", messageDeadline=dl, primaryPolicy="feasible_first")))
                v.append(dict(r=r, coll=True, over=dict(infoModel="rreq", messageDeadline=dl, noRoutePolicy="wait")))
    elif suite == "delay":
        for r in (64, 256):
            v.append(dict(r=r, coll=True, over=dict(infoModel="hello", messageDeadline=2.0, delayModel="unloaded")))
    elif suite == "budget":
        for r in (0, 64, 256):
            v.append(dict(r=r, coll=True, over=dict(infoModel="hello", messageDeadline=0.25), budget=True))
    elif suite == "theta":
        for th in (0.0, 0.5, 1.0, 2.0, 5.0):
            v.append(dict(r=64, coll=True, over=dict(infoModel="hello", messageDeadline=0.25, mobilityThreshold=th)))
    else:
        raise ValueError(suite)
    return v


def planned_hops(rows):
    return sum(len(r["B"].split("-")) - 1 for r in rows if r["copy"])


def task(a):
    suite, seed, var = a
    max_dl = max(var["over"].get("messageDeadline", 2.0), 2.0)
    base = Config(seed=seed, collisions=var["coll"], messageDeadline=max_dl, tieBreak=os.environ.get("FANET_TIE", "random"))       # trace long enough for every deadline
    ex = prepare(base, 2.0, WINDOW, var["r"], "burst")
    ex = with_cfg(ex, **var["over"])
    out_s, out_m = [], []
    budget = None
    order = ["lifetime_rule"] + [s for s in STRATEGIES if s != "lifetime_rule"] if var.get("budget") else STRATEGIES
    for st in order:
        e = ex
        if var.get("budget") and st not in ("primary_only", "lifetime_rule"):
            e = with_cfg(ex, extraBudget=budget)
        t = time.time()
        s, rows = run_strategy(e, st, True)
        if var.get("budget") and st == "lifetime_rule":
            budget = planned_hops(rows)
        s.update(suite=suite, scenario="LIT-REF" if var["r"] == 0 else "STRESS", rParam=var["r"],
                 budgetHops=(budget if var.get("budget") else -1), runSeconds=round(time.time() - t, 1))
        for r_ in rows:
            r_.update(suite=suite, strategy=st, seed=seed, rParam=var["r"], collisions=var["coll"],
                      infoModel=e["cfg"].infoModel, deadline=e["cfg"].messageDeadline,
                      noRoutePolicy=e["cfg"].noRoutePolicy, primaryPolicy=e["cfg"].primaryPolicy,
                      delayModel=e["cfg"].delayModel, theta=e["cfg"].mobilityThreshold)
        out_s.append(s); out_m += rows
    return out_s, out_m


def write(path, rows, state):
    if not rows: return
    first = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=state.setdefault(path, list(rows[0])), extrasaction="ignore")
        if first: w.writeheader()
        for r in rows: w.writerow(r)


if __name__ == "__main__":
    suite = sys.argv[1]
    OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "runs", "strategy_" + suite)
    os.makedirs(OUT, exist_ok=True)
    tasks = [(suite, s, v) for v in variants(suite) for s in SEEDS]
    json.dump(dict(suite=suite, seeds=SEEDS, window=WINDOW, deadlines=DEADLINES, variants=[{k: v[k] for k in v} for v in variants(suite)]),
              open(os.path.join(OUT, "design.json"), "w"), indent=1)
    state = {}
    # resume: a task is done when all six strategies are in summary.csv (messages are written before the summary)
    done = {}
    sp = os.path.join(OUT, "summary.csv")
    if os.path.exists(sp):
        for r_ in csv.DictReader(open(sp)):
            k = (int(r_["rParam"]), r_["collisions"] == "True", r_["infoModel"], float(r_["deadline"]), r_["noRoutePolicy"],
                 r_["primaryPolicy"], r_["delayModel"], float(r_["theta"]), int(r_["seed"]))
            done[k] = done.get(k, 0) + 1
    def key(var, seed):
        o = var["over"]; d0 = Config()
        return (var["r"], var["coll"], o.get("infoModel", d0.infoModel), float(o.get("messageDeadline", d0.messageDeadline)),
                o.get("noRoutePolicy", d0.noRoutePolicy), o.get("primaryPolicy", d0.primaryPolicy),
                o.get("delayModel", d0.delayModel), float(o.get("mobilityThreshold", d0.mobilityThreshold)), seed)
    tasks = [t for t in tasks if done.get(key(t[2], t[1]), 0) < len(STRATEGIES)]
    print("tasks to run:", len(tasks), flush=True)
    with ProcessPoolExecutor(int(os.environ.get("FANET_WORKERS", "2"))) as ex:
        for i, (ss, mm) in enumerate(ex.map(task, tasks)):
            write(os.path.join(OUT, "messages.csv"), mm, state); write(os.path.join(OUT, "summary.csv"), ss, state)
            print(i + 1, "/", len(tasks), ss[0]["rParam"], ss[0]["collisions"], ss[0]["infoModel"], ss[0]["deadline"], ss[0]["seed"], flush=True)
    print("DONE")
