"""docs/17 resumable suite.  Job = (seed, strategy, workload, infomode).  One JSON line per job in runs/ns3_17_<name>/results.jsonl.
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
            mp_ = a17path or os.path.join(HERE, 'models17', f"{wl}_{'local' if im.startswith('local') else im}.json")      # fitted on FIT seeds only (fit17.py); local1/local4 reuse the 'local' model
            a17 = dict(model=mp_) if os.path.exists(mp_) else None
            if a17 is None and '@' in st and st.split('@')[0] in ('pf', 'rapid', 'cond') or (a17 is None and '@b' in st): raise FileNotFoundError(mp_)
            logdir = os.path.join(os.path.dirname(out), "raw") if (name.startswith('cause') or kw.get('trace')) else None
            if name.startswith('cause'): kw['trace'] = True
            summ, rows = S.run_one(seed, st, rep=rep, air=True, a17=a17, tag=f"{name}_{wl}_{im}", logdir=logdir, **kw)
            summ.update(workload=wl, infomode=im)
            fh.write(json.dumps(dict(summary=summ, rows=rows)) + "\n"); fh.flush()
def parse_range(s):
    out = []
    for part in str(s).split(","):
        if "-" in part: a, b = part.split("-"); out += list(range(int(a), int(b) + 1))
        else: out.append(int(part))
    return out
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--name", required=True); ap.add_argument("--seeds", required=True)
    ap.add_argument("--strategies", required=True); ap.add_argument("--workloads", required=True); ap.add_argument("--info", default="oracle")
    ap.add_argument("--reps", default="0"); ap.add_argument("--model", default=None); ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    import pools; seeds = parse_range(a.seeds); pools.check(seeds, allow=('DIAG',))     # new studies: fresh diagnostic pool ONLY
    outdir = os.path.join(HERE, "..", "runs", f"ns3_17_{a.name}"); os.makedirs(outdir, exist_ok=True); out = os.path.join(outdir, "results.jsonl")
    for f in sorted(glob.glob(out + ".w*")):
        with open(out, "a") as fh: fh.write(open(f).read())
        os.remove(f)
    done = set()
    if os.path.exists(out):
        for ln in open(out):
            s = json.loads(ln)["summary"]; done.add((s["seed"], s["strategy"], s["workload"], s["infomode"], s["rep"]))
    jobs = [(s, st, wl, im, rp) for s in seeds for wl in a.workloads.split(",") for im in a.info.split(",") for rp in parse_range(a.reps) for st in a.strategies.split(",")]
    jobs = [j for j in jobs if j not in done]
    print(f"{len(jobs)} jobs ({len(done)} done)", flush=True)
    parts = [jobs[i::a.workers] for i in range(a.workers)]
    with mp.get_context("spawn").Pool(a.workers) as pool:
        pool.map(worker, [(p, out + f".w{i}", a.name, a.model) for i, p in enumerate(parts)])
    with open(out, "a") as fh:
        for i in range(a.workers):
            f = out + f".w{i}"
            if os.path.exists(f): fh.write(open(f).read()); os.remove(f)
    print("finished", out, flush=True)
