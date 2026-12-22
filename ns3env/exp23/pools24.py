"""docs/24 seed pool: TEST9 5231-5250 (fresh; disjoint from every earlier pool incl. docs/23 FIT5/TEST7/TEST8 and the final seeds 1001-1030)."""
import pools23, pools, pools22
TEST9 = range(5231, 5251)
_old = set(pools23.DIAG5) | set(pools.CAL) | set(pools.REG) | set(pools.DIAG) | set(pools.DIAG2) | set(pools.DIAG3) | set(pools.FINAL) | set(pools22.DIAG4)
assert not set(TEST9) & _old, 'TEST9 must be disjoint from every earlier pool'
def check(seeds, allow=()):
    bad = [s for s in seeds if s not in set(TEST9)]; assert not bad, f"seeds {bad} not allowed in docs/24 (only TEST9 5231-5250)"
