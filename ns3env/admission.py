"""Deadline-aware second-copy ADMISSION diagnostic policy (proof-of-concept, NOT one of the six strategies).

score  s = p_f * q_b      p_f = P(primary late | decision-time features of the primary route),
                          q_b = P(copy on time | primary late, features of the backup route and its overlap with the primary)
cost   s_cost = s / hops(backup)    (hops = per-copy airtime proxy: number of 802.11 transmissions of the copy)
Both are pooled logistic models fitted ONLY on always_copy rows of training seeds (1-5), all load levels pooled (the policy does not
know the load level r); thresholds are set ONLY from training seeds at normal load (r=0), then applied unchanged at every load.
Admission rule: admit iff s >= tau and copies_used < cap (cap = per-run communication budget).
Test seeds 6-10 are never used for fitting or thresholds.   Usage: python ns3env/admission.py --fit
"""
import json, os, math, warnings
import numpy as np
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
MODEL = os.path.join(HERE, 'admission_model.json')
D = 2.0
PF_KEYS = ['aodv', 'graph', 'hopsP', 'qmax', 'qsum', 'logLP', 'TP', 'nCand', 'nFeas']
QB_KEYS = ['aodv', 'graph', 'hopsB', 'shared', 'qmax', 'qsum', 'logLB', 'AM', 'hopsP', 'logLP']
FRAC_A, FRAC_B, CAP_A, CAP_B = 0.124, 0.30, 8, 18      # [IMPL] FRAC_A = LT's copies/run at normal load (3.7) / always_copy's (29.8); FRAC_B ~ 9 copies/run; caps = 2x nominal

def feats(r):
    P = [x for x in r['P'].split('-') if x != ''] if r['P'] else []
    B = [x for x in r['B'].split('-') if x != ''] if r['B'] else []
    q = [float(x) for x in r['qHat'].split(';') if x != ''] if r['qHat'] else [0.0]
    nz = lambda x: x if x == x else 0.0
    return dict(aodv=float(r['Psrc'] == 'aodv'), graph=float(r['Psrc'] == 'graph'), hopsP=len(P) - 1 if P else 0, hopsB=len(B) - 1 if B else 0,
                shared=len(set(P[1:-1]) & set(B[1:-1])) if (P and B) else 0, qmax=max(q), qsum=sum(q),
                logLP=math.log1p(nz(r['LP'])), TP=nz(r['TP']), logLB=math.log1p(nz(r['LB'])), AM=nz(r['AM']), nCand=r['nCand'], nFeas=r['nFeas'])
def mat(rows, keys):
    return np.array([[feats(r)[k] for k in keys] for r in rows], float)
def ok(r, key):
    a = r.get(key); return a is not None and a - r['gen'] <= D

def _fit(X, y):
    from sklearn.linear_model import LogisticRegression
    mu, sd = X.mean(0), X.std(0) + 1e-9
    m = LogisticRegression(C=1.0, max_iter=500).fit((X - mu) / sd, y)
    return dict(mu=mu.tolist(), sd=sd.tolist(), coef=m.coef_[0].tolist(), b=float(m.intercept_[0]))
def _apply(M, X):
    z = ((np.asarray(X, float) - np.array(M['mu'])) / np.array(M['sd'])) @ np.array(M['coef']) + M['b']
    return 1 / (1 + np.exp(-z))

def score(model, r):
    f = feats(r)
    xp = np.array([[f[k] for k in PF_KEYS]]); xq = np.array([[f[k] for k in QB_KEYS]])
    pf, qb = float(_apply(model['pf'], xp)[0]), float(_apply(model['qb'], xq)[0])
    return pf * qb, pf * qb / max(f['hopsB'], 1), pf, qb

def decide(model, strategy, r, used, rng, hist=None):
    """r: row-like dict of decision-time fields for a message that HAS a feasible backup candidate.  Returns True = admit the copy."""
    s, sc, pf, qb = score(model, r)
    t = model['tau']
    if strategy == 'adm_pq_A': return s >= t['pq_A'] and used < CAP_A
    if strategy == 'adm_pq_B': return s >= t['pq_B'] and used < CAP_B
    if strategy == 'adm_cost_A': return sc >= t['cost_A'] and used < CAP_A
    if strategy == 'rand_A': return rng.random() < FRAC_A and used < CAP_A
    if strategy == 'rand_B': return rng.random() < FRAC_B and used < CAP_B
    if strategy in ('adm_pace_A', 'adm_pace_B'):     # budget-paced: admit the top fraction f of the candidates seen so far IN THIS RUN (load-adaptive threshold)
        f, cap = (FRAC_A, CAP_A) if strategy == 'adm_pace_A' else (FRAC_B, CAP_B)
        thr = float(np.quantile(np.array(model['prior'] + hist), 1 - f)); hist.append(s)
        return s >= thr and used < cap
    raise ValueError(strategy)
ADM = ('adm_pq_A', 'adm_pq_B', 'adm_cost_A', 'rand_A', 'adm_pace_A', 'adm_pace_B', 'rand_B')
def load_model():
    return json.load(open(MODEL))

def fit_all(train=range(1, 6)):
    rows = []
    for nm in ('normal', 'congested_burst', 'congested_uniform'):
        for ln in open(os.path.join(ROOT, 'runs', f'ns3_{nm}', 'results.jsonl')):
            d = json.loads(ln); s = d['summary']
            if s['strategy'] != 'always_copy' or s['seed'] not in train: continue
            assert s['seed'] not in range(1001, 1031) and s['seed'] not in range(6, 11)
            rows += [dict(r, _r=s['r']) for r in d['rows']]
    withP = [r for r in rows if r['P']]; C = [r for r in rows if r['copy']]
    late = [r for r in C if not ok(r, 'primary_arrival')]
    pf = _fit(mat(withP, PF_KEYS), np.array([not ok(r, 'primary_arrival') for r in withP]).astype(int))
    qb = _fit(mat(late, QB_KEYS), np.array([ok(r, 'extra_arrival') for r in late]).astype(int))
    model = dict(pf=pf, qb=qb, n=dict(p_f_rows=len(withP), q_b_rows=len(late), cand=len(C)), train_seeds=sorted(train))
    C0 = [r for r in C if r['_r'] == 0]
    S = np.array([score(model, r)[:2] for r in C0])
    model['tau'] = dict(pq_A=float(np.quantile(S[:, 0], 1 - FRAC_A)), pq_B=float(np.quantile(S[:, 0], 1 - FRAC_B)), cost_A=float(np.quantile(S[:, 1], 1 - FRAC_A)))
    model['n']['cand_r0'] = len(C0)
    Sall = np.array([score(model, r)[0] for r in C])            # pooled over all load levels of the training seeds: 10 quantile-spaced prior scores for the paced policies
    model['prior'] = [float(x) for x in np.quantile(Sall, (np.arange(10) + 0.5) / 10)]
    json.dump(model, open(MODEL, 'w'), indent=1)
    return model
if __name__ == '__main__':
    m = fit_all(); print(json.dumps(dict(n=m['n'], tau=m['tau'], train=m['train_seeds'])))
    print('pf coef', dict(zip(PF_KEYS, np.round(m['pf']['coef'], 2)))); print('qb coef', dict(zip(QB_KEYS, np.round(m['qb']['coef'], 2))))
