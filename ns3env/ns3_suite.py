"""Resumable suite runner (2 worker processes).  Every job = (seed, rep, strategy, r, spread[, rts, macq]); one JSON line per job."""
import sys, os, json, itertools, argparse, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def parse_range(s):
    out = []
    for part in str(s).split(","):
        if "-" in part: a, b = part.split("-"); out += list(range(int(a), int(b) + 1))
        else: out.append(int(part))
    return out
def worker(args):
    jobs, out, tag, bg_mode, rts, macq = args
    import ns3strat as S
    with open(out, "a") as fh:
        for (seed, rep, st, r, spread) in jobs:
            summ, rows = S.run_one(seed, st, rep=rep, r=r, spread=spread, rts=rts, bg_mode=bg_mode, tag=tag, macq=macq)
            fh.write(json.dumps(dict(summary=summ, rows=rows)) + "\n"); fh.flush()
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True); ap.add_argument("--seeds", default="1-10"); ap.add_argument("--reps", default="0")
    ap.add_argument("--strategies", default="primary_only,lifetime_rule,always_copy,no_shared_relays,spatial_sep,better_single")
    ap.add_argument("--r", default="0"); ap.add_argument("--spread", default="burst"); ap.add_argument("--bg_mode", default="replication")
    ap.add_argument("--rts", action="store_true"); ap.add_argument("--macq", type=float, default=None); ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    seeds = parse_range(a.seeds); import pools; pools.check(seeds)
    outdir = os.path.join(HERE, "..", "runs", f"ns3_{a.name}"); os.makedirs(outdir, exist_ok=True); out = os.path.join(outdir, "results.jsonl")
    import glob   # resume after an interruption: fold leftover per-worker files into results.jsonl first
    for f in sorted(glob.glob(out + ".w*")):
        with open(out, "a") as fh: fh.write(open(f).read())
        os.remove(f)
    done = set()
    if os.path.exists(out):
        for ln in open(out):
            s = json.loads(ln)["summary"]; done.add((s["seed"], s["rep"], s["strategy"], s["r"], s["spread"]))
    jobs = [(s, rp, st, r, sp) for s in seeds for rp in parse_range(a.reps) for r in parse_range(a.r) for sp in a.spread.split(",") for st in a.strategies.split(",")]
    jobs = [j for j in jobs if j not in done]
    print(f"{len(jobs)} jobs to run ({len(done)} already done)", flush=True)
    parts = [jobs[i::a.workers] for i in range(a.workers)]
    with mp.get_context("spawn").Pool(a.workers) as pool:
        pool.map(worker, [(p, out + f".w{i}", a.name, a.bg_mode, a.rts, a.macq) for i, p in enumerate(parts)])
    with open(out, "a") as fh:
        for i in range(a.workers):
            f = out + f".w{i}"
            if os.path.exists(f): fh.write(open(f).read()); os.remove(f)
    print("finished", out)
