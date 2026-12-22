"""Paired differences of lifetime_rule (LT) vs the other risk-triggered strategies, seed-cluster bootstrap (5000 resamples, rng seed 0).
Reads runs/ns3_<suite>/results.jsonl; writes docs/15_paired_lt_ns3.csv"""
import json, os, csv, numpy as np, collections
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); rng = np.random.default_rng(0)
def pair(suite, r, a, b, key='timely_2s'):
    S = [json.loads(l)['summary'] for l in open(f'{ROOT}/runs/ns3_{suite}/results.jsonl')]
    d = collections.defaultdict(dict)
    for s in S:
        if s['r'] == r: d[(s['seed'], s['rep'])][s['strategy']] = s[key]
    per = collections.defaultdict(list)
    for (sd, rp), v in d.items():
        if a in v and b in v: per[sd].append(v[a] - v[b])
    m = np.array([np.mean(v) for v in per.values()]); bs = [rng.choice(m, len(m)).mean() for _ in range(5000)]
    return m.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)
rows = []
for suite, r in (('normal', 0), ('congested_burst', 16), ('congested_burst', 64), ('congested_burst', 128), ('congested_uniform', 256)):
    for b in ('better_single', 'no_shared_relays', 'spatial_sep'):
        m, lo, hi = pair(suite, r, 'lifetime_rule', b); rows.append(dict(suite=suite, r=r, comparison=f'lifetime_rule - {b}', diff_timely_2s=round(m, 4), ci95_lo=round(lo, 4), ci95_hi=round(hi, 4)))
with open(f'{ROOT}/docs/15_paired_lt_ns3.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(open(f'{ROOT}/docs/15_paired_lt_ns3.csv').read())
