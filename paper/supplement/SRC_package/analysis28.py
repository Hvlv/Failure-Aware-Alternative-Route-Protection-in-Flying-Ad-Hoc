"""docs/28 source-routing control analysis (rules fixed in docs/28_srctrl_design_predeclared.md BEFORE any SRC-pool run).  Unit = seed; paired sign-flip permutation (20,000); paired bootstrap 95% CI (10,000); Holm within family.
Env A28_RUN selects the run folder, A28_OUT the output stem.  Writes docs/28_srctrl_results.md and docs/28_srctrl_cells.csv.  Nothing here changes any strategy or threshold."""
import os, json, glob, csv
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUN = os.environ.get('A28_RUN', os.path.join(H, '..', '..', 'runs', 'ns3_28_srctrl')); DOCS = os.environ.get('A28_OUT', os.path.join(H, '..', '..', 'docs'))
PO, SRPO, DUPA, REPA, DUPS, REPS = 'primary_only', 'lt23:SRPO@0.5', 'lt23:E1@0.5', 'lt23:BSE1@0.5', 'lt23:SRE1@0.5', 'lt23:SRBSE1@0.5'
ARMS = [PO, SRPO, DUPA, REPA, DUPS, REPS]; NAME = {PO: 'PO (AODV primary only)', SRPO: 'SR-PO (source-routed primary only)', DUPA: 'DUP-A (LT+E1, AODV primary)', REPA: 'REP-A (BS+E1, AODV primary)', DUPS: 'DUP-S (duplication, source-routed primary)', REPS: 'REP-S (replacement, source-routed primary)'}
SCEN = [('mf24', 'base'), ('mf24', 'zone8'), ('mf24', 'hm'), ('mf24', 'hl1'), ('mf24', 'nohello'), ('mf96', 'base'), ('mf144', 'base')]
rng = np.random.default_rng(28)
def perm_p(d, n=20000):
    d = np.asarray(d, float); obs = abs(d.mean()); sg = rng.choice([-1, 1], size=(n, len(d))); return float(((np.abs((sg * d).mean(1)) >= obs - 1e-15).sum() + 1) / (n + 1))
def boot_ci(d, n=10000):
    d = np.asarray(d, float); b = rng.choice(d, size=(n, len(d))).mean(1); return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))
def holm(ps):
    idx = np.argsort(ps); m = len(ps); out = [None] * m; run = 0.0
    for r, i in enumerate(idx): run = max(run, (m - r) * ps[i]); out[i] = min(1.0, run)
    return out
D = {}
for f in sorted(glob.glob(os.path.join(RUN, 'w*.jsonl'))):
    for ln in open(f):
        try: o = json.loads(ln)
        except Exception: continue
        s = o['summary']; rows = o['rows']; n = len(rows)
        D[(s['workload'], s['scenario'], s['strategy'], s['seed'])] = dict(
            timely=float(np.mean([bool(r['timely_2s']) for r in rows])), copies=s['copies'] / n, replaced=s['replaced'] / n,
            srp=float(np.mean([bool(r.get('sr_primary')) for r in rows])), nop=float(np.mean([r.get('Psrc') == 'none' for r in rows])),
            air_copy=s['air_copy'], air_primary=s['air_primary'], air_all=sum(v for k, v in s.items() if k.startswith('air_') and k != 'air_bg'))
seeds = sorted({k[3] for k in D}); full = [s for s in seeds if all((w, c, a, s) in D for (w, c) in SCEN for a in ARMS)]
out = ['# docs/28 Source-routing control (V4.3): results exactly as obtained', '',
       f'Run folder `runs/ns3_28_srctrl`; fresh seeds 5501-5520; analysis rules fixed in `docs/28_srctrl_design_predeclared.md` before the first run. Seeds with all 42 cells (6 arms x 7 scenarios): {len(full)} of {len(seeds)} seeds present (planned 20).', '']
def pooled(a, b, key='timely', sc=None):
    L = SCEN if sc is None else [sc]; return np.array([np.mean([D[(w, c, a, s)][key] - D[(w, c, b, s)][key] for (w, c) in L]) for s in full]) * (100 if key == 'timely' else 1)
def line(name, d):
    ci = boot_ci(d); return name, float(d.mean()), ci, perm_p(d), int((d > 0).sum()), int((d < 0).sum()), float(d.std(ddof=1))
def verdict(m, ci, ph, pos, neg):
    if ph < 0.05 and ci[0] > 0: return f'SUPPORTED ({pos})'
    if ph < 0.05 and ci[1] < 0: return f'SUPPORTED ({neg})'
    return 'not supported / inconclusive (not read as equivalence)'
