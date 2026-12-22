"""docs/27 offline feature-subset comparison for the miss-probability model (post-hoc, descriptive; NO simulation; E1 and tau stay frozen).
Train on FIT5 (seeds 5171-5176, primary_only runs, period 2 s = the data that produced docs/23_cal23.json) with the SAME procedure (pred23.fit_logit, l2 = 1, standardised);
evaluate on TEST7 (seeds 5181-5200, independent, primary_only runs). Label = the primary missed the 2 s deadline (intervention-free: primary_only runs). Routed messages only (as in training).
Predictive performance on a log of primary-only runs does NOT establish network performance of any model inside the closed loop."""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.argv = [sys.argv[0]]
import diag23 as D, pred23 as Pm, analysis23_fit as AF
def table(name):
    M, S = AF.build(name); M = [m for m in M if m['period'] == 2.0]; R = [m for m in M if m['Psrc'] != 'none' and len(m['q'])]
    return (np.array([Pm.feats(m) for m in R]), np.array([not m['timely'] for m in R]), np.array([m['seed'] for m in R]), np.array([f"{m['workload']}:{m['scenario']}" for m in R]))
Xtr, ytr, str_, _ = table('fit5b'); Xte, yte, ste, sce = table('test7')
cal = json.load(open(os.path.join(H, '..', '..', 'docs', '23_cal23.json')))
full = Pm.fit_logit(Xtr, ytr); dw = float(np.max(np.abs(np.array(full['w']) - np.array(cal['logit']['w']))))
out = ['# docs/27 Offline feature-subset comparison (post-hoc, descriptive; nothing re-simulated; E1 unchanged)', '',
       f'Training: FIT5 primary_only runs, {len(ytr)} routed messages (stored cal23 n_routed = {cal["n_routed"]}), seeds {sorted(set(str_))}. Evaluation: TEST7 primary_only runs, {len(yte)} routed messages, {len(set(ste))} seeds ({min(ste)}-{max(ste)}), miss rate {yte.mean():.3f}.',
       f'Check: refitting all 8 features on this training table reproduces the frozen E1 coefficients (max |difference| = {dw:.2e}).', '',
       'Feature groups (pred23.FEAT_NAMES indices): hop = hops; routing = f_D (no UP AODV entry at source), f_RL (reported relay AODV flag), Psrc_graph; queue = sum_q_reported, max_q_reported; channel+age = mean_report_age, max_cbr.', '']
G = {'Hop only': [0], 'Routing only': [3, 4, 5], 'Queue only': [1, 2], 'Hop + routing': [0, 3, 4, 5], 'Hop + routing + queue': [0, 1, 2, 3, 4, 5], 'Full E1 (8 features)': list(range(8))}
def met(p, y):
    b = np.mean((p - y) ** 2); b0 = np.mean((y.mean() - y) ** 2); f = p >= 0.5
    return dict(auc=Pm.auc(p, y), brier_skill=1 - b / b0, prec=float(y[f].mean()) if f.any() else float('nan'), rec=float(f[y == 1].mean()), flagged=float(f.mean()))
P = {}; rows = []
for nm, cols in G.items():
    mod = Pm.fit_logit(Xtr[:, cols], ytr); P[nm] = Pm.predict_logit(mod, Xte[:, cols]); rows.append((nm, met(P[nm], yte.astype(float))))
rng = np.random.default_rng(27); seeds = sorted(set(ste)); idx = {s: np.where(ste == s)[0] for s in seeds}
def auc_seedwise(p): return np.array([Pm.auc(p[idx[s]], yte[idx[s]]) for s in seeds])
A = {nm: auc_seedwise(P[nm]) for nm in G}
out += ['## Pooled TEST7 (all conditions)', '', '| model | features | AUC | Brier skill | precision @0.5 | recall @0.5 | share flagged @0.5 | AUC full - model, seed-paired [95% bootstrap CI] |', '|---|---|---|---|---|---|---|---|']
for nm, m in rows:
    d = A['Full E1 (8 features)'] - A[nm]; b = rng.choice(d, size=(10000, len(d))).mean(1)
    out.append(f'| {nm} | {len(G[nm])} | {m["auc"]:.3f} | {m["brier_skill"]:.3f} | {m["prec"]:.3f} | {m["rec"]:.3f} | {m["flagged"]:.3f} | {d.mean():+.3f} [{np.percentile(b, 2.5):+.3f}, {np.percentile(b, 97.5):+.3f}] |')
out += ['', '## AUC by condition (TEST7)', '', '| condition | n | miss rate | ' + ' | '.join(G) + ' |', '|---|---|---|' + '---|' * len(G)]
for c in sorted(set(sce)):
    k = sce == c; out.append(f'| {c} | {k.sum()} | {yte[k].mean():.3f} | ' + ' | '.join(f'{Pm.auc(P[nm][k], yte[k]):.3f}' for nm in G) + ' |')
out += ['', 'Reading: AUC ranks messages by risk; it does not show that a model selects the same messages inside the closed loop, where a trigger changes load, queues and routing. No alternative model was run in the network, and E1 is not replaced by any of these results.']
open(os.path.join(H, '..', '..', 'docs', '27_feature_ablation.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
