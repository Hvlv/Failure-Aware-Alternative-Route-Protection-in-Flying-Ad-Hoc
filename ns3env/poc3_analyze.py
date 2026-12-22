"""PoC3 analysis: closed-loop admission diagnostic policies vs primary_only / LT / always_copy, TEST seeds 6-10 only (model fitted on 1-5).
Pairs by (seed, rep); 95% CI by bootstrap over paired runs.  Writes docs/16_poc3_closed_loop.csv."""
import json, os, csv, numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
RNG = np.random.default_rng(7)
TEST = set(range(6, 11))
SRC = {0: ['ns3_normal', 'ns3_poc3_normal'], 16: [], 64: ['ns3_congested_burst', 'ns3_poc3_burst'], 128: ['ns3_congested_burst', 'ns3_poc3_burst'], 256: ['ns3_congested_uniform', 'ns3_poc3_uniform']}
NEW = ['rand_A', 'adm_pq_A', 'adm_cost_A', 'adm_pace_A', 'rand_B', 'adm_pq_B', 'adm_pace_B']
OLD = ['primary_only', 'lifetime_rule', 'always_copy']
def load(r):
    out = {}
    for d in SRC[r]:
        p = os.path.join(ROOT, 'runs', d, 'results.jsonl')
        if not os.path.exists(p): continue
        for ln in open(p):
            x = json.loads(ln); s = x['summary']
            if s['r'] != r or s['seed'] not in TEST: continue
            hops = sum(len(row['B'].split('-')) - 1 for row in x['rows'] if row['copy'] and row['B'])
            out[(s['strategy'], s['seed'], s['rep'])] = dict(t2=s['timely_2s'], copies=s['copies'], hops=hops, t1=s['timely_1s'])
    return out
def pci(a, B=2000):
    a = np.asarray(a); bs = [a[RNG.integers(0, len(a), len(a))].mean() for _ in range(B)]
    return a.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)
rows = []; md = []
for r in (0, 64, 128, 256):
    D = load(r); keys = sorted({(s, rp) for (_, s, rp) in D})
    base = {k: D[('primary_only',) + k] for k in keys if ('primary_only',) + k in D}
    md.append(f'\n**r={r}**  (paired runs: {len(keys)})\n\n| policy | copies/run | copy hop-tx/run | on time <=2 s | gain vs primary [95% CI] | gain per 10 copies | vs LT (paired) [95% CI] | vs random admission, same nominal budget [95% CI] |\n|---|---|---|---|---|---|---|---|')
    for st in OLD + NEW:
        ks = [k for k in keys if (st,) + k in D and ('lifetime_rule',) + k in D]
        if not ks: continue
        t2 = np.array([D[(st,) + k]['t2'] for k in ks]); b = np.array([base[k]['t2'] for k in ks]); lt = np.array([D[('lifetime_rule',) + k]['t2'] for k in ks])
        cp = np.mean([D[(st,) + k]['copies'] for k in ks]); hp = np.mean([D[(st,) + k]['hops'] for k in ks])
        g, glo, ghi = pci(t2 - b); vl, vlo, vhi = pci(t2 - lt)
        RM = {'adm_pq_A': 'rand_A', 'adm_cost_A': 'rand_A', 'adm_pace_A': 'rand_A', 'adm_pq_B': 'rand_B', 'adm_pace_B': 'rand_B'}.get(st)
        if RM and all((RM,) + k in D for k in ks):
            vr, vrlo, vrhi = pci(t2 - np.array([D[(RM,) + k]['t2'] for k in ks])); vrs = f'{vr:+.3f} [{vrlo:+.3f},{vrhi:+.3f}] (vs {RM})'
        else: vr = vrlo = vrhi = float('nan'); vrs = '—'
        md.append(f'| {st} | {cp:.1f} | {hp:.1f} | {t2.mean():.3f} | {g:+.3f} [{glo:+.3f},{ghi:+.3f}] | {g*61/max(cp,1e-9)*10:.2f} msgs | ' + ('—' if st == 'lifetime_rule' else f'{vl:+.3f} [{vlo:+.3f},{vhi:+.3f}]') + f' | {vrs} |')
        rows.append(dict(r=r, policy=st, n_runs=len(ks), copies_per_run=round(cp, 2), copy_hop_tx_per_run=round(hp, 1), ontime_2s=round(t2.mean(), 4), gain_vs_primary=round(g, 4), gain_lo=round(glo, 4), gain_hi=round(ghi, 4),
                         vs_LT=round(vl, 4), vs_LT_lo=round(vlo, 4), vs_LT_hi=round(vhi, 4), vs_matched_random=round(vr, 4), vs_random_lo=round(vrlo, 4), vs_random_hi=round(vrhi, 4)))
print('\n'.join(md))
with open(os.path.join(ROOT, 'docs', '16_poc3_closed_loop.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
