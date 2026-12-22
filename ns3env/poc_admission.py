"""PoC1 + PoC2 for the 'deadline-aware second-copy admission' direction, from EXISTING ns-3 always_copy rows
(no new simulation; calibration seeds 1-10 only).

PoC1  failure correlation: P(copy ok | primary late) vs P(copy ok | primary ok), joint-failure ratio vs independence,
      by load level.
PoC2  offline admission frontier: which messages should receive the copy?  Score = p_f * q_b, with
      p_f = P(primary late | features), q_b = P(copy on time | primary late, features), fitted on seeds 1-5 and tested on 6-10
      (and vice versa).  Compared at matched copy budget with: LT's own trigger flag, random admission, p_f only, and an oracle.

CAVEAT (printed in every table): all rows come from always_copy runs, i.e. with every available copy in the network.  A selective
policy would load the channel less, so q_b measured here is a lower bound for it; and p_f is measured under always_copy load.
This is a *feasibility screen*, not a performance claim; PoC3 (closed loop) is the real test.

Usage: python ns3env/poc_admission.py   -> docs/16_poc1_failure_correlation.csv, docs/16_poc2_frontier.csv
"""
import json, os, csv, math, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
D = 2.0
CALIB = set(range(1, 11))
RNG = np.random.default_rng(20261213)

def load(name):
    out = []
    for ln in open(os.path.join(ROOT, 'runs', f'ns3_{name}', 'results.jsonl')):
        d = json.loads(ln); s = d['summary']
        assert s['seed'] in CALIB, 'only calibration seeds 1-10 may be used'
        for r in d['rows']:
            r = dict(r); r['run'] = (name, s['seed'], s['rep'], s['r'], s['strategy']); out.append(r)
    return out

def ok(r, key):
    a = r.get(key); return a is not None and a - r['gen'] <= D

def feats(r):
    P = [x for x in r['P'].split('-') if x != ''] if r['P'] else []
    B = [x for x in r['B'].split('-') if x != ''] if r['B'] else []
    q = [float(x) for x in r['qHat'].split(';') if x != ''] if r['qHat'] else [0.0]
    f = dict(
        aodv=float(r['Psrc'] == 'aodv'), graph=float(r['Psrc'] == 'graph'),
        hopsP=len(P) - 1 if P else 0, hopsB=len(B) - 1 if B else 0,
        shared=len((set(P[1:-1]) & set(B[1:-1]))) if (P and B) else 0,
        qmax=max(q), qsum=sum(q), logLP=math.log1p(r['LP']) if r['LP'] == r['LP'] else 0.0,
        TP=r['TP'] if r['TP'] == r['TP'] else 0.0,
        logLB=math.log1p(r['LB']) if r['LB'] == r['LB'] else 0.0, AM=r['AM'] if r['AM'] == r['AM'] else 0.0,
        nCand=r['nCand'], nFeas=r['nFeas'])
    return f
PF_KEYS = ['aodv', 'graph', 'hopsP', 'qmax', 'qsum', 'logLP', 'TP', 'nCand', 'nFeas']          # known at decision time, about the PRIMARY
QB_KEYS = ['aodv', 'graph', 'hopsB', 'shared', 'qmax', 'qsum', 'logLB', 'AM', 'hopsP', 'logLP']  # about the BACKUP and its overlap with the primary

def mat(rows, keys):
    X = np.array([[feats(r)[k] for k in keys] for r in rows], float)
    return X

def fit(X, y):
    mu, sd = X.mean(0), X.std(0) + 1e-9
    m = LogisticRegression(C=1.0, max_iter=500).fit((X - mu) / sd, y)
    return lambda Z: m.predict_proba((Z - mu) / sd)[:, 1]

def boot(fn, runs_idx, B=1000):
    """cluster bootstrap over runs; fn(list of row-index arrays) -> float"""
    keys = list(runs_idx); est = fn(np.concatenate([runs_idx[k] for k in keys]))
    bs = []
    for _ in range(B):
        pick = RNG.integers(0, len(keys), len(keys))
        bs.append(fn(np.concatenate([runs_idx[keys[i]] for i in pick])))
    return est, np.percentile(bs, 2.5), np.percentile(bs, 97.5)

SUITES = [('normal', 0), ('congested_burst', 16), ('congested_burst', 64), ('congested_burst', 128), ('congested_uniform', 256)]
rows_all = {}
for nm in ('normal', 'congested_burst', 'congested_uniform'):
    for r in load(nm):
        if r['run'][4] == 'always_copy': rows_all.setdefault((nm, r['run'][3]), []).append(r)

CAV = ('All numbers are measured inside always_copy runs (every available copy is sent), so channel load is that of always_copy; '
       'a selective policy loads the channel less. Offline replay, feasibility screen only.')
