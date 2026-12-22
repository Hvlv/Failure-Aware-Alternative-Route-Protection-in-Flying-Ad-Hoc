"""docs/17 admission policies (DIAGNOSTIC, not one of the six strategies).  All share ONE framework so that policies differ only in the score:

    candidate message  = a message with a feasible backup route (exactly the set always_copy would copy for)
    score  = U / hops(backup)        U = marginal utility of the copy (expected gain in P(on time)), hops = airtime proxy of the copy
      pf    : U = p_f                              risk only (what a trigger measures); ignores the backup's chance
      rapid : U = p_f * q_marg                     RAPID-style marginal utility under INDEPENDENCE of primary and backup (Balasubramanian 2010, Eq. 2/5):
                                                   P(copy on time) is estimated WITHOUT conditioning on the primary failing
      cond  : U = p_f * q_cond                     same, but q_cond = P(copy on time | primary late)  (correlated-failure aware)
      rand  : admit at random with the budget fraction (matched-budget control)
    budget: fraction f of candidates (explicit 'f0.25', or multiplier 'b2.5' of LT's measured copies/message on the FIT seeds)
    pacing: the paced rule of docs/16 FIXED -- the first N0 candidates of a run use the fit-pool threshold tau0, afterwards the threshold is the
            (1-f)-quantile of the scores seen IN THIS RUN (no prior pseudo-samples).  Cause of the docs/16 failure: docs/17 section 3.
    'fixpace@A|B' = the docs/16 policy (admission_model.json, p_f*q_b) with that fix (item 3 evaluation on fresh seeds).
Naming: kind@spec   e.g. 'rapid@b2.5', 'cond@f0.30', 'rand@f0.25', 'fixpace@A'.
"""
import json, os, numpy as np
import admission as AD
HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ('rand', 'pf', 'rapid', 'cond', 'fixpace')
ALL = ()
N0 = 10                                   # [IMPL] warm-up candidates per run before the in-run quantile is trusted (declared before the fresh test seeds were run)
def is_policy(name): return '@' in name and name.split('@')[0] in KINDS
def parse(name):
    k, sp = name.split('@'); return k, sp
def init_state(name, a17, seed, rep):
    k, sp = parse(name); st = dict(kind=k, spec=sp, hist=[], used=0, rng=np.random.default_rng([seed, rep, 78]))
    if k == 'fixpace':
        st['old'] = AD.load_model(); st['f'], st['cap'] = (AD.FRAC_A, AD.CAP_A) if sp == 'A' else (AD.FRAC_B, AD.CAP_B)
        st['tau0'] = st['old']['tau']['pq_A' if sp == 'A' else 'pq_B']
    elif k == 'rand' and sp[0] == 'f': st['f'] = float(sp[1:]); st['cap'] = 10 ** 9
    else:
        M = a17['model'] if isinstance(a17['model'], dict) else json.load(open(a17['model'])); st['M'] = M; st['cap'] = 10 ** 9
        st['f'] = float(sp[1:]) if sp[0] == 'f' else float(sp[1:]) * M['f_per_budget']
        st['f'] = min(st['f'], 1.0); st['tau0'] = M['tau0'].get(k, 0.0)
    return st
def scores(st, row):
    f = AD.feats(row); hb = max(f['hopsB'], 1)
    if st['kind'] == 'fixpace': return AD.score(st['old'], row)[0], {}
    M = st['M']
    xp = np.array([[f[k] for k in AD.PF_KEYS]]); xq = np.array([[f[k] for k in AD.QB_KEYS]])
    pf = float(AD._apply(M['pf'], xp)[0]); qc = float(AD._apply(M['qc'], xq)[0]); qm = float(AD._apply(M['qm'], xq)[0])
    U = dict(pf=pf, rapid=pf * qm, cond=pf * qc, rand=0.0)[st['kind']]
    return U / hb, dict(a_pf=pf, a_qc=qc, a_qm=qm)
def decide(st, row):
    if st['kind'] == 'rand' and 'M' not in st:
        ok = st['rng'].random() < st['f']; st['used'] += int(ok); return ok, dict(a_score=float('nan'))
    s, extra = scores(st, row)
    if st['kind'] == 'rand': ok = st['rng'].random() < st['f'] and st['used'] < st['cap']
    else:
        h = st['hist']; thr = float(np.quantile(np.array(h), 1 - st['f'])) if len(h) >= N0 else st['tau0']
        ok = s >= thr and st['used'] < st['cap']; h.append(s); extra['a_thr'] = thr
    st['used'] += int(ok); extra['a_score'] = s
    return ok, extra

def fit_models(runs, runs_lt, f_explore):
    """runs: result dicts of the explore policy (rand@f..) on FIT seeds; runs_lt: lifetime_rule on the same seeds and workload.
    pf  <- all messages with a primary route (outcome of the primary is observed regardless of copying)
    qc  <- copied messages whose primary was late      q_cond = P(copy on time | primary late)
    qm  <- ALL copied messages                         q_marg = P(copy on time)   (independence estimator)
    Selection into 'copied' is random (rand@), so qc and qm are unbiased for the exploration load."""
    rows = [x for d in runs for x in d['rows']]
    ok = AD.ok
    withP = [r for r in rows if r['P']]
    C = [r for r in rows if r['copy']]; late = [r for r in C if not ok(r, 'primary_arrival')]
    cand = [r for r in rows if r['B'] != '']
    M = dict(pf=AD._fit(AD.mat(withP, AD.PF_KEYS), np.array([not ok(r, 'primary_arrival') for r in withP]).astype(int)),
             qc=AD._fit(AD.mat(late, AD.QB_KEYS), np.array([ok(r, 'extra_arrival') for r in late]).astype(int)),
             qm=AD._fit(AD.mat(C, AD.QB_KEYS), np.array([ok(r, 'extra_arrival') for r in C]).astype(int)))
    n_msg = len(rows); cand_share = len(cand) / n_msg
    lt_copies = sum(d['summary']['copies'] for d in runs_lt); lt_msgs = sum(len(d['rows']) for d in runs_lt)
    M['f_per_budget'] = (lt_copies / lt_msgs) / cand_share             # fraction of candidates that gives LT's copies/message
    M['n'] = dict(msgs=n_msg, withP=len(withP), copied=len(C), late_copied=len(late), cand=len(cand), cand_share=cand_share, lt_copies_per_msg=lt_copies / lt_msgs, f_explore=f_explore)
    tau0 = {}
    for kind in ('pf', 'rapid', 'cond'):
        st = dict(kind=kind, M=M); sc = np.array([scores(st, r)[0] for r in cand])
        tau0[kind] = float(np.quantile(sc, 1 - min(1.0, M['f_per_budget'] * 2.5)))      # warm-up threshold at the middle budget (2.5x LT)
    M['tau0'] = tau0
    return M
