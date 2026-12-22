"""docs/25 reproducibility check (no experimental change): re-run a handful of VAL10 jobs and compare each with the stored result.
Identity is judged on a SHA-256 digest of the per-message outcomes (msg, timely_2s, copy, extra_trig, elig, rounded p_miss, rounded first_arrival) and on the summary counts.
  python repro25_check.py            -> run the jobs in docs/25_repro_reference.json, print PASS/FAIL per job, exit 1 on any difference
  python repro25_check.py --make-reference   (maintainer only; reads the stored runs/ns3_25_val10)
The jobs are the VAL10 design (seeds 5301...), run with exactly the settings of suite25.py; nothing is tuned."""
import sys, os, json, hashlib, argparse, glob, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
ROOT = os.path.abspath(os.path.join(H, '..', '..')); REF = os.path.join(ROOT, 'docs', '25_repro_reference.json')
JOBS = [(5301, 'mf24', 'base', s) for s in ('primary_only', 'lifetime_rule', 'lt23:E1@0.5', 'always_copy', 'no_shared_relays', 'spatial_sep', 'better_single')] + \
       [(5301, 'mf24', 'base', 'RND'), (5301, 'mf24', 'hl1', 'lt23:E1@0.5'), (5301, 'mf96', 'base', 'lt23:E1@0.5')]
def digest(rows):
    out = [[r['msg'], bool(r['timely_2s']), bool(r['copy']), bool(r.get('extra_trig')), bool(r.get('elig')), None if r.get('pmiss') is None else round(float(r['pmiss']), 9),
            None if r.get('first_arrival') is None else round(float(r['first_arrival']), 9)] for r in sorted(rows, key=lambda r: r['msg'])]
    return hashlib.sha256(json.dumps(out).encode()).hexdigest()
def stored(run_dir):
    d = {}
    for f in glob.glob(os.path.join(run_dir, 'w*.jsonl')):
        for ln in open(f):
            if '"seed": 5301' not in ln[:400]: continue
            o = json.loads(ln); s = o['summary']
            if s['seed'] == 5301:
                st = 'RND' if s['strategy'].startswith('lt23:RND@') else s['strategy']
                d[(s['workload'], s['scenario'], st)] = (s['strategy'], o['rows'])
    return d
def run_job(seed, wl, scn, strat, tmp):
    import strat23 as S, suite23 as U, pools25, suite25
    S.pools22.check = pools25.check
    kw = dict(suite25.WL[wl]); kw.update(U.scn_kw(scn))
    summ, rows = S.run_one(seed, strat, info=dict(period=2.0, size=48, sigma_pos=3.0), air=True, trace=True, mp=True, logdir=tmp, tag=f'{wl}_{scn}', **kw)
    return summ, rows
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--make-reference', action='store_true'); ap.add_argument('--jobs', type=int, default=0, help='run only the first N jobs'); a = ap.parse_args()
    if a.make_reference:
        d = stored(os.path.join(ROOT, 'runs', 'ns3_25_val10')); ref = []
        for (seed, wl, scn, st) in JOBS:
            full, rows = d[(wl, scn, st)]
            ref.append(dict(seed=seed, workload=wl, scenario=scn, strategy=full, n_msgs=len(rows), n_timely=sum(bool(r['timely_2s']) for r in rows), n_copies=sum(bool(r['copy']) for r in rows), digest=digest(rows)))
        json.dump(dict(note='Reference outcomes of 10 VAL10 jobs read from the stored runs (docs/25); digest = sha256 of per-message outcomes (see repro25_check.py)', jobs=ref), open(REF, 'w'), indent=1); print('wrote', REF, len(ref), 'jobs'); sys.exit(0)
    ref = json.load(open(REF))['jobs']; ref = ref[:a.jobs] if a.jobs else ref; bad = 0; t0 = time.time()
    with tempfile.TemporaryDirectory(prefix='fanet_chk_') as tmp:
        for r in ref:
            summ, rows = run_job(r['seed'], r['workload'], r['scenario'], r['strategy'], tmp)
            n_t = sum(bool(x['timely_2s']) for x in rows); n_c = sum(bool(x['copy']) for x in rows); dg = digest(rows)
            ok = (dg == r['digest'] and len(rows) == r['n_msgs'] and n_t == r['n_timely'] and n_c == r['n_copies']); bad += (not ok)
            print(('PASS' if ok else 'FAIL'), r['workload'], r['scenario'], r['strategy'], f"msgs {len(rows)}/{r['n_msgs']} timely {n_t}/{r['n_timely']} copies {n_c}/{r['n_copies']}", flush=True)
    print(f'{len(ref) - bad}/{len(ref)} jobs identical to the stored VAL10 results ({time.time() - t0:.0f} s)'); sys.exit(1 if bad else 0)
