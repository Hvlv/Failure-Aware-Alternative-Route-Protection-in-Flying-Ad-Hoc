"""pytest-collectable unit tests for the pieces of the ns-3 evidence pipeline that do not need ns-3 (added in V4.2.1 after the self-review).
Run:  python -m pytest -q tests/test_exp23_units.py"""
import os, sys, json, itertools, importlib
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); X = os.path.join(ROOT, 'ns3env', 'exp23'); sys.path[:0] = [X, os.path.join(ROOT, 'ns3env')]
import pred23 as PR

def _stats_funcs():
    src = open(os.path.join(X, 'analysis26.py')).read().splitlines(); g = {'np': np, 'rng': np.random.default_rng(1)}
    for fn in ('perm_p', 'boot_ci', 'holm'):
        i = [k for k, l in enumerate(src) if l.startswith('def ' + fn)][0]; j = i + 1
        while j < len(src) and src[j].startswith(' '): j += 1
        exec('\n'.join(src[i:j]), g)          # the functions are taken verbatim from the analysis file (importing it would run the whole analysis)
    return g

def test_permutation_p_matches_exact_enumeration():
    g = _stats_funcs(); d = np.random.default_rng(5).normal(0.8, 2, 12); obs = abs(d.mean())
    exact = np.mean([abs((np.array(s) * d).mean()) >= obs - 1e-15 for s in itertools.product([-1, 1], repeat=12)])
    assert abs(g['perm_p'](d, 40000) - exact) < 0.01

def test_permutation_p_resolution_floor():
    g = _stats_funcs(); d = np.full(43, 5.0) + np.random.default_rng(2).normal(0, .1, 43)
    assert g['perm_p'](d, 20000) <= 2 / 20001 + 1e-12      # smallest attainable value is 1/20001: tables print this as 0.0001

def test_holm_matches_hand_calculation():
    g = _stats_funcs(); assert np.allclose(g['holm']([0.001, 0.04, 0.03, 0.2]), [0.004, 0.09, 0.09, 0.2])
    assert g['holm']([0.9, 0.5])[0] == 1.0

def test_bootstrap_interval_close_to_t_interval():
    from scipy import stats
    g = _stats_funcs(); d = np.random.default_rng(3).normal(1.2, 2.5, 43); lo, hi = g['boot_ci'](d); t = stats.t.interval(0.95, 42, loc=d.mean(), scale=stats.sem(d))
    assert abs(lo - t[0]) < 0.15 and abs(hi - t[1]) < 0.15

def test_frozen_e1_model_is_loadable_and_increases_with_hops():
    cal = json.load(open(os.path.join(ROOT, 'docs', '23_cal23.json')))['logit']; assert len(cal['w']) == 9 and len(cal['mu']) == len(cal['sd']) == 8
    short = dict(q=np.zeros(2), age=np.zeros(2), cb=np.full(2, .2), Psrc='aodv', f_D=0, f_RL=0)
    long_ = dict(q=np.zeros(5), age=np.zeros(5), cb=np.full(5, .2), Psrc='aodv', f_D=0, f_RL=0)
    p0 = PR.predict_logit(cal, PR.feats(short))[0]; p1 = PR.predict_logit(cal, PR.feats(long_))[0]
    assert 0 < p0 < p1 < 1          # hop count has the largest positive coefficient (Table 13)

def test_feature_vector_layout():
    m = dict(q=np.array([1., 3.]), age=np.array([0., 1.]), cb=np.array([.1, .5]), Psrc='graph', f_D=1, f_RL=0)
    assert list(PR.feats(m)) == [2, 4.0, 3.0, 1.0, 0.0, 1.0, 0.5, 0.5] and len(PR.FEAT_NAMES) == 8

def test_logit_fit_recovers_signal():
    r = np.random.default_rng(0); X = r.normal(size=(4000, 3)); y = (r.random(4000) < 1 / (1 + np.exp(-(X[:, 0] * 1.5 - 0.5)))).astype(float)
    mod = PR.fit_logit(X, y); assert PR.auc(PR.predict_logit(mod, X), y) > 0.75

def test_seed_pools_disjoint_and_guarded():
    import pools25, pools26
    assert not set(pools25.VAL10) & set(pools26.BSE) and len(pools25.VAL10) == len(pools26.BSE) == 43
    try: pools26.check([5301]); raised = False
    except (AssertionError, ValueError): raised = True
    assert raised

def test_manifests_verify():
    import subprocess
    assert subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'verify_freeze27.py')], stdout=subprocess.DEVNULL).returncode == 0

def test_hop_time_constant_is_consistent_across_files():      # 2.81 ms measured per-hop time is written in three places (strat23 config, pred23, paper)
    import re
    assert PR.HOP0 == 2.81e-3
    assert re.search(r'txTime=2\.81e-3', open(os.path.join(X, 'strat23.py')).read())
