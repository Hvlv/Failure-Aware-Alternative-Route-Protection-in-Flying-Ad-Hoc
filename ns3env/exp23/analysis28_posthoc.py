"""docs/28 post-hoc checks on the stored SRC runs (V4.3; written AFTER the predeclared SRC analysis was seen; descriptive, no multiplicity claim).
Per scenario paired differences (unit = seed, 20 seeds): DUP-S - SR-PO, REP-S - SR-PO, DUP-A - PO, REP-A - PO, SR-PO - PO, with bootstrap 95% CI and sign-flip p (unadjusted).
Nothing is re-simulated; nothing here changes a strategy or a rule.  Writes docs/28_srctrl_posthoc.md."""
import os, json, glob
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUN = os.path.join(H, '..', '..', 'runs', 'ns3_28_srctrl'); DOCS = os.path.join(H, '..', '..', 'docs')
PO, SRPO, DUPA, REPA, DUPS, REPS = 'primary_only', 'lt23:SRPO@0.5', 'lt23:E1@0.5', 'lt23:BSE1@0.5', 'lt23:SRE1@0.5', 'lt23:SRBSE1@0.5'
SCEN = [('mf24', 'base'), ('mf24', 'zone8'), ('mf24', 'hm'), ('mf24', 'hl1'), ('mf24', 'nohello'), ('mf96', 'base'), ('mf144', 'base')]
rng = np.random.default_rng(281)
D = {}
for f in sorted(glob.glob(os.path.join(RUN, 'w*.jsonl'))):
    for ln in open(f):
        o = json.loads(ln); s = o['summary']; rows = o['rows']
        D[(s['workload'], s['scenario'], s['strategy'], s['seed'])] = float(np.mean([bool(r['timely_2s']) for r in rows]))
seeds = sorted({k[3] for k in D})
def perm_p(d, n=20000):
    obs = abs(d.mean()); sg = rng.choice([-1, 1], size=(n, len(d))); return float(((np.abs((sg * d).mean(1)) >= obs - 1e-15).sum() + 1) / (n + 1))
def boot(d, n=10000):
    b = rng.choice(d, size=(n, len(d))).mean(1); return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))
out = ['# docs/28 SRC post-hoc per-scenario contrasts (descriptive; written after the predeclared SRC analysis was known)', '', f'Unit = seed ({len(seeds)} seeds); percentage points of messages delivered within 2 s; bootstrap 95% CI; unadjusted sign-flip p (floor 1/20001). No multiplicity claim.', '']
for a, b, nm in ((DUPS, SRPO, 'DUP-S - SR-PO'), (REPS, SRPO, 'REP-S - SR-PO'), (SRPO, PO, 'SR-PO - PO'), (DUPA, PO, 'DUP-A - PO'), (REPA, PO, 'REP-A - PO')):
    out += [f'## {nm}', '', '| scenario | mean | 95% CI | p | seeds + / - |', '|---|---|---|---|---|']
    for (w, c) in SCEN:
        d = np.array([D[(w, c, a, s)] - D[(w, c, b, s)] for s in seeds]) * 100; ci = boot(d)
        out.append(f'| {w} {c} | {d.mean():+.2f} | [{ci[0]:+.2f}, {ci[1]:+.2f}] | {perm_p(d):.4f} | {int((d > 0).sum())}/{int((d < 0).sum())} |')
    out.append('')
open(os.path.join(DOCS, '28_srctrl_posthoc.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
