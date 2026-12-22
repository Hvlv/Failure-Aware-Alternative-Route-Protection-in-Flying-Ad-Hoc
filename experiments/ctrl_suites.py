"""Control-plane suites (second round).  Every task = (tag, seed): the external conditions (mobility trace, foreground
messages, background, backoff table) are built ONCE and all six strategies run on them.  Resumable: a task is done
when its tag and seed have all six strategies in summary.csv.  Calibration seeds 1-10 only (final seeds 1001-1030 are
never touched), 120 s traffic window, collisions on unless the tag says otherwise.

Suites (predeclared before running):
  info_channel  items 1+3: information model {oracle, hello, hello_ch, rreq_ch} x load {r=0, r=64} x replica timing
                {at_gen (independent background), after_discovery (replicas need the route), prebuilt (legacy, r=64)}
  queue_info    item 2: queueInfo {ideal, delayed 0.1/0.5/1 s, local, table, none, unloaded} on hello_ch, r=64 burst-at-source
  queue_flows   item 2 again with independent flows (random src/dst pairs) so that relay queues matter: FANET_STRATS=primary_only,lifetime_rule,always_copy
  noroute       item 6: noRoutePolicy {fail, wait} x info {hello, hello_ch, rreq_ch}, r in {0,64}, deadline 2 s
  mac           item 7: sensitivity of MAC settings: radioRate {2, 3, 6 Mbit/s}, phyOverhead {0, 40 us}, ifs {0, 58 us}
  ctrlprio      control packets FIFO vs high priority (hello_ch and rreq_ch, r in {0,64})
  service       diagnostic: serviceScale {1,2,4,8} x replica timing on the oracle information model (tests the under-predicted service time hypothesis)
  select        diagnostic: forceTrigger (every primary treated as at risk) to compare the backup SELECTION rules of LT/ND/SS/BR on all messages
  overhead      injectCtrl: Hello load on the channel while the decision uses the analytic hello model (isolates overhead)
Usage: python ctrl_suites.py SUITE [OUTDIR]     (env FANET_WORKERS, default 2; FANET_MAXSEC stops after that many seconds)"""
import sys, os, csv, time, json, gzip, re
ROOT = os.environ.get("FANET_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from concurrent.futures import ProcessPoolExecutor
from fanet.config import Config
from fanet.runner import prepare, with_cfg, run_strategy
from fanet.strategies import STRATEGIES

SEEDS = list(range(1, 11)); WINDOW = 120.0


def V(tag, r, **over):
    return dict(tag=tag, r=r, coll=over.pop("collisions", True), over=over)


def variants(suite):
    v = []
    if suite == "info_channel":
        for im in ("oracle", "hello", "hello_ch", "rreq_ch"):
            v.append(V(f"{im}|r0", 0, infoModel=im, replicaTiming="at_gen"))
            for rt in ("at_gen", "after_discovery", "prebuilt"):
                v.append(V(f"{im}|r64|{rt}", 64, infoModel=im, replicaTiming=rt))
    elif suite == "queue_info":
        for r in (64,):
            qs = [("ideal", {}), ("delayed0.1", dict(queueInfo="delayed", queueAge=0.1)),
                  ("delayed0.5", dict(queueInfo="delayed", queueAge=0.5)), ("delayed1", dict(queueInfo="delayed", queueAge=1.0)),
                  ("local", dict(queueInfo="local")), ("table", dict(queueInfo="table")), ("none", dict(queueInfo="none")),
                  ("unloaded", dict(delayModel="unloaded"))]
            for name, o in qs:
                if r == 256 and name not in ("ideal", "local", "none", "unloaded"):
                    continue                              # r=256 is ~4x as expensive: only the four extreme settings
                v.append(V(f"q={name}|r{r}", r, infoModel="hello_ch", replicaTiming="at_gen", **o))
    elif suite == "queue_flows":        # independent flows background (relays loaded), moderate load; item 2 where remote queues matter
        qs = [("ideal", {}), ("delayed0.5", dict(queueInfo="delayed", queueAge=0.5)), ("local", dict(queueInfo="local")),
              ("table", dict(queueInfo="table")), ("none", dict(queueInfo="none"))]
        for name, o in qs:
            v.append(V(f"flows256|q={name}", 256, infoModel="hello_ch", replicaTiming="prebuilt", spread="flows", **o))
    elif suite == "noroute":                            # 'fail' counterparts are the info_channel tags '<info>|r0' and '<info>|r64|at_gen' (identical config)
        for im in ("hello", "hello_ch", "rreq_ch"):
            for r in (0, 64):
                v.append(V(f"{im}|r{r}|wait", r, infoModel=im, replicaTiming="at_gen", noRoutePolicy="wait"))
    elif suite == "mac":
        for r in (0, 64):
            for name, o in [("2M|ph0|ifs0", {}), ("3M", dict(radioRate=3e6)), ("6M", dict(radioRate=6e6)),
                            ("3M|ph40|ifs58", dict(radioRate=3e6, phyOverhead=40e-6, ifs=58e-6))]:
                v.append(V(f"mac={name}|r{r}", r, infoModel="hello_ch", replicaTiming="at_gen", **o))
    elif suite == "ctrlprio":                           # the FIFO counterpart is the info_channel tag '<info>|r..|at_gen' (identical config)
        for im in ("hello_ch", "rreq_ch"):
            for r in (0, 64):
                v.append(V(f"{im}|r{r}|high", r, infoModel=im, replicaTiming="at_gen", ctrlPriority="high"))
    elif suite == "service":                            # scale 1 is the info_channel tag 'oracle|r64|at_gen'
        for sc in (2.0, 4.0, 8.0):
            v.append(V(f"oracle|r64|at_gen|scale{sc:g}", 64, infoModel="oracle", replicaTiming="at_gen", serviceScale=sc))
        v.append(V("oracle|r64|after_discovery|scale4", 64, infoModel="oracle", replicaTiming="after_discovery", serviceScale=4.0))   # negative control
    elif suite == "select":
        v.append(V("oracle|r0|forced", 0, infoModel="oracle", forceTrigger=True))
        v.append(V("oracle|r64|at_gen|forced", 64, infoModel="oracle", replicaTiming="at_gen", forceTrigger=True))
        v.append(V("hello_ch|r64|at_gen|forced", 64, infoModel="hello_ch", replicaTiming="at_gen", forceTrigger=True))
        v.append(V("hello_ch|r0|forced", 0, infoModel="hello_ch", forceTrigger=True))
    elif suite == "overhead":                           # baselines are the info_channel tags 'hello|r..|at_gen' and 'hello_ch|r..|at_gen'
        for r in (0, 64):
            v.append(V(f"hello|r{r}|helloload", r, infoModel="hello", replicaTiming="at_gen", injectCtrl="hello"))
    else:
        raise ValueError(suite)
    return v


def task(a):
    suite, seed, var = a
    base = Config(seed=seed, collisions=var["coll"], messageDeadline=2.0, tieBreak="random")
    over = dict(var["over"]); spread = over.pop("spread", "burst")
    ex = prepare(base, 2.0, WINDOW, var["r"], spread)
    ex = with_cfg(ex, **over)
    out_s, out_m = [], []
    for st in [x for x in STRATEGIES if x in os.environ.get("FANET_STRATS", ",".join(STRATEGIES)).split(",")]:
        t = time.time()
        s, rows = run_strategy(ex, st, True)
        s.update(suite=suite, tag=var["tag"], scenario="LIT-REF" if var["r"] == 0 else "STRESS", rParam=var["r"],
                 collisions=var["coll"], deadline=ex["cfg"].messageDeadline, runSeconds=round(time.time() - t, 1))
        for r_ in rows:
            r_.update(suite=suite, tag=var["tag"], strategy=st, seed=seed, rParam=var["r"])
        out_s.append(s); out_m += rows
    return out_s, out_m


def tag_file(out, tag, seed):
    return os.path.join(out, "tasks", re.sub(r"[^A-Za-z0-9=._|-]", "_", tag).replace("|", "__") + f"__s{seed}.json.gz")


def save_task(out, tag, seed, ss, mm):
    """One file per task (all six strategies, summary rows + per-message rows); written atomically so that an
    interrupted run never leaves a half-written task; the file's existence is the resume marker."""
    path = tag_file(out, tag, seed)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part"
    with gzip.open(tmp, "wt") as f:
        json.dump(dict(tag=tag, seed=seed, summary=ss, messages=mm), f, default=lambda o: None if o != o else (o.item() if hasattr(o, "item") else str(o)))
    os.replace(tmp, path)


def load_suite(out):
    """-> (summary DataFrame, messages DataFrame) from all finished task files."""
    import pandas as pd, glob
    S, M = [], []
    for fn in sorted(glob.glob(os.path.join(out, "tasks", "*.json.gz"))):
        d = json.load(gzip.open(fn, "rt"))
        S += d["summary"]; M += d["messages"]
    return pd.DataFrame(S), pd.DataFrame(M)


if __name__ == "__main__":
    suite = sys.argv[1]
    OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "runs", "ctrl_" + suite)
    os.makedirs(OUT, exist_ok=True)
    vs = variants(suite)
    json.dump(dict(suite=suite, seeds=SEEDS, window=WINDOW, variants=vs), open(os.path.join(OUT, "design.json"), "w"), indent=1)
    tasks = [(suite, s, v) for v in vs for s in SEEDS if not os.path.exists(tag_file(OUT, v["tag"], s))]
    print("tasks to run:", len(tasks), "of", len(vs) * len(SEEDS), flush=True)
    maxsec = float(os.environ.get("FANET_MAXSEC", "1e9")); t0 = time.time(); n = 0
    W = int(os.environ.get("FANET_WORKERS", "2"))
    with ProcessPoolExecutor(W) as pool:
        it = iter(tasks); inflight = []
        for _ in range(W):                       # bounded submission so that a time limit stops cleanly between tasks
            t = next(it, None)
            if t: inflight.append((t, pool.submit(task, t)))
        while inflight:
            t, f = inflight.pop(0)
            ss, mm = f.result()
            save_task(OUT, t[2]["tag"], t[1], ss, mm)
            n += 1
            print(n, "/", len(tasks), t[2]["tag"], t[1], f"{time.time()-t0:.0f}s", flush=True)
            if time.time() - t0 < maxsec:
                t2 = next(it, None)
                if t2: inflight.append((t2, pool.submit(task, t2)))
    print("DONE" if n == len(tasks) else f"STOPPED after {n} tasks (resume by running again)")
