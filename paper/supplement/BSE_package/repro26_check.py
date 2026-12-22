"""docs/27 reproducibility check for the BSE experiment (no experimental change): re-run a few stored BSE jobs (seeds 5401-5443 pool) and compare each with the stored result.
Identity = SHA-256 digest of per-message outcomes (msg, timely_2s, copy, replaced, extra_trig, elig, rounded p_miss, rounded first_arrival) plus summary counts.
  python repro26_check.py                  -> run the jobs in docs/27_repro_reference.json, PASS/FAIL per job, exit 1 on any difference
  python repro26_check.py --make-reference (maintainer only; reads the stored runs/ns3_27_bse1)
The jobs use exactly the settings of suite26.py (incl. the BS+RND probability stored in the strategy name); nothing is tuned."""
import sys, os, json, hashlib, argparse, glob, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
ROOT = os.path.abspath(os.path.join(H, '..', '..')); REF = os.path.join(ROOT, 'docs', '27_repro_reference.json'); RUN = os.path.join(ROOT, 'runs', 'ns3_27_bse1')
KEYS = [(5401, 'mf24', 'base', 'lt23:E1@0.5'), (5401, 'mf24', 'base', 'lt23:BSE1@0.5'), (5401, 'mf24', 'base', 'better_single'), (5401, 'mf24', 'base', 'BSRND'),
        (5401, 'mf144', 'base', 'lt23:BSE1@0.5'), (5401, 'mf144', 'base', 'lt23:E1@0.5'), (5405, 'mf24', 'zone8', 'BSRND'), (5405, 'mf24', 'zone8', 'lt23:BSE1@0.5'),
        # v4.2.1: one job for each remaining scenario (hm, hl1, nohello, mf96 base) so that every scenario of the BSE study is exercised
        (5402, 'mf24', 'hm', 'lt23:BSE1@0.5'), (5402, 'mf24', 'hl1', 'better_single'), (5402, 'mf24', 'nohello', 'BSRND'), (5402, 'mf96', 'base', 'lt23:E1@0.5')]
def digest(rows):
    out = [[r['msg'], bool(r['timely_2s']), bool(r['copy']), bool(r.get('replaced')), bool(r.get('extra_trig')), bool(r.get('elig')), None if r.get('pmiss') is None else round(float(r['pmiss']), 9),
            None if r.get('first_arrival') is None else round(float(r['first_arrival']), 9)] for r in sorted(rows, key=lambda r: r['msg'])]
    return hashlib.sha256(json.dumps(out).encode()).hexdigest()
def stored():
    d = {}
    for f in glob.glob(os.path.join(RUN, 'w*.jsonl')):
        for ln in open(f):
            o = json.loads(ln); s = o['summary']
            if s['seed'] in (5401, 5402, 5405):
                d[(s['seed'], s['workload'], s['scenario'], 'BSRND' if s['strategy'].startswith('lt23:BSRND@') else s['strategy'])] = (s['strategy'], o['rows'])
    return d
def run_job(seed, wl, scn, strat, tmp):
    import strat26 as S, suite23 as U, pools26, suite26
    S.pools22.check = pools26.check
    kw = dict(suite26.WL[wl]); kw.update(U.scn_kw(scn))
    return S.run_one(seed, strat, info=dict(period=2.0, size=48, sigma_pos=3.0), air=True, trace=True, mp=True, logdir=tmp, tag=f'{wl}_{scn}', **kw)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--make-reference', action='store_true'); a = ap.parse_args()
    if a.make_reference:
        d = stored(); ref = []
        for k in KEYS:
            full, rows = d[k]
            ref.append(dict(seed=k[0], workload=k[1], scenario=k[2], strategy=full, n_msgs=len(rows), n_timely=sum(bool(r['timely_2s']) for r in rows), n_copies=sum(bool(r['copy']) for r in rows), n_replaced=sum(bool(r.get('replaced')) for r in rows), digest=digest(rows)))
        json.dump(dict(note='Reference outcomes of 12 stored BSE jobs (docs/27); digest = sha256 of per-message outcomes (repro26_check.py)', jobs=ref), open(REF, 'w'), indent=1); print('wrote', REF, len(ref), 'jobs'); sys.exit(0)
    ref = json.load(open(REF))['jobs']; bad = 0; t0 = time.time()
    with tempfile.TemporaryDirectory(prefix='fanet_chk_') as tmp:
        for r in ref:
            summ, rows = run_job(r['seed'], r['workload'], r['scenario'], r['strategy'], tmp)
            n_t = sum(bool(x['timely_2s']) for x in rows); n_c = sum(bool(x['copy']) for x in rows); n_r = sum(bool(x.get('replaced')) for x in rows); dg = digest(rows)
            ok = (dg == r['digest'] and len(rows) == r['n_msgs'] and n_t == r['n_timely'] and n_c == r['n_copies'] and n_r == r['n_replaced']); bad += (not ok)
            print(('PASS' if ok else 'FAIL'), r['workload'], r['scenario'], r['strategy'], f"msgs {len(rows)}/{r['n_msgs']} timely {n_t}/{r['n_timely']} copies {n_c}/{r['n_copies']} replaced {n_r}/{r['n_replaced']}", flush=True)
    print(f'{len(ref) - bad}/{len(ref)} jobs identical to the stored BSE results ({time.time() - t0:.0f} s)'); sys.exit(1 if bad else 0)
