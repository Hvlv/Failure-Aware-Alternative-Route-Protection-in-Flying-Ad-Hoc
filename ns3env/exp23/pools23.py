"""docs/23 seed pools (new, disjoint from every earlier pool and from the final evaluation).
  FIT5   5171-5176  develop / calibrate the delay predictors, verify scenarios (exploratory)
  TEST7  5181-5200  one-shot independent validation of the predictors (pre-declared in docs/23_design_predeclared.md)
  TEST8  5211-5230  integration into LT (reserved; used only if the predictor is validated)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'exp22'))
import pools, pools22
FIT5 = range(5171, 5177); TEST7 = range(5181, 5201); TEST8 = range(5211, 5231); DIAG5 = list(FIT5) + list(TEST7) + list(TEST8)
_old = set(pools.CAL) | set(pools.REG) | set(pools.DIAG) | set(pools.DIAG2) | set(pools.DIAG3) | set(pools.FINAL) | set(pools22.DIAG4)
assert not set(DIAG5) & _old, 'DIAG5 must be disjoint from every earlier pool'
def check(seeds, allow=()):
    ok = set(DIAG5)
    bad = [s for s in seeds if s not in ok]; assert not bad, f"seeds {bad} not allowed in docs/23 (earlier pools and final seeds 1001-1030 are never reused)"
