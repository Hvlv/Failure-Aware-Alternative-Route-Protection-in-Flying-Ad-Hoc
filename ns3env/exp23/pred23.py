"""docs/23 delay predictors (offline, causal) and evaluation metrics.
All predictors use ONLY fields the source had at generation time: route estimate P, reported queue lengths qHat (own exact), reported service-time EWMAs eA/eB/eC (beta 0.1/0.3/0.7),
smoothed queue qbar, channel busy fraction cbr, report ages, own AODV state flags (Psrc, f_D) and reported relay AODV flag (f_RL).  Ground truth (delay, pre-MAC wait, per-hop queue wait + service, loss) is used only as a label."""
import numpy as np, collections
HOP0 = 2.81e-3; DL = 2.0
def arr(s): return np.array([float(x) for x in s.split(';')]) if isinstance(s, str) and s else np.zeros(0)
def parse(m):
    m['q'] = arr(m['qHat']); m['E'] = {b: arr(m['e' + b]) * 1e-3 for b in 'ABC'} if m.get('eA') else {}
    m['qb'] = arr(m.get('qbar', '')); m['cb'] = arr(m.get('cbr', '')); m['age'] = arr(m.get('ageP', '')); m['qt'] = arr(m.get('qTrue', ''))
    return m
# ---- delay predictors (seconds); each returns the predicted MAC-part delay (queue wait + service, summed over the senders of P) ----
def p_orig(m): return float(np.sum(HOP0 * (1 + m['q'])))
def p_eed(m, beta='A'): return float(np.sum(m['E'][beta] * (1 + m['q'])))                       # EED eq. (3)-(4): D_i = (Q_i + 1) E[T_i]
def p_eed_qbar(m, beta='A', mode='bar'):                                                        # smoothed / mixed queue instead of the instantaneous report
    qq = {'bar': m['qb'], 'max': np.maximum(m['q'], m['qb']), 'mix': 0.5 * (m['q'] + m['qb'])}[mode]
    return float(np.sum(m['E'][beta] * (1 + qq)))
def p_eed_cbr(m, kappa, beta='A'): return float(np.sum(m['E'][beta] * (1 + m['q']) * (1 + kappa * m['cb'])))
def p_svc_only(m, beta='A'): return float(np.sum(m['E'][beta]))                                   # no queue term (ablation)
# ---- metrics ----
def metrics(pred, act):
    pred = np.asarray(pred, float); act = np.asarray(act, float); e = pred - act; a = np.abs(e)
    if len(e) == 0: return {}
    return dict(n=len(e), MAE=a.mean(), RMSE=float(np.sqrt((e ** 2).mean())), medAE=float(np.median(a)), p95AE=float(np.percentile(a, 95)), bias=e.mean(), underest=float(np.mean(pred < act)), relMAE=float(np.mean(a / np.maximum(act, 1e-3))))
def auc(score, y):
    score = np.asarray(score, float); y = np.asarray(y, bool)
    if y.all() or (~y).all(): return float('nan')
    from scipy.stats import rankdata
    r = rankdata(score); n1 = y.sum(); n0 = (~y).sum(); return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
def prf(pred_pos, y):
    pred_pos = np.asarray(pred_pos, bool); y = np.asarray(y, bool); tp = (pred_pos & y).sum()
    return dict(precision=float(tp / pred_pos.sum()) if pred_pos.sum() else float('nan'), recall=float(tp / y.sum()) if y.sum() else float('nan'), flagged=float(pred_pos.mean()))
# ---- E: AODV pre-MAC class table (calibrated) ----
def ekey(m): return (m.get('Psrc', ''), int(m.get('f_D', 0)), int(m.get('f_RL', 0)))
def fit_table(msgs, minn=30):
    g = collections.defaultdict(list)
    for m in msgs: g[ekey(m)].append(m)
    tab = {}; allm = msgs
    glob_ = dict(pmiss=np.mean([not m['timely'] for m in allm]), pre=np.mean([m['pre'] for m in allm if m['delivered']] or [0.0]), plost=np.mean([not m['delivered'] for m in allm]))
    for k, v in g.items():
        if len(v) < minn: continue
        dl = [m for m in v if m['delivered']]
        tab[k] = dict(n=len(v), pmiss=float(np.mean([not m['timely'] for m in v])), plost=float(np.mean([not m['delivered'] for m in v])), pre=float(np.mean([m['pre'] for m in dl])) if dl else 0.0)
    tab['_glob'] = glob_; return tab
def lookup(tab, m): return tab.get(ekey(m), tab['_glob'])

# ---- M5: miss-probability model (logistic regression on observable features) ----
def feats(m):
    q = m['q']; n = len(q)
    return np.array([n, float(q.sum()) if n else 0.0, float(q.max()) if n else 0.0, float(m.get('f_D', 0)), float(m.get('f_RL', 0)), float(m.get('Psrc', '') == 'graph'),
                     float(np.mean(m['age'])) if len(m['age']) else 0.0, float(m['cb'].max()) if len(m['cb']) else 0.0])
FEAT_NAMES = ['hops', 'sum_q_reported', 'max_q_reported', 'f_D', 'f_RL', 'Psrc_graph', 'mean_report_age', 'max_cbr']
def fit_logit(X, y, l2=1.0, it=50):
    X = np.asarray(X, float); y = np.asarray(y, float); mu = X.mean(0); sd = X.std(0); sd[sd == 0] = 1.0; Z = (X - mu) / sd; Z = np.c_[np.ones(len(Z)), Z]
    w = np.zeros(Z.shape[1]); R = l2 * np.eye(Z.shape[1]); R[0, 0] = 0
    for _ in range(it):
        p = 1 / (1 + np.exp(-Z @ w)); g = Z.T @ (p - y) + R @ w; Hs = (Z * (p * (1 - p))[:, None]).T @ Z + R + 1e-9 * np.eye(len(w))
        step = np.linalg.solve(Hs, g); w -= step
        if np.abs(step).max() < 1e-8: break
    return dict(w=w.tolist(), mu=mu.tolist(), sd=sd.tolist())
def predict_logit(mod, X):
    X = np.atleast_2d(np.asarray(X, float)); Z = (X - np.array(mod['mu'])) / np.array(mod['sd']); Z = np.c_[np.ones(len(Z)), Z]; return 1 / (1 + np.exp(-Z @ np.array(mod['w'])))
