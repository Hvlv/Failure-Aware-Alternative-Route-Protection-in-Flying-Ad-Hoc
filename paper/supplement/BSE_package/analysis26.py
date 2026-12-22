"""docs/27 BS+E1 analysis (rules fixed in docs/27_bse1_design_predeclared.md BEFORE any BSE-pool run).  Unit = seed; paired sign-flip permutation (20,000); paired bootstrap 95% CI (10,000); Holm within family.
Env A26_RUN selects the run folder.  Writes docs/27_bse1_results.md and docs/27_bse1_cells.csv.  Nothing here changes any strategy or threshold."""
import os, json, glob, csv, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUN = os.environ.get('A26_RUN', os.path.join(H, '..', '..', 'runs', 'ns3_27_bse1')); DOCS = os.path.join(H, '..', '..', 'docs')
E1, BSE, BS = 'lt23:E1@0.5', 'lt23:BSE1@0.5', 'better_single'
SCEN = [('mf24', 'base'), ('mf24', 'zone8'), ('mf24', 'hm'), ('mf24', 'hl1'), ('mf24', 'nohello'), ('mf96', 'base'), ('mf144', 'base')]
rng = np.random.default_rng(27)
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
            timely=float(np.mean([bool(r['timely_2s']) for r in rows])), copies=s['copies'] / n, replaced=s['replaced'] / n, air_copy=s['air_copy'],
            air_all=sum(v for k, v in s.items() if k.startswith('air_') and k != 'air_bg'), risk_share=s['risk_share'])
seeds = sorted({k[3] for k in D}); out = ['# docs/27 BS+E1 (replacement under the E1 trigger): results exactly as obtained', '',
    f'Run folder `runs/ns3_27_bse1`; fresh seeds 5401-5443; analysis rules fixed in `docs/27_bse1_design_predeclared.md` before the first run. Seeds with all 21 cells: ', '']
full = [s for s in seeds if all((w, sc, st, s) in D for (w, sc) in SCEN for st in (E1, BSE, BS))]; out[-2] += f'{len(full)} of {len(seeds)}.'; out.append('')
def pooled(a, b, key='timely', sc=None):
    L = SCEN if sc is None else [sc]; return np.array([np.mean([D[(w, c, a, s)][key] - D[(w, c, b, s)][key] for (w, c) in L]) for s in full]) * (100 if key == 'timely' else 1)
def line(name, d):
    ci = boot_ci(d); return name, float(d.mean()), ci, perm_p(d), int((d > 0).sum()), int((d < 0).sum())
def verdict(m, ci, ph, pos, neg):
    if ph < 0.05 and ci[0] > 0: return f'SUPPORTED ({pos})'
    if ph < 0.05 and ci[1] < 0: return f'SUPPORTED ({neg})'
    return 'not supported / inconclusive (not read as equivalence)'
