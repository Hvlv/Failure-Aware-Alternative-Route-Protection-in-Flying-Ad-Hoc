"""docs/23 FIT5 calibration of the miss-probability model (logistic) and the AODV class table.  Uses ONLY FIT5 (seeds 5171-5176, p = 2 s runs of fit5b).  Writes docs/23_cal23.json"""
import os, json, numpy as np, collections
import diag23 as D, pred23 as Pm, analysis23_fit as AF
M, S = AF.build('fit5b'); M2 = [m for m in M if m['period'] == 2.0]
routed = [m for m in M2 if m['Psrc'] != 'none' and len(m['q'])]; none_ = [m for m in M2 if m['Psrc'] == 'none']
y = np.array([not m['timely'] for m in routed]); X = np.array([Pm.feats(m) for m in routed]); seeds = np.array([m['seed'] for m in routed])
# leave-one-seed-out AUC (development guide only)
aucs = []; auc0 = []
for sd in sorted(set(seeds)):
    tr = seeds != sd; mod = Pm.fit_logit(X[tr], y[tr]); p = Pm.predict_logit(mod, X[~tr]); aucs.append(Pm.auc(p, y[~tr])); auc0.append(Pm.auc([Pm.p_orig(m) for m, k in zip(routed, ~tr) if k], y[~tr]))
mod = Pm.fit_logit(X, y)
cal = json.load(open(os.path.join(D.H, '..', '..', 'docs', '23_cal23.json'))) if os.path.exists(os.path.join(D.H, '..', '..', 'docs', '23_cal23.json')) else {}
cal.update(logit=mod, logit_features=Pm.FEAT_NAMES, p_miss_none=float(np.mean([not m['timely'] for m in none_])), n_none=len(none_), n_routed=len(routed), cv_auc_logit=aucs, cv_auc_M0=auc0,
           beta_choice='B (EWMA beta 0.1 over successful unicast MAC frames)', kappa_cbr=0.0)
json.dump(cal, open(os.path.join(D.H, '..', '..', 'docs', '23_cal23.json'), 'w'), indent=1, default=float)
print('routed', len(routed), 'none', len(none_), 'p_miss_none', cal['p_miss_none'])
print('leave-one-seed-out AUC logit', np.round(aucs, 3), 'mean', np.mean(aucs)); print('AUC of M0 predicted delay', np.round(auc0, 3), 'mean', np.mean(auc0))
print(dict(zip(['intercept'] + Pm.FEAT_NAMES, np.round(mod['w'], 3))))