print('CAVEAT:', CAV, '\n')
poc1 = []; poc2 = []; STORE = []
print('### PoC1. Failure correlation between the primary and the copy (messages that had a candidate backup; on time = <=2 s)\n')
print('| load | msgs with copy | P(primary late) | P(copy late) | P(both late) | independence P(both late) | joint/indep | P(copy ok &#124; primary late) | P(copy ok &#124; primary ok) | gap [95% CI] | rescued share of msgs |')
print('|---|---|---|---|---|---|---|---|---|---|---|')
for (nm, rr) in SUITES:
    rows = rows_all[(nm, rr)]; C = [r for r in rows if r['copy']]
    n_all = len(rows)
    pl = np.array([not ok(r, 'primary_arrival') for r in C]); cl = np.array([not ok(r, 'extra_arrival') for r in C])
    runs = {}
    for i, r in enumerate(C): runs.setdefault(r['run'], []).append(i)
    runs = {k: np.array(v) for k, v in runs.items()}
    def gap(ix):
        a = cl[ix][pl[ix]]; b = cl[ix][~pl[ix]]
        return (1 - a.mean()) - (1 - b.mean())
    g, lo, hi = boot(gap, runs, 500)
    pj = (pl & cl).mean(); ind = pl.mean() * cl.mean()
    print(f'| r={rr} | {len(C)} ({len(C)/n_all:.2f} of all) | {pl.mean():.3f} | {cl.mean():.3f} | {pj:.3f} | {ind:.3f} | {pj/ind:.2f} | {1-cl[pl].mean():.3f} | {1-cl[~pl].mean():.3f} | {g:+.3f} [{lo:+.3f},{hi:+.3f}] | {(pl&~cl).sum()/n_all:.3f} |')
    poc1.append(dict(load=f'r={rr}', n_copy_msgs=len(C), share_of_msgs=round(len(C)/n_all, 4), p_primary_late=round(pl.mean(), 4), p_copy_late=round(cl.mean(), 4),
                     p_both_late=round(pj, 4), p_both_late_if_indep=round(ind, 4), joint_over_indep=round(pj/ind, 3),
                     p_copy_ok_given_primary_late=round(1-cl[pl].mean(), 4), p_copy_ok_given_primary_ok=round(1-cl[~pl].mean(), 4),
                     gap=round(g, 4), gap_lo=round(lo, 4), gap_hi=round(hi, 4), rescued_share_of_all_msgs=round((pl&~cl).sum()/n_all, 4)))
