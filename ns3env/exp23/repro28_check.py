"""docs/28 reproducibility check for the SRC control experiment (V4.3; no experimental change): re-run 12 stored SRC jobs (seeds 5501-5520 pool) and compare each with the stored result.
Identity = SHA-256 digest of per-message outcomes (msg, timely_2s, copy, replaced, extra_trig, elig, sr_primary, rounded p_miss, rounded first_arrival) plus summary counts.
  python repro28_check.py                  -> run the jobs in docs/28_repro_reference.json, PASS/FAIL per job, exit 1 on any difference
  python repro28_check.py --make-reference (maintainer only; reads the stored runs/ns3_28_srctrl)
The jobs use exactly the settings of suite28.py; nothing is tuned."""
import sys, os, json, hashlib, argparse, glob, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
ROOT = os.path.abspath(os.path.join(H, '..', '..')); REF = os.path.join(ROOT, 'docs', '28_repro_reference.json'); RUN = os.path.join(ROOT, 'runs', 'ns3_28_srctrl')
KEYS = [(5501, 'mf24', 'base', 'primary_only'), (5501, 'mf24', 'base', 'lt23:SRPO@0.5'), (5501, 'mf24', 'base', 'lt23:E1@0.5'), (5501, 'mf24', 'base', 'lt23:BSE1@0.5'), (5501, 'mf24', 'base', 'lt23:SRE1@0.5'), (5501, 'mf24', 'base', 'lt23:SRBSE1@0.5'),
        (5502, 'mf24', 'zone8', 'lt23:SRBSE1@0.5'), (5502, 'mf24', 'hm', 'lt23:SRE1@0.5'), (5503, 'mf24', 'hl1', 'lt23:SRPO@0.5'), (5503, 'mf24', 'nohello', 'lt23:SRE1@0.5'),
        (5504, 'mf96', 'base', 'lt23:SRBSE1@0.5'), (5504, 'mf144', 'base', 'lt23:SRE1@0.5')]
def digest(rows):
    out = [[r['msg'], bool(r['timely_2s']), bool(r['copy']), bool(r.get('replaced')), bool(r.get('extra_trig')), bool(r.get('elig')), bool(r.get('sr_primary')), None if r.get('pmiss') is None else round(float(r['pmiss']), 9),
            None if r.get('first_arrival') is None else round(float(r['first_arrival']), 9)] for r in sorted(rows, key=lambda r: r['msg'])]
    return hashlib.sha256(json.dumps(out).encode()).hexdigest()
def stored():
    d = {}
    for f in glob.glob(os.path.join(RUN, 'w*.jsonl')):
        for ln in open(f):
            o = json.loads(ln); s = o['summary']
            if s['seed'] in (5501, 5502, 5503, 5504): d[(s['seed'], s['workload'], s['scenario'], s['strategy'])] = o['rows']
    return d
def run_job(seed, wl, scn, strat, tmp):
    import strat28 as S, suite23 as U, suite28, pools28
    S.pools22.check = pools28.check
    kw = dict(suite28.WL[wl]); kw.update(U.scn_kw(scn))
    return S.run_one(seed, strat, info=dict(period=2.0, size=48, sigma_pos=3.0), air=True, trace=True, mp=True, logdir=tmp, tag=f'{wl}_{scn}', **kw)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--make-reference', action='store_true'); a = ap.parse_args()
    if a.make_reference:
        d = stored(); ref = []
        for k in KEYS:
            rows = d[k]
            ref.append(dict(seed=k[0], workload=k[1], scenario=k[2], strategy=k[3], n_msgs=len(rows), n_timely=sum(bool(r['timely_2s']) for r in rows), n_copies=sum(bool(r['copy']) for r in rows), n_replaced=sum(bool(r.get('replaced')) for r in rows), digest=digest(rows)))
        json.dump(dict(note='Reference outcomes of 12 stored SRC jobs (docs/28); digest = sha256 of per-message outcomes (repro28_check.py)', jobs=ref), open(REF, 'w'), indent=1); print('wrote', REF, len(ref), 'jobs'); sys.exit(0)
    ref = json.load(open(REF))['jobs']; bad = 0; t0 = time.time()
    with tempfile.TemporaryDirectory(prefix='fanet_chk_') as tmp:
        for r in ref:
            summ, rows = run_job(r['seed'], r['workload'], r['scenario'], r['strategy'], tmp)
            n_t = sum(bool(x['timely_2s']) for x in rows); n_c = sum(bool(x['copy']) for x in rows); n_r = sum(bool(x.get('replaced')) for x in rows); dg = digest(rows)
            ok = (dg == r['digest'] and len(rows) == r['n_msgs'] and n_t == r['n_timely'] and n_c == r['n_copies'] and n_r == r['n_replaced']); bad += (not ok)
            print(('PASS' if ok else 'FAIL'), r['workload'], r['scenario'], r['strategy'], f"msgs {len(rows)}/{r['n_msgs']} timely {n_t}/{r['n_timely']} copies {n_c}/{r['n_copies']} replaced {n_r}/{r['n_replaced']}", flush=True)
    print(f'{len(ref) - bad}/{len(ref)} jobs identical to the stored SRC results ({time.time() - t0:.0f} s)'); sys.exit(1 if bad else 0)
