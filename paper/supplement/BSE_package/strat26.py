"""docs/27: strat23 with ONE added action, 'lt23:BSE1@tau' = BS+E1.  The frozen file strat23.py is NOT modified: its source is read and two exactly-matching lines are patched in memory.
BSE1 = identical to lt23:E1@tau (same candidate generation, feasibility, A_M >= theta_M = 1 s gate, max-A_M selection, LT trigger OR E1 trigger p_miss >= tau, same frozen E1 model) except that the
triggered message is REPLACED: the primary is not sent and the selected backup is sent source-routed (no extra copy).  Untriggered messages: primary only.  All lt23:E1 / other strategies run unchanged code."""
import os, sys, types
H = os.path.dirname(os.path.abspath(__file__)); _p = os.path.join(H, 'strat23.py'); _src = open(_p).read()
_o1 = '                if kind_ == "E1": xtr = R_["elig"] and pm23 >= float(par_)\n'
_n1 = '                if kind_ in ("E1", "BSE1"): xtr = R_["elig"] and pm23 >= float(par_)\n'
_o2 = '                if cp is not None and not (dec["risk"] or xtr): cp = None; dec = dict(dec, why="primary not at risk")\n            elif L2.is_lt2(strategy):'
_n2 = '                if cp is not None and not (dec["risk"] or xtr): cp = None; dec = dict(dec, why="primary not at risk")\n                if kind_ in ("BSE1", "BSRND") and cp is not None: replace = True      # docs/27: the only difference to E1 / RND\n            elif L2.is_lt2(strategy):'
assert _src.count(_o1) == 1 and _src.count(_o2) == 1, 'strat23.py differs from the frozen version'
_o3 = '                elif kind_ == "RND": xtr = R_["elig"] and bool(rng_l2.random() < float(par_))\n'
_n3 = '                elif kind_ in ("RND", "BSRND"): xtr = R_["elig"] and bool(rng_l2.random() < float(par_))      # docs/27 amendment A1: BSRND = budget-matched random trigger with replacement\n'
assert _src.count(_o3) == 1
_m = types.ModuleType('strat26'); _m.__file__ = _p; sys.modules['strat26'] = _m
exec(compile(_src.replace(_o1, _n1).replace(_o3, _n3).replace(_o2, _n2), _p, 'exec'), _m.__dict__)
globals().update({k: v for k, v in _m.__dict__.items() if not k.startswith('__')})
