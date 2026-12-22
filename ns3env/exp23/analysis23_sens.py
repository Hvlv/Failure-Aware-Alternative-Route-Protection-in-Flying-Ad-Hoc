"""docs/23: how often would a different predicted hop delay change the LT decision (decision-level, development seeds)"""
import json, glob, os, collections, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..', 'runs', 'ns3_23_sens')
cnt = collections.defaultdict(lambda: collections.Counter()); tt = collections.defaultdict(list)
for f in glob.glob(os.path.join(R, 'w*.jsonl')):
    for ln in open(f):
        o = json.loads(ln); s = o['summary']
        for r in o['rows']:
            if not r['sens']: continue
            v = {}
            for part in r['sens'].split('|'):
                nm, flags, T = part.split(':'); v[nm] = (flags, float(T))
            key = (s['workload'], s['scenario']); base = v['k1'][0]
            cnt[key]['n'] += 1; cnt[key]['risk_k1'] += int(base[0] == '0'); cnt[key]['copy_k1'] += int(base[1])
            cnt[key]['perhop_vs_wholeroute_differs_k1'] += int(base[1] != base[2])
            for nm in ('P2', 'k10', 'k50', 'k100', 'k300'):
                fl = v[nm][0]; cnt[key]['okP_flip_' + nm] += int(fl[0] != base[0]); cnt[key]['copy_flip_' + nm] += int(fl[1] != base[1]); cnt[key]['ph_vs_wr_differs_' + nm] += int(fl[1] != fl[2])
            tt[key].append(v['k1'][1])
L = ['# docs/23 sensitivity of the LT decision to the predicted hop delays (development seeds 5171-5176, LT = lifetime_rule, info mode, mf workloads)', '',
     'For every message the LT decision was recomputed on the SAME network state with other predicted hop delays: P2 = per-node EWMA service time reported in the 48-B state reports; kN = all hop delays multiplied by N (N = 10 ... 300, i.e. up to far larger than any queue-induced error observed). Counts are per decision.', '',
     '| scenario | decisions | primary flagged at risk (not per-hop OK) | LT copies sent | Per-Hop vs Whole-Route-T disagree (k1) | copy flips: P2 | k10 | k50 | k100 | k300 | per-hop-OK flips: P2 | k10 | k50 | k100 | k300 | max T (s) at k1 |', '|' + '---|' * 16]
for k, c in sorted(cnt.items()):
    n = c['n']; L.append(f"| {k[0]} {k[1]} | {n} | {c['risk_k1']/n:.3f} | {c['copy_k1']/n:.3f} | {c['perhop_vs_wholeroute_differs_k1']} | " + ' | '.join(str(c['copy_flip_' + x]) for x in ('P2', 'k10', 'k50', 'k100', 'k300')) + ' | ' + ' | '.join(str(c['okP_flip_' + x]) for x in ('P2', 'k10', 'k50', 'k100', 'k300')) + f" | {max(tt[k]):.3f} |")
L += ['', 'Per-Hop vs Whole-Route-T disagreement under scaled delays (decisions where the two feasibility rules would choose differently):', '', '| scenario | k1 | P2 | k10 | k50 | k100 | k300 |', '|---|---|---|---|---|---|---|']
for k, c in sorted(cnt.items()): L.append(f"| {k[0]} {k[1]} | {c['perhop_vs_wholeroute_differs_k1']} | {c['ph_vs_wr_differs_P2']} | {c['ph_vs_wr_differs_k10']} | {c['ph_vs_wr_differs_k50']} | {c['ph_vs_wr_differs_k100']} | {c['ph_vs_wr_differs_k300']} |")
open(os.path.join(H, '..', '..', 'docs', '23_lt_sensitivity.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