if len(full) >= 2:
    P = line('LT+E1 - BS+E1', pooled(E1, BSE)); out += ['## 1. Primary contrast (pooled, equal scenario weights, unit = seed; percentage points)', '', '| contrast | n | mean | 95% CI | permutation p | seeds + / - | reading |', '|---|---|---|---|---|---|---|',
        f'| {P[0]} | {len(full)} | {P[1]:+.2f} | [{P[2][0]:+.2f}, {P[2][1]:+.2f}] | {P[3]:.4f} | {P[4]}/{P[5]} | {verdict(P[1], P[2], P[3], "LT+E1 better", "BS+E1 better")} |', '']
    S2 = [line('BS+E1 - BS (E1 trigger on replacement)', pooled(BSE, BS)), line('LT+E1 - BS (VAL10 contrast on fresh seeds)', pooled(E1, BS))]; hp = holm([x[3] for x in S2])
    out += ['## 2. Secondary family (Holm over 2)', '', '| contrast | mean | 95% CI | permutation p | Holm p | seeds + / - | reading |', '|---|---|---|---|---|---|---|']
    for x, h in zip(S2, hp): out.append(f'| {x[0]} | {x[1]:+.2f} | [{x[2][0]:+.2f}, {x[2][1]:+.2f}] | {x[3]:.4f} | {h:.4f} | {x[4]}/{x[5]} | {verdict(x[1], x[2], h, "first better", "second better")} |')
    out += ['', '## 3. Per scenario, LT+E1 - BS+E1 (exploratory; Holm over 7)', '', '| scenario | mean | 95% CI | p | Holm p | seeds + / - |', '|---|---|---|---|---|---|']
    R = [line(f'{w} {c}', pooled(E1, BSE, sc=(w, c))) for (w, c) in SCEN]; hp = holm([x[3] for x in R])
    for x, h in zip(R, hp): out.append(f'| {x[0]} | {x[1]:+.2f} | [{x[2][0]:+.2f}, {x[2][1]:+.2f}] | {x[3]:.4f} | {h:.4f} | {x[4]}/{x[5]} |')
    out += ['', '## 4. Mean timely delivery (%) and cost per strategy (pooled over scenarios and seeds, equal scenario weights)', '', '| strategy | timely % | extra copies/msg | replacements/msg | source-routed airtime s/run | accounted airtime s/run |', '|---|---|---|---|---|---|']
    for st, nm in ((E1, 'LT+E1'), (BSE, 'BS+E1'), (BS, 'BS')):
        g = lambda k: np.mean([np.mean([D[(w, c, st, s)][k] for (w, c) in SCEN]) for s in full]); out.append(f'| {nm} | {100 * g("timely"):.2f} | {g("copies"):.4f} | {g("replaced"):.4f} | {g("air_copy"):.3f} | {g("air_all"):.3f} |')
    out += ['', '## 5. Paired cost differences LT+E1 - BS+E1 (95% bootstrap CI)', '']
    for k, nm in (('copies', 'extra copies/msg'), ('replaced', 'replacements/msg'), ('air_copy', 'source-routed airtime s/run'), ('air_all', 'accounted airtime s/run')):
        d = pooled(E1, BSE, key=k); ci = boot_ci(d); out.append(f'* {nm}: {d.mean():+.4f} [{ci[0]:+.4f}, {ci[1]:+.4f}]')
    with open(os.path.join(DOCS, '27_bse1_cells.csv'), 'w', newline='') as fh:
        w_ = csv.writer(fh); w_.writerow(['w', 'sc', 'seed', 'strategy', 'timely', 'copies', 'replaced', 'air_copy', 'air_all'])
        for (w, c, st, s), v in sorted(D.items()): w_.writerow([w, c, s, st, v['timely'], v['copies'], v['replaced'], v['air_copy'], v['air_all']])
RN = lambda st: st.startswith('lt23:BSRND@')
for k in list(D):
    if RN(k[2]): D[(k[0], k[1], 'BSRND', k[3])] = D.pop(k)
if all((w, sc, 'BSRND', s) in D for (w, sc) in SCEN for s in full) and len(full) >= 2:
    BR = 'BSRND'; out += ['', '## 6. Amendment A1 (control added after the primary result was known; exploratory): budget-matched random replacement (BS+RND)', '',
        'BS+RND replaces a random share of the eligible messages equal to the realised E1 replacement rate of the BS+E1 run of the same scenario and seed.', '', '| contrast | mean | 95% CI | permutation p | Holm p (over 2) | seeds + / - |', '|---|---|---|---|---|---|']
    Q = [line('BS+E1 - BS+RND (value of E1 selection under replacement)', pooled(BSE, BR)), line('LT+E1 - BS+RND', pooled(E1, BR))]; hq = holm([x[3] for x in Q])
    for x, h in zip(Q, hq): out.append(f'| {x[0]} | {x[1]:+.2f} | [{x[2][0]:+.2f}, {x[2][1]:+.2f}] | {x[3]:.4f} | {h:.4f} | {x[4]}/{x[5]} |')
    g = lambda k: np.mean([np.mean([D[(w, c, BR, s)][k] for (w, c) in SCEN]) for s in full]); out += ['', f'BS+RND: timely {100 * g("timely"):.2f}%, replacements/msg {g("replaced"):.4f}, source-routed airtime {g("air_copy"):.3f} s/run, accounted airtime {g("air_all"):.3f} s/run.']
    bud = pooled(BR, BSE, key='replaced'); out.append(f'Budget match (BS+RND - BS+E1 replacements/msg): {bud.mean():+.4f} [{boot_ci(bud)[0]:+.4f}, {boot_ci(bud)[1]:+.4f}]')
open(os.path.join(DOCS, '27_bse1_results.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
