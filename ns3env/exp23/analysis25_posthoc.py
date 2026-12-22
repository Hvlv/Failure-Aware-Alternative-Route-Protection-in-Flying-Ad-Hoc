"""POST-HOC message-level decomposition of VAL10 (not part of the pre-declared families; written after the confirmatory result was known).
Messages are aligned across strategies by (workload, scenario, seed, msg id): the message schedule (source, generation time) is the same for every strategy of a seed;
network state diverges afterwards.  Categories are defined by what LT+E1 did with the message.  Contribution of a category to (LT+E1 - X) = share of messages x difference in timely rate."""
import json, glob, collections, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUN = os.path.join(H, '..', '..', 'runs', 'ns3_25_val10')
S = {'E1': 'lt23:E1@0.5', 'BS': 'better_single', 'LT': 'lifetime_rule', 'PO': 'primary_only', 'AC': 'always_copy'}
data = collections.defaultdict(dict)       # (w,sc,seed) -> strategy -> {msg: (timely, risk, copy)}
for f in glob.glob(os.path.join(RUN, 'w*.jsonl')):
    for line in open(f):
        r = json.loads(line); s = r['summary']; st = 'RND' if s['strategy'].startswith('lt23:RND@') else s['strategy']
        data[(s['workload'], s['scenario'], s['seed'])][st] = {x['msg']: (bool(x['timely_2s']), bool(x['risk']), bool(x['copy']), x.get('extra_trig')) for x in r['rows']}
scs = [('mf24', 'base'), ('mf24', 'zone8'), ('mf24', 'hm'), ('mf24', 'hl1'), ('mf24', 'nohello'), ('mf96', 'base'), ('mf144', 'base')]
cats = ['LT-trigger copy', 'E1-extra copy', 'no copy']
out = ['# docs/25 VAL10: post-hoc message-level decomposition of the pooled gains', '',
       'Written after the confirmatory result was known; not part of the pre-declared families; descriptive. Messages aligned by (scenario, seed, message id); category = what LT+E1 did with the message (LT trigger copy: LT risk flag and copy sent; E1-extra copy: copy sent although LT did not flag; no copy). Contribution = category share of messages x (timely rate of LT+E1 - timely rate of the other strategy on the same messages); contributions sum to the pooled difference (mean over the seven scenarios of the per-scenario difference).', '']
res = {}
NAME = {'RND': 'RND', 'BS': 'better_single', 'LT': 'lifetime_rule', 'PO': 'primary_only'}
for X in ('RND', 'BS', 'LT', 'PO'):
    tab = {c: [] for c in cats}; tot = []
    rates = {c: {'E1': [], X: []} for c in cats}; shares = {c: [] for c in cats}
    for (w, sc) in scs:
        acc = {c: [0, 0, 0] for c in cats}   # n, e1 timely, x timely
        for (ww, ss, seed), d in data.items():
            if (ww, ss) != (w, sc) or 'lt23:E1@0.5' not in d or NAME[X] not in d: continue
            e, x = d['lt23:E1@0.5'], d[NAME[X]]
            for m, (t, risk, cp, xt) in e.items():
                if m not in x: continue
                c = 'no copy' if not cp else ('LT-trigger copy' if risk else 'E1-extra copy')
                a = acc[c]; a[0] += 1; a[1] += t; a[2] += x[m][0]
        n = sum(a[0] for a in acc.values())
        for c in cats:
            a = acc[c]
            if a[0] == 0: tab[c].append(0.0); continue
            tab[c].append(a[0] / n * (a[1] / a[0] - a[2] / a[0])); shares[c].append(a[0] / n)
            rates[c]['E1'].append(a[1] / a[0]); rates[c][X].append(a[2] / a[0])
        tot.append(sum(tab[c][-1] for c in cats))
    res[X] = (np.mean(tot), {c: np.mean(tab[c]) for c in cats}, {c: np.mean(shares[c]) for c in cats}, {c: (np.mean(rates[c]['E1']), np.mean(rates[c][X])) for c in cats})
    out += [f'## LT+E1 minus {"matched random" if X=="RND" else X}: pooled difference {res[X][0]*100:+.2f} points', '',
            '| category (decided by LT+E1) | share of messages | timely rate LT+E1 | timely rate ' + X + ' | contribution (points) |', '|---|---|---|---|---|']
    for c in cats:
        out.append(f'| {c} | {res[X][2][c]:.3f} | {res[X][3][c][0]:.3f} | {res[X][3][c][1]:.3f} | {res[X][1][c]*100:+.2f} |')
    out.append('')
open(os.path.join(H, '..', '..', 'docs', '25_posthoc_message_level.md'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
