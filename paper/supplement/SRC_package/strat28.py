"""docs/28: strat23 with the source-routing control arms.  The frozen strat23.py is NOT modified: its source is read and exactly-matching lines are patched in memory (same technique as strat26.py).
New trigger kinds in the 'lt23:<kind>@tau' family:
  SRPO   = primary-only, every primary SOURCE-ROUTED along the primary-route estimate P (no trigger, no copy);
  SRE1   = identical decision to E1 (duplication) but the primary is source-routed along P too;
  SRBSE1 = identical decision to BSE1 (replacement) but the kept primary is source-routed along P too.
E1 and BSE1 keep their code paths (identity with the stored BSE runs is tested in test28.py).  If P does not exist the message falls back to stock AODV (IP) in every arm."""
import os, sys, types
H = os.path.dirname(os.path.abspath(__file__)); _p = os.path.join(H, 'strat23.py'); _src = open(_p).read()
_o1 = '                if kind_ == "E1": xtr = R_["elig"] and pm23 >= float(par_)\n'
_n1 = ('                if kind_ in ("E1", "BSE1", "SRE1", "SRBSE1"): xtr = R_["elig"] and pm23 >= float(par_)\n'
       '                elif kind_ == "SRPO": xtr = False      # docs/28: no trigger\n')
_o2 = '                if cp is not None and not (dec["risk"] or xtr): cp = None; dec = dict(dec, why="primary not at risk")\n            elif L2.is_lt2(strategy):'
_n2 = ('                if cp is not None and not (dec["risk"] or xtr): cp = None; dec = dict(dec, why="primary not at risk")\n'
       '                if kind_ in ("BSE1", "SRBSE1") and cp is not None: replace = True      # docs/27: replacement\n'
       '                if kind_ == "SRPO": cp = None; replace = False      # docs/28: never a copy, even when the LT flag is set\n'
       '            elif L2.is_lt2(strategy):')
_o4 = '            g.IP_SendImpl(m["id"], src, 512)'
assert _src.count(_o1) == 1 and _src.count(_o2) == 1 and _src.count(_o4) == 1, 'strat23.py differs from the frozen version'
_i = _src.index(_o4); _eol = _src.index('\n', _i)
_n4 = ('            if strategy.startswith("lt23:SR") and P is not None: g.SR_SendImpl(m["id"], 0, V([int(x_) for x_ in P]), 512 + RAW_EXTRA); R_["sr_primary"] = True      # docs/28: primary forwarded along P as a source route\n'
       '            else: g.IP_SendImpl(m["id"], src, 512)' + _src[_i + len(_o4):_eol])
_new = _src[:_i] + _n4 + _src[_eol:]       # _o4 starts with the 12 spaces of indent; the whole original line is replaced by _n4
_new = _new.replace(_o1, _n1).replace(_o2, _n2)
_m = types.ModuleType('strat28'); _m.__file__ = _p; sys.modules['strat28'] = _m
exec(compile(_new, _p, 'exec'), _m.__dict__)
globals().update({k: v for k, v in _m.__dict__.items() if not k.startswith('__')})
