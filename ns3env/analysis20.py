"""docs/20 FINAL EVALUATION analysis (frozen, pre-declared in docs/20_final_design_predeclared.md section 5).  Streams runs/ns3_20_<name>/results.jsonl.
 python3 analysis20.py final      (seeds 1001-1030)      |      python3 analysis20.py dry   (pipeline test on DIAG3 seeds)"""
import sys, os, json, csv, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import pools, analyze17 as A, analysis18 as B18
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.join(HERE, '..', 'docs')
STRATS = ['primary_only', 'lifetime_rule', 'always_copy', 'no_shared_relays', 'spatial_sep', 'better_single']
SHORT = {'primary_only': 'PO', 'lifetime_rule': 'LT', 'always_copy': 'AC', 'no_shared_relays': 'NSR', 'spatial_sep': 'SS', 'better_single': 'BS'}
WLS = ['single', 'mf24', 'mf96', 'mf144']
KEYS = ['t1', 't2', 't3', 'prim_ot', 'copies', 'copy_hops', 'replaced', 'tx_total', 'air_per_msg_ms', 'air_copy_ms', 'rescued', 'unnec', 'bfail']
def ok(x, g, d=2.0): return x is not None and x == x and x - g <= d + 1e-12
def run_row(d):
    s = d['summary']; R = d['rows']; n = len(R)
    m = dict(seed=s['seed'], rep=s['rep'], wl=s['workload'], im=s['infomode'], st=s['strategy'])
    for dl, k in ((1.0, 't1'), (2.0, 't2'), (3.0, 't3')): m[k] = float(np.mean([ok(r['first_arrival'], r['gen'], dl) for r in R]))
    m['prim_ot'] = float(np.mean([ok(r['primary_arrival'], r['gen']) for r in R]))
    cp = [r for r in R if r['copy']]
    m['copies'] = len(cp) / n; m['copy_hops'] = sum(len([x for x in r['B'].split('-') if x]) - 1 for r in cp) / n; m['replaced'] = sum(1 for r in R if r.get('replaced')) / n
    m['tx_total'] = sum(s.get('tx_' + c, 0) for c in A.CLS) / n; m['air_per_msg_ms'] = 1000 * sum(s.get('air_' + c, 0.0) for c in A.CLS) / n; m['air_copy_ms'] = 1000 * s.get('air_copy', 0.0) / n
    m['rescued'] = float(np.mean([ok(r['first_arrival'], r['gen']) and not ok(r['primary_arrival'], r['gen']) for r in R]))
    m['unnec'] = sum(1 for r in cp if ok(r['primary_arrival'], r['gen'])) / n; m['bfail'] = sum(1 for r in cp if not ok(r['extra_arrival'], r['gen'])) / n
    m['n'] = n; return m
def load(name, pool):
    out = []
    for ln in open(os.path.join(HERE, '..', 'runs', f'ns3_20_{name}', 'results.jsonl')):
        d = json.loads(ln); assert d['summary']['seed'] in pool; out.append(run_row(d))
    return out
