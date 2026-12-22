"""docs/20 FINAL EVALUATION suite (frozen method; seeds 1001-1030 only through the token lock; the six original strategies; one-shot, resumable).  Job = (seed, strategy, workload, infomode).  One JSON line per job in runs/ns3_17_<name>/results.jsonl.
Workloads and info modes are defined here (single place, so the Colab notebook and the analysis scripts use the same definitions)."""
import sys, os, json, argparse, multiprocessing as mp, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SIM_MF = 30.0                                                    # [IMPL] traffic duration of multi-flow runs (s); 5 s warm-up + SIM_MF + drain
WORKLOADS = {
    'single': dict(), 'bg64': dict(r=64, spread='burst'), 'bg128': dict(r=128, spread='burst'), 'bg256': dict(r=256, spread='uniform'),
    'bg128_flows': dict(r=128, spread='burst', bg_mode='flows'),                      # same load volume, background flows between RANDOM node pairs (not along the backup pool)
}
for rate in (2, 4, 6, 8, 12, 16, 24, 48, 72, 96, 144):                            # aggregate messages/s over F fixed source flows, copies are the only extra load
    WORKLOADS[f'mf{rate}'] = dict(mf=dict(rate=rate, flows=8 if rate <= 24 else 12, T=SIM_MF))
INFO = {'oracle': None, 'local': dict(period=2.0, size=48, sigma_pos=3.0),                 # [IMPL] 0.5 Hz state reports, 48 B, GNSS-like 3 m noise
        'local1': dict(period=1.0, size=48, sigma_pos=3.0), 'local4': dict(period=4.0, size=48, sigma_pos=3.0)}
def worker(args):
    jobs, out, name, a17path = args
    import ns3strat as S
    with open(out, "a") as fh:
        for (seed, st, wl, im, rep) in jobs:
            kw = dict(WORKLOADS[wl]); kw['info'] = INFO[im]
            a17 = None; logdir = None      # the six original strategies need no fitted model
            summ, rows = S.run_one(seed, st, rep=rep, air=True, a17=a17, watch=False, tag=f"{name}_{wl}_{im}", logdir=logdir, **kw)
            summ.update(workload=wl, infomode=im)
            fh.write(json.dumps(dict(summary=summ, rows=rows)) + "\n"); fh.flush()
def parse_range(s):
    out = []
    for part in str(s).split(","):
        if "-" in part: a, b = part.split("-"); out += list(range(int(a), int(b) + 1))
        else: out.append(int(part))
    return out
FINAL_STRATEGIES = ["primary_only", "lifetime_rule", "always_copy", "no_shared_relays", "spatial_sep", "better_single"]
FINAL_WORKLOADS = ["single", "mf24", "mf96", "mf144"]
# frozen design (docs/20_final_design_predeclared.md): local information 3 replicates (primary), oracle information 1 replicate (secondary)
DESIGN = {"local": [0, 1, 2], "oracle": [0]}
def verify_freeze():
    import hashlib
    man = json.load(open(os.path.join(HERE, "..", "docs", "20_freeze_manifest.json")))
    bad = [f for f, h in man["files"].items() if hashlib.sha256(open(os.path.join(HERE, "..", f), "rb").read()).hexdigest() != h]
    assert not bad, f"frozen files changed after the freeze: {bad}"
    return man
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dry", action="store_true", help="pipeline test on pool DIAG3 seeds (never final seeds)"); ap.add_argument("--seeds", default="1001-1030"); ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--workloads", default=",".join(FINAL_WORKLOADS))
    a = ap.parse_args()
    import pools; seeds = parse_range(a.seeds)
    if a.dry:
        pools.check(seeds, allow=("DIAG3",)); name = "dry"
    else:
        verify_freeze(); assert seeds == list(range(1001, 1031)), "the final evaluation always runs all 30 seeds 1001-1030"
        assert pools.final_unlocked(), "set FANET_FINAL_TOKEN to the token in runs/FINAL_LOCK.json (written by tools/freeze_final.py)"; name = "final"
    outdir = os.path.join(HERE, "..", "runs", f"ns3_20_{name}"); os.makedirs(outdir, exist_ok=True); out = os.path.join(outdir, "results.jsonl")
    for f in sorted(glob.glob(out + ".w*")):
        with open(out, "a") as fh: fh.write(open(f).read())
        os.remove(f)
    done = set()
    if os.path.exists(out):
        for ln in open(out):
            s_ = json.loads(ln)["summary"]; done.add((s_["seed"], s_["strategy"], s_["workload"], s_["infomode"], s_["rep"]))
    wls = a.workloads.split(",")
    assert all(w in FINAL_WORKLOADS for w in wls)
    jobs = [(s_, st, wl, im, rp) for s_ in seeds for wl in wls for im, reps in DESIGN.items() for rp in reps for st in FINAL_STRATEGIES]      # seed-major: an interrupted run leaves whole seeds
    jobs = [j for j in jobs if j not in done]
    print(f"{len(jobs)} jobs ({len(done)} done) -> {out}", flush=True)
    parts = [jobs[i::a.workers] for i in range(a.workers)]
    with mp.get_context("spawn").Pool(a.workers) as pool:
        pool.map(worker, [(p, out + f".w{i}", name, None) for i, p in enumerate(parts)])
    with open(out, "a") as fh:
        for i in range(a.workers):
            f = out + f".w{i}"
            if os.path.exists(f): fh.write(open(f).read()); os.remove(f)
    print("finished", out, flush=True)
