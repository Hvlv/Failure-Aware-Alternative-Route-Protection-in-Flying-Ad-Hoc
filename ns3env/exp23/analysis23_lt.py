"""docs/23 integration analysis (pre-declared in docs/23_design_lt_predeclared.md).  usage: python analysis23_lt.py <run-name> <stem> <E1 strategy> <RND strategy>
Unit = seed; paired sign-flip permutation (20,000), paired bootstrap 95% CI (10,000), Holm within family."""
import os, sys, json, glob, collections, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUN = os.path.join(H, '..', '..', 'runs')
NAME, STEM, E1, RND = sys.argv[1:5]
rng = np.random.default_rng(23)
def perm_p(d, n=20000):
    d = np.asarray(d, float); obs = abs(d.mean()); sg = rng.choice([-1, 1], size=(n, len(d))); return float(((np.abs((sg * d).mean(1)) >= obs - 1e-15).sum() + 1) / (n + 1))
def boot_ci(d, n=10000):
    d = np.asarray(d, float); b = rng.choice(d, size=(n, len(d))).mean(1); return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))
def holm(ps):
    idx = np.argsort(ps); m = len(ps); out = [None] * m; run = 0.0
    for r, i in enumerate(idx): run = max(run, (m - r) * ps[i]); out[i] = min(1.0, run)
    return out
D = {}
for f in glob.glob(os.path.join(RUN, f'ns3_23_{NAME}', 'w*.jsonl')):
    for ln in open(f):
        o = json.loads(ln); s = o['summary']; rows = o['rows']; n = len(rows)
        tim = np.mean([bool(r['timely_2s']) for r in rows]); cop = sum(1 for r in rows if r['copy']) / n
        xt = [r for r in rows if r.get('extra_trig')]
        resc = [r for r in xt if (r['primary_arrival'] is None or r['primary_arrival'] - 0 > 0) and True]
        # rescue: the primary alone would not have been timely (not delivered by 2 s after gen), but the message was
        D[(s['workload'], s['scenario'], s['strategy'], s['seed'])] = dict(tim=tim, cop=cop, n=n, extra=len(xt) / n, air_copy=s.get('air_copy', 0.0), delivered=s['delivered_any'])
scen = sorted(set((k[0], k[1]) for k in D)); strats = sorted(set(k[2] for k in D))
def vec(w, sc, st, key):
    if st == 'RND': return {k[3]: v[key] for k, v in D.items() if k[:2] == (w, sc) and k[2].startswith('lt23:RND@')}      # scenario-specific matched random control
    return {k[3]: v[key] for k, v in D.items() if k[:3] == (w, sc, st)}
def paired(a, b):
    ss = sorted(set(a) & set(b)); return np.array([a[s] - b[s] for s in ss])
L = [f'# docs/23 integration test of the validated predictor component (E1) into LT ({NAME})', '', f'Strategies: {", ".join(strats)}. Seeds per cell: ' + str(sorted(set(len(vec(w, sc, st, "tim")) for (w, sc) in scen for st in strats))) + '. Unit = seed.', '',
     '## 1. Means over seeds', '', '| scenario | strategy | timely share (2 s) | copies per message | extra-trigger copies per message | channel airtime of copies (s/run) |', '|---|---|---|---|---|---|']
for (w, sc) in scen:
    for st in strats:
        v = vec(w, sc, st, 'tim')
        if v: L.append(f"| {w} {sc} | {st} | {np.mean(list(v.values())):.4f} | {np.mean(list(vec(w,sc,st,'cop').values())):.4f} | {np.mean(list(vec(w,sc,st,'extra').values())):.4f} | {np.mean(list(vec(w,sc,st,'air_copy').values())):.2f} |")
LT = 'lifetime_rule'
def fam(title, pairs):
    res = []
    for (w, sc) in scen:
        for (a, b, nm) in pairs:
            d = paired(vec(w, sc, a, 'tim'), vec(w, sc, b, 'tim'))
            if len(d) < 3: continue
            dc = paired(vec(w, sc, a, 'cop'), vec(w, sc, b, 'cop')); res.append(dict(w=w, sc=sc, nm=nm, n=len(d), d=float(d.mean()), ci=boot_ci(d), p=perm_p(d), dc=float(dc.mean())))
    hs = holm([r['p'] for r in res]); [r.__setitem__('ph', h) for r, h in zip(res, hs)]
    L.extend(['', f'## {title}', '', '| scenario | contrast (A - B) | seeds | d timely share | 95% CI | p (perm) | p Holm | d copies per message | verdict |', '|---|---|---|---|---|---|---|---|---|'])
    for r in res:
        v = 'SUPPORTED (better)' if (r['ph'] < 0.05 and r['ci'][0] > 0) else ('worse (significant)' if (r['ph'] < 0.05 and r['ci'][1] < 0) else 'not supported / inconclusive')
        L.append(f"| {r['w']} {r['sc']} | {r['nm']} | {r['n']} | {r['d']:+.4f} | [{r['ci'][0]:+.4f}, {r['ci'][1]:+.4f}] | {r['p']:.4f} | {r['ph']:.4f} | {r['dc']:+.4f} | {v} |")
fam('2. PRIMARY family (Holm over 2 scenarios x 2 contrasts): does E1 improve LT, and does it beat a copy-budget-matched random trigger?', [(E1, LT, 'LT+E1 - LT'), (E1, 'RND', 'LT+E1 - matched random')])
fam('3. SECONDARY family (Holm): reference strategies', [(E1, 'primary_only', 'LT+E1 - primary_only'), (LT, 'primary_only', 'LT - primary_only'), (E1, 'always_copy', 'LT+E1 - always_copy'), (E1, 'better_single', 'LT+E1 - better_single')])
open(os.path.join(H, '..', '..', 'docs', STEM + '.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