def main(name):
    pool = pools.FINAL if name == 'final' else pools.DIAG3
    M = load(name, pool)
    per = collections.defaultdict(dict)                       # (im, wl, st) -> seed -> metric dict (mean over replicates)
    grp = collections.defaultdict(list)
    for m in M: grp[(m['im'], m['wl'], m['st'], m['seed'])].append(m)
    for (im, wl, st, seed), L in grp.items():
        L = sorted(L, key=lambda x: x['rep']); need = 3 if im == 'local' else 1
        if len(L) == need: per[(im, wl, st)][seed] = {k: float(np.mean([x[k] for x in L])) for k in KEYS}
    nseeds = len(pool)
    def ci(v, rs):
        v = np.asarray(v); bs = [v[rs.integers(0, len(v), len(v))].mean() for _ in range(2000)]; return np.percentile(bs, [2.5, 97.5])
    T1 = []; print('=== per-strategy means over seeds (95% bootstrap CI of the mean for 2 s on-time); local = mean of 3 replicates, oracle = replicate 0')
    for im in ('local', 'oracle'):
        for wl in WLS:
            for st in STRATS:
                P = per.get((im, wl, st), {})
                if not P: continue
                rs = np.random.default_rng(20_000 + len(T1)); lo, hi = ci([P[s]['t2'] for s in P], rs)
                row = [im, wl, SHORT[st], len(P)] + [round(float(np.mean([P[s][k] for s in P])), 4) for k in KEYS] + [round(lo, 4), round(hi, 4)]
                T1.append(row); print(f"{im:6} {wl:6} {SHORT[st]:3} n={len(P)} on-time(2s) {row[5]:.4f} [{lo:.4f},{hi:.4f}] 1s {row[4]:.4f} 3s {row[6]:.4f} prim {row[7]:.4f} copies {row[8]:.4f} copyhops {row[9]:.4f} tx/msg {row[11]:.3f} air ms/msg {row[12]:.3f} rescued {row[14]:.4f} unnecessary {row[15]:.4f} bfail {row[16]:.4f}")
    def diff(im, wl, a, b, k):
        x, y = per[(im, wl, a)], per[(im, wl, b)]; sd = sorted(set(x) & set(y)); return np.round(np.array([x[s][k] - y[s][k] for s in sd]), 12)
    contrasts = []; fam = [(wl, st) for wl in WLS for st in STRATS if st != 'lifetime_rule' and per.get(('local', wl, st)) and per.get(('local', wl, 'lifetime_rule'))]
    T2 = []
    def test(im, wl, st, k, idx):
        B18.rng = np.random.default_rng(30_000 + idx); return B18.paired_test(diff(im, wl, 'lifetime_rule', st, k))
    print('\n=== PRIMARY: LT minus each other strategy, 2 s on-time, LOCAL information, 3 replicates, Holm over', len(fam), 'tests')
    res = {k: test('local', k[0], k[1], 't2', i) for i, k in enumerate(fam)}; adj = B18.holm(np.array([res[k]['p_perm'] for k in fam])) if fam else []
    for i, (k, a) in enumerate(zip(fam, adj)):
        r = res[k]; extra = {m: float(np.mean(diff('local', k[0], 'lifetime_rule', k[1], m))) for m in ('copies', 'copy_hops', 'tx_total', 'air_per_msg_ms', 'prim_ot')}
        T2.append(['local', k[0], 'LT - ' + SHORT[k[1]], round(r['mean'], 4), round(r['lo'], 4), round(r['hi'], 4), round(r['p_perm'], 4), round(float(a), 4), round(r['p_t'], 4), round(r['p_wil'], 4), r['wins'], r['losses']] + [round(extra[m], 4) for m in extra])
        print(f"{k[0]:6} LT - {SHORT[k[1]]:3}: d_ontime {r['mean']:+.4f} [{r['lo']:+.4f},{r['hi']:+.4f}] p_perm {r['p_perm']:.4f} Holm {a:.4f} (t {r['p_t']:.4f}, Wilcoxon {r['p_wil']:.4f}; seeds LT better/worse {r['wins']}/{r['losses']}) | " + ', '.join(f'd {m} {v:+.4f}' for m, v in extra.items()))
    print('\n=== SECONDARY (unadjusted, descriptive): oracle information, replicate 0; 1 s and 3 s deadlines under local information')
    T3 = []; j = 0
    for im, k_, lab in (('oracle', 't2', '2s'), ('local', 't1', '1s'), ('local', 't3', '3s')):
        for wl in WLS:
            for st in STRATS:
                if st == 'lifetime_rule' or not per.get((im, wl, st)) or not per.get((im, wl, 'lifetime_rule')): continue
                j += 1; r = test(im, wl, st, k_, 100 + j)
                T3.append([im, wl, lab, 'LT - ' + SHORT[st], round(r['mean'], 4), round(r['lo'], 4), round(r['hi'], 4), round(r['p_perm'], 4), r['wins'], r['losses']])
                print(f"{im:6} {wl:6} {lab} LT - {SHORT[st]:3}: {r['mean']:+.4f} [{r['lo']:+.4f},{r['hi']:+.4f}] p {r['p_perm']:.4f} (LT better/worse {r['wins']}/{r['losses']})")
    def w(fn, head, rows):
        with open(os.path.join(DOCS, fn), 'w', newline='') as f: cw = csv.writer(f); cw.writerow(head); cw.writerows(rows)
    tag = '' if name == 'final' else '_dry'
    w(f'20_final_means{tag}.csv', ['info', 'wl', 'strategy', 'n_seeds'] + KEYS + ['ontime2s_ci_lo', 'ontime2s_ci_hi'], T1)
    w(f'20_final_primary_contrasts{tag}.csv', ['info', 'wl', 'contrast', 'd_ontime2s', 'ci_lo', 'ci_hi', 'p_perm', 'p_holm', 'p_t', 'p_wilcoxon', 'seeds_LT_better', 'seeds_LT_worse', 'd_copies', 'd_copy_hops', 'd_tx_per_msg', 'd_air_ms_per_msg', 'd_primary_ontime'], T2)
    w(f'20_final_secondary_contrasts{tag}.csv', ['info', 'wl', 'metric', 'contrast', 'd', 'ci_lo', 'ci_hi', 'p_perm_unadjusted', 'seeds_LT_better', 'seeds_LT_worse'], T3)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else 'final')