with open(os.path.join(ROOT, 'docs', '16_poc1_failure_correlation.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(poc1[0])); w.writeheader(); w.writerows(poc1)

print('\n### PoC1c. Externality: does sending copies hurt the PRIMARY packets (on time <=2 s, primary path only), paired by (seed, rep), seeds 1-10\n')
print('| load | primary_only primary on time | always_copy primary on time | change [95% CI] | lifetime_rule primary on time | change [95% CI] | always_copy copies/run | MAC queue-expiry drops/run (raw copies, always_copy) |')
print('|---|---|---|---|---|---|---|---|')
poc1c = []
for (nm, rr) in SUITES:
    P = {}
    for ln in open(os.path.join(ROOT, 'runs', f'ns3_{nm}', 'results.jsonl')):
        d = json.loads(ln); sm = d['summary']
        if sm['r'] != rr: continue
        P[(sm['strategy'], sm['seed'], sm['rep'])] = (np.mean([ok(x, 'primary_arrival') for x in d['rows']]), sm['copies'], sm['mac_drop_expired_raw'])
    ks = sorted({(a, b) for (_, a, b) in P})
    base = np.array([P[('primary_only',) + k][0] for k in ks])
    out = []
    for st in ('always_copy', 'lifetime_rule'):
        v = np.array([P[(st,) + k][0] for k in ks]); df = v - base
        bs = [df[RNG.integers(0, len(df), len(df))].mean() for _ in range(1000)]
        out.append((v.mean(), df.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)))
    cp = np.mean([P[('always_copy',) + k][1] for k in ks]); ex = np.mean([P[('always_copy',) + k][2] for k in ks])
    print(f'| r={rr} | {base.mean():.3f} | {out[0][0]:.3f} | {out[0][1]:+.3f} [{out[0][2]:+.3f},{out[0][3]:+.3f}] | {out[1][0]:.3f} | {out[1][1]:+.3f} [{out[1][2]:+.3f},{out[1][3]:+.3f}] | {cp:.1f} | {ex:.0f} |')
    poc1c.append(dict(load=f'r={rr}', n_pairs=len(ks), primary_only_primary_ontime=round(base.mean(), 4), always_copy_primary_ontime=round(out[0][0], 4),
                      ac_change=round(out[0][1], 4), ac_lo=round(out[0][2], 4), ac_hi=round(out[0][3], 4), lt_primary_ontime=round(out[1][0], 4), lt_change=round(out[1][1], 4),
                      lt_lo=round(out[1][2], 4), lt_hi=round(out[1][3], 4), ac_copies_per_run=round(cp, 1), ac_raw_expired_drops_per_run=round(ex, 0)))
with open(os.path.join(ROOT, 'docs', '16_poc1c_externality.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(poc1c[0])); w.writeheader(); w.writerows(poc1c)

print('\n### PoC1b. Does the copy rescue depend on route state of the primary? (P(copy ok | primary late) by primary route source)\n')
print('| load | AODV route: n, P(copy ok given late) | graph-only: n, P | ')
print('|---|---|---|')
for (nm, rr) in SUITES:
    C = [r for r in rows_all[(nm, rr)] if r['copy']]
    o = []
    for st in ('aodv', 'graph'):
        s = [r for r in C if r['Psrc'] == st and not ok(r, 'primary_arrival')]
        o.append(f"{len(s)}, {np.mean([ok(r,'extra_arrival') for r in s]):.3f}" if s else '0, n/a')
    print(f'| r={rr} | {o[0]} | {o[1]} |')

print('\n### PoC2. Offline admission frontier at matched copy budget (2-fold across seeds: fit on seeds 1-5, test on 6-10, and reverse)\n')
print('Budget = number of copies LT\'s own trigger flag would admit among the same candidate messages (so all policies spend the same copies).')
print('| load | cand msgs | LT flag: copies/run, rescued/run | random | p_f only | p_f*q_b | direct P(rescued) | oracle | AUC p_f | AUC q_b (late msgs) | AUC rescued |')
print('|---|---|---|---|---|---|---|---|---|---|---|')
for (nm, rr) in SUITES:
    rows = rows_all[(nm, rr)]
    nruns = len({r['run'] for r in rows})
    C = [r for r in rows if r['copy']]
    seed = np.array([r['run'][1] for r in C])
    pl = np.array([not ok(r, 'primary_arrival') for r in C]); ce = np.array([ok(r, 'extra_arrival') for r in C]); resc = pl & ce
    Xp = mat(C, PF_KEYS); Xq = mat(C, QB_KEYS)
    pf = np.zeros(len(C)); qb = np.zeros(len(C)); dr = np.zeros(len(C))
    for tr_s, te_s in ((range(1, 6), range(6, 11)), (range(6, 11), range(1, 6))):
        tr = np.isin(seed, list(tr_s)); te = np.isin(seed, list(te_s))
        # p_f is learned on ALL messages of the train seeds' always_copy runs (candidate or not), applied to candidates
        allr = [r for r in rows if r['run'][1] in tr_s]
        mpf = fit(mat(allr, PF_KEYS), np.array([not ok(r, 'primary_arrival') for r in allr]))
        pf[te] = mpf(Xp[te])
        t2 = tr & pl                                           # q_b learned on late candidate messages only
        mq = fit(Xq[t2], ce[t2].astype(int)) if t2.sum() > 30 and 0 < ce[t2].mean() < 1 else (lambda Z, p=ce[t2].mean() if t2.sum() else 0.5: np.full(len(Z), p))
        qb[te] = mq(Xq[te])
        md = fit(np.hstack([Xp[tr], Xq[tr][:, 2:]]), resc[tr].astype(int))
        dr[te] = md(np.hstack([Xp[te], Xq[te][:, 2:]]))
    lt_flag = np.array([bool(r['risk']) for r in C]); STORE.append((rr, lt_flag, dr, pf * qb, resc, len(set(r['run'] for r in C))))
    # per-run copies for LT flag among candidates
    k_flag = lt_flag.sum()
    def top_k(score, k):
        idx = np.argsort(-score)[:k]; m = np.zeros(len(C), bool); m[idx] = True; return m
    runs = {}
    for i, r in enumerate(C): runs.setdefault(r['run'], []).append(i)
    runs = {k: np.array(v) for k, v in runs.items()}
    # evaluate policies *within each bootstrap resample* by recomputing their top-k on the resampled set at the same flag rate
    def per_run_resc(ix, mask):
        return mask[ix].sum() / nruns if False else mask[ix].sum()
    res = {}
    pols = {'LT flag': lt_flag, 'p_f only': None, 'p_f*q_b': None, 'direct': None, 'oracle': None, 'random': None}
    def evalpol(ix, name):
        ix = np.asarray(ix); n = len(ix); k = int(round(lt_flag[ix].sum()))
        if name == 'LT flag': m = lt_flag[ix]
        elif name == 'random': return resc[ix].mean() * k
        elif name == 'oracle': return min(k, resc[ix].sum())
        else:
            sc = {'p_f only': pf, 'p_f*q_b': pf * qb, 'direct': dr}[name][ix]
            m = np.zeros(n, bool); m[np.argsort(-sc)[:k]] = True
        return resc[ix][m].sum()
    R = {}
    for name in pols:
        e, lo, hi = boot(lambda ix, name=name: evalpol(ix, name) / len(set(r['run'] for r in [C[i] for i in ix])) if False else evalpol(ix, name), runs, 300)
        R[name] = (e / len(runs), lo / len(runs), hi / len(runs))
    ncopy_run = k_flag / len(runs)
    auc = lambda y, s: roc_auc_score(y, s) if 0 < np.mean(y) < 1 else float('nan')
    aq = auc(ce[pl], qb[pl]) if pl.sum() > 5 else float('nan')
    print(f"| r={rr} | {len(C)} | {ncopy_run:.1f}, {R['LT flag'][0]:.2f} | {R['random'][0]:.2f} | {R['p_f only'][0]:.2f} [{R['p_f only'][1]:.2f},{R['p_f only'][2]:.2f}] | {R['p_f*q_b'][0]:.2f} [{R['p_f*q_b'][1]:.2f},{R['p_f*q_b'][2]:.2f}] | {R['direct'][0]:.2f} [{R['direct'][1]:.2f},{R['direct'][2]:.2f}] | {R['oracle'][0]:.2f} | {auc(pl,pf):.2f} | {aq:.2f} | {auc(resc,dr):.2f} |")
    poc2.append(dict(load=f'r={rr}', cand_msgs=len(C), copies_per_run_budget=round(ncopy_run, 2),
                     **{f'rescued_per_run_{k.replace(" ","_").replace("*","x")}': round(v[0], 3) for k, v in R.items()},
                     lt_flag_lo=round(R['LT flag'][1], 3), lt_flag_hi=round(R['LT flag'][2], 3),
                     pfqb_lo=round(R['p_f*q_b'][1], 3), pfqb_hi=round(R['p_f*q_b'][2], 3), direct_lo=round(R['direct'][1], 3), direct_hi=round(R['direct'][2], 3),
                     auc_pf=round(auc(pl, pf), 3), auc_qb=round(aq, 3), auc_rescued=round(auc(resc, dr), 3),
                     always_copy_rescued_per_run=round(resc.sum() / len(runs), 3), always_copy_copies_per_run=round(len(C) / len(runs), 1)))
    # full frontier points for the p_f*q_b and direct policies
    for frac in (0.1, 0.2, 0.3, 0.5, 0.75, 1.0):
        k = int(round(frac * len(C)))
        for name, sc in (('p_f*q_b', pf * qb), ('direct', dr), ('random', None), ('oracle', None)):
            if name == 'random': g = resc.mean() * k
            elif name == 'oracle': g = min(k, resc.sum())
            else: g = resc[np.argsort(-sc)[:k]].sum()
            poc2.append(dict(load=f'r={rr}', frontier=name, frac_of_candidates=frac, copies_per_run=round(k / len(runs), 2), rescued_per_run=round(g / len(runs), 3)))

print('\n### PoC2b. Extend LT instead of replacing it: LT flag first, then fill the remaining budget by score (offline, rescued messages per run)\n')
print('| load | budget copies/run | random | score only (direct) | LT flag + random fill | LT flag + score fill | oracle |')
print('|---|---|---|---|---|---|---|')
rb = np.random.default_rng(5)
for (rr, lt, dr_, pq, resc, nr) in STORE:
    for kr in (6, 9, 15):
        k = int(round(kr * nr)); n = len(lt)
        k0 = int(lt.sum())
        rnd = resc.mean() * k
        sc_only = resc[np.argsort(-dr_)[:k]].sum()
        if k > k0:
            rest = np.where(~lt)[0]
            fr = resc[rest[rb.permutation(len(rest))[:k - k0]]].sum(); fs = resc[rest[np.argsort(-dr_[rest])[:k - k0]]].sum()
        else: fr = fs = 0
        ltfr = resc[lt].sum() + fr; ltfs = resc[lt].sum() + fs
        print(f'| r={rr} | {kr} | {rnd/nr:.2f} | {sc_only/nr:.2f} | {ltfr/nr:.2f} | {ltfs/nr:.2f} | {min(k, resc.sum())/nr:.2f} |')
        poc2.append(dict(load=f'r={rr}', frontier='LT_flag+score_fill', copies_per_run=kr, rescued_per_run=round(ltfs/nr, 3)))
        poc2.append(dict(load=f'r={rr}', frontier='LT_flag+random_fill', copies_per_run=kr, rescued_per_run=round(ltfr/nr, 3)))
fn = sorted({k for d in poc2 for k in d})
with open(os.path.join(ROOT, 'docs', '16_poc2_frontier.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=fn); w.writeheader(); w.writerows(poc2)
print('\n(rescued/run = messages per run whose primary was late but whose copy arrived on time; 61 msgs/run.)')
print('\nCAVEAT:', CAV)
