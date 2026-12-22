"""docs/27 post-hoc message-level decomposition of LT+E1 - BS+E1 (written AFTER the pre-declared result was known; descriptive; not part of any declared family).
Messages are aligned by (workload, scenario, seed, msg id): the message schedule is identical for every strategy of a seed; network state diverges afterwards.  Category = what BS+E1 did with the message.
Contribution to the pooled difference = share x (timely LT+E1 - timely BS+E1), equal scenario weights (mean over scenarios of per-scenario pooled values)."""
import json, glob, os, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUN = os.path.join(H, '..', '..', 'runs', 'ns3_27_bse1')
E1, BSE = 'lt23:E1@0.5', 'lt23:BSE1@0.5'
data = collections.defaultdict(dict)
for f in glob.glob(os.path.join(RUN, 'w*.jsonl')):
    for ln in open(f):
        o = json.loads(ln); s = o['summary']
        if s['strategy'] in (E1, BSE): data[(s['workload'], s['scenario'], s['seed'])][s['strategy']] = {r['msg']: r for r in o['rows']}
SC = [('mf24', 'base'), ('mf24', 'zone8'), ('mf24', 'hm'), ('mf24', 'hl1'), ('mf24', 'nohello'), ('mf96', 'base'), ('mf144', 'base')]
cats = ['LT-flag replaced', 'E1-extra replaced', 'not replaced']
out = ['# docs/27 BS+E1 vs LT+E1: post-hoc message-level decomposition (descriptive)', '', 'Written after the pre-declared result was known; messages aligned by (scenario, seed, message id); category = what BS+E1 did. Contribution = share x (LT+E1 timely - BS+E1 timely), points of timely delivery; equal scenario weights.', '']
def cat(r):
    if r.get('replaced'): return 'LT-flag replaced' if r.get('risk') else 'E1-extra replaced'
    return 'not replaced'
def cat_e1(r):
    if r.get('copy'): return 'LT-flag copy' if r.get('risk') else 'E1-extra copy'
    return 'no copy'
tot = {c: [] for c in cats}; shr = {c: [] for c in cats}; ra = {c: [] for c in cats}; rb = {c: [] for c in cats}
per_sc = {}
for (w, sc) in SC:
    acc = {c: [0, 0, 0] for c in cats}
    for (ww, ss, seed), d in data.items():
        if (ww, ss) != (w, sc) or E1 not in d or BSE not in d: continue
        for m, rb_ in d[BSE].items():
            ra_ = d[E1].get(m)
            if ra_ is None: continue
            a = acc[cat(rb_)]; a[0] += 1; a[1] += bool(ra_['timely_2s']); a[2] += bool(rb_['timely_2s'])
    n = sum(a[0] for a in acc.values()); per_sc[(w, sc)] = {}
    for c in cats:
        a = acc[c]; sh = a[0] / n; ta = a[1] / a[0] if a[0] else 0.0; tb = a[2] / a[0] if a[0] else 0.0
        tot[c].append(sh * (ta - tb)); shr[c].append(sh); ra[c].append(ta); rb[c].append(tb); per_sc[(w, sc)][c] = sh * (ta - tb) * 100
out += ['| category (decided by BS+E1) | share of messages | timely LT+E1 | timely BS+E1 | contribution (points) |', '|---|---|---|---|---|']
for c in cats: out.append(f'| {c} | {np.mean(shr[c]):.3f} | {np.mean(ra[c]):.3f} | {np.mean(rb[c]):.3f} | {np.mean(tot[c]) * 100:+.2f} |')
out.append(f'| total | 1.000 | | | {sum(np.mean(tot[c]) for c in cats) * 100:+.2f} |'); out += ['', '## Contribution by scenario (points)', '', '| scenario | ' + ' | '.join(cats) + ' | total |', '|---|---|---|---|---|']
for k, v in per_sc.items(): out.append(f'| {k[0]} {k[1]} | ' + ' | '.join(f'{v[c]:+.2f}' for c in cats) + f' | {sum(v.values()):+.2f} |')
cats2 = ['LT-flag copy', 'E1-extra copy', 'no copy']; t2 = {c: [] for c in cats2}; h2 = {c: [] for c in cats2}; a2 = {c: [] for c in cats2}; b2 = {c: [] for c in cats2}
for (w, sc) in SC:
    acc = {c: [0, 0, 0] for c in cats2}
    for (ww, ss, seed), d in data.items():
        if (ww, ss) != (w, sc) or E1 not in d or BSE not in d: continue
        for m, ra_ in d[E1].items():
            rb_ = d[BSE].get(m)
            if rb_ is None: continue
            a = acc[cat_e1(ra_)]; a[0] += 1; a[1] += bool(ra_['timely_2s']); a[2] += bool(rb_['timely_2s'])
    n = sum(a[0] for a in acc.values())
    for c in cats2:
        a = acc[c]; sh = a[0] / n; ta = a[1] / a[0] if a[0] else 0.0; tb = a[2] / a[0] if a[0] else 0.0
        t2[c].append(sh * (ta - tb)); h2[c].append(sh); a2[c].append(ta); b2[c].append(tb)
out += ['', '## Same comparison with the category defined by what LT+E1 did (second view)', '', '| category (decided by LT+E1) | share | timely LT+E1 | timely BS+E1 | contribution (points) |', '|---|---|---|---|---|']
for c in cats2: out.append(f'| {c} | {np.mean(h2[c]):.3f} | {np.mean(a2[c]):.3f} | {np.mean(b2[c]):.3f} | {np.mean(t2[c]) * 100:+.2f} |')
out += ['', 'Reading limit: after the first message the two strategies have different queues, routes and AODV state, so the same message id is not in the same situation in both runs, and a category defined by one strategy\'s action selects different messages in the other run. Each strategy looks better on the messages it acted on (selection by divergence). The decomposition therefore cannot attribute the pooled difference to a mechanism; it is kept only for completeness. What can be said from the pre-declared analysis is the pooled and per-scenario difference, and from the cost table that BS+E1 used less accounted airtime.']
open(os.path.join(H, '..', '..', 'docs', '27_bse1_posthoc_message_level.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
