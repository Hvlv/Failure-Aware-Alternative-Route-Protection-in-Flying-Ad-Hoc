"""docs/25 seed pool VAL10 = 5301..5343 (43 seeds; fixed by the power analysis in docs/25_design_predeclared.md). Disjoint from every earlier pool."""
import pools23, pools, pools22, pools24
VAL10 = range(5301, 5344)
_old = set()
for nm in ('CAL', 'REG', 'DIAG', 'DIAG2', 'DIAG3', 'FINAL'): _old |= set(getattr(pools, nm))
_old |= set(pools22.DIAG4) | set(pools23.DIAG5) | set(pools24.TEST9)
_old |= set(range(5101, 5171)) | set(range(5171, 5177)) | set(range(5181, 5201)) | set(range(5211, 5231)) | set(range(5231, 5251)) | set(range(1, 31)) | set(range(1001, 1031)) | set(range(5001, 5101)) | set(range(9001, 9100))
assert not set(VAL10) & _old, 'VAL10 must be disjoint from every earlier pool'
def check(seeds, allow=()):
    bad = [s for s in seeds if s not in set(VAL10)]; assert not bad, f"seeds {bad} not allowed in docs/25 (only VAL10 5301-5343)"
