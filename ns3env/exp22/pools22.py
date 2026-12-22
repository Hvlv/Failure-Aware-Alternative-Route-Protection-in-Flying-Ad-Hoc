"""docs/22 seed pools (new, disjoint from every earlier pool and from the final evaluation).
  FIT4  5101-5110  look at feature values, calibrate the random-control probability, verify scenarios  (exploratory)
  TEST4 5111-5130  one-shot evaluation of the pre-declared variants (20 seeds)
  TEST6 5151-5170  congestion experiment (zone8 scenario), pre-declared in docs/22_design_predeclared.md section 6
  TEST5 5131-5150  independent replication of the relay-state contrast, declared after TEST4 (amendment A1 in docs/22_design_predeclared.md)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import pools
FIT4 = range(5101, 5111); TEST4 = range(5111, 5131); TEST5 = range(5131, 5151); TEST6 = range(5151, 5171); DIAG4 = range(5101, 5171)
assert not set(DIAG4) & (set(pools.CAL) | set(pools.REG) | set(pools.DIAG) | set(pools.DIAG2) | set(pools.DIAG3) | set(pools.FINAL)), 'DIAG4 must be disjoint from every other pool'
def check(seeds, allow=('DIAG4', 'CAL', 'REG', 'DIAG', 'DIAG2', 'DIAG3')):
    ok = set(DIAG4)
    for n in allow:
        if n != 'DIAG4': ok |= set(getattr(pools, n))
    bad = [s for s in seeds if s not in ok]; assert not bad, f"seeds {bad} not allowed in docs/22 (final seeds 1001-1030 are never used here)"