if len(full) >= 2:
    P = line('DUP-S - REP-S (duplication minus replacement, matched source-routed forwarding)', pooled(DUPS, REPS))
    out += ['## 1. Primary contrast (pooled, equal scenario weights, unit = seed; percentage points of messages delivered within 2 s)', '', '| contrast | n seeds | mean | 95% CI | permutation p | seeds + / - | reading |', '|---|---|---|---|---|---|---|',
            f'| {P[0]} | {len(full)} | {P[1]:+.2f} | [{P[2][0]:+.2f}, {P[2][1]:+.2f}] | {P[3]:.4f} | {P[4]}/{P[5]} | {verdict(P[1], P[2], P[3], "duplication better", "replacement better")} |', '']
    S2 = [line('SR-PO - PO (source routing alone, primary-only)', pooled(SRPO, PO)), line('DUP-S - SR-PO (duplication vs source-routed primary-only)', pooled(DUPS, SRPO)), line('REP-S - SR-PO (replacement vs source-routed primary-only)', pooled(REPS, SRPO))]; hp = holm([x[3] for x in S2])
    out += ['## 2. Secondary family (Holm over 3)', '', '| contrast | mean | 95% CI | permutation p | Holm p | seeds + / - | reading |', '|---|---|---|---|---|---|---|']
    for x, h in zip(S2, hp): out.append(f'| {x[0]} | {x[1]:+.2f} | [{x[2][0]:+.2f}, {x[2][1]:+.2f}] | {x[3]:.4f} | {h:.4f} | {x[4]}/{x[5]} | {verdict(x[1], x[2], h, "first better", "second better")} |')
    X = [line('DUP-A - REP-A (LT+E1 - BS+E1, AODV primary; BSE found -1.17)', pooled(DUPA, REPA)),
         line('interaction: (DUP-A - REP-A) - (DUP-S - REP-S)', pooled(DUPA, REPA) - pooled(DUPS, REPS)),
         line('DUP-A - PO (LT+E1 over stock AODV)', pooled(DUPA, PO)), line('REP-A - PO (BS+E1 over stock AODV)', pooled(REPA, PO)),
         line('DUP-S - DUP-A (source-routed vs AODV primary, duplication)', pooled(DUPS, DUPA)), line('REP-S - REP-A (source-routed vs AODV primary, replacement)', pooled(REPS, REPA))]
    out += ['', '## 3. Exploratory contrasts (no multiplicity correction; interpret with care)', '', '| contrast | mean | 95% CI | permutation p | seeds + / - | SD of per-seed difference |', '|---|---|---|---|---|---|']
    for x in X: out.append(f'| {x[0]} | {x[1]:+.2f} | [{x[2][0]:+.2f}, {x[2][1]:+.2f}] | {x[3]:.4f} | {x[4]}/{x[5]} | {x[6]:.2f} |')
    R = [line(f'{w} {c}', pooled(DUPS, REPS, sc=(w, c))) for (w, c) in SCEN]; hp = holm([x[3] for x in R])
    out += ['', '## 4. Per scenario, DUP-S - REP-S (exploratory; Holm over 7)', '', '| scenario | mean | 95% CI | p | Holm p | seeds + / - |', '|---|---|---|---|---|---|']
    for x, h in zip(R, hp): out.append(f'| {x[0]} | {x[1]:+.2f} | [{x[2][0]:+.2f}, {x[2][1]:+.2f}] | {x[3]:.4f} | {h:.4f} | {x[4]}/{x[5]} |')
    out += ['', '## 5. Mean timely delivery (%) and cost per arm (pooled over scenarios and seeds, equal scenario weights)', '', '| arm | timely % | extra copies/msg | replacements/msg | source-routed primary share | no-P (AODV fallback) share | accounted airtime s/run |', '|---|---|---|---|---|---|---|']
    for a in ARMS:
        g = lambda k: np.mean([np.mean([D[(w, c, a, s)][k] for (w, c) in SCEN]) for s in full]); out.append(f'| {NAME[a]} | {100 * g("timely"):.2f} | {g("copies"):.4f} | {g("replaced"):.4f} | {g("srp"):.3f} | {g("nop"):.3f} | {g("air_all"):.3f} |')
    out += ['', '## 6. Paired cost differences (95% bootstrap CI)', '']
    for (a, b, nm) in ((DUPS, REPS, 'DUP-S - REP-S'), (DUPA, REPA, 'DUP-A - REP-A')):
        for k, kn in (('copies', 'extra copies/msg'), ('replaced', 'replacements/msg'), ('air_all', 'accounted airtime s/run')):
            d = pooled(a, b, key=k); ci = boot_ci(d); out.append(f'* {nm}, {kn}: {d.mean():+.4f} [{ci[0]:+.4f}, {ci[1]:+.4f}]')
    out += ['', '## 7. Mean timely delivery (%) per arm and scenario', '', '| arm | ' + ' | '.join(f'{w} {c}' for w, c in SCEN) + ' |', '|---|' + '---|' * len(SCEN)]
    for a in ARMS: out.append(f'| {NAME[a]} | ' + ' | '.join(f'{100 * np.mean([D[(w, c, a, s)]["timely"] for s in full]):.2f}' for (w, c) in SCEN) + ' |')
    with open(os.path.join(DOCS, '28_srctrl_cells.csv'), 'w', newline='') as fh:
        w_ = csv.writer(fh); w_.writerow(['w', 'sc', 'seed', 'strategy', 'timely', 'copies', 'replaced', 'sr_primary_share', 'nop_share', 'air_all'])
        for (w, c, st, s), v in sorted(D.items()): w_.writerow([w, c, s, st, v['timely'], v['copies'], v['replaced'], v['srp'], v['nop'], v['air_all']])
open(os.path.join(DOCS, '28_srctrl_results.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
