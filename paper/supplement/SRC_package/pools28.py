"""docs/28 seed pool SRC = 5501..5520 (20 fresh seeds, control experiment sized to the one-hour budget). Disjoint from every earlier pool (asserted)."""
import pools25, pools26
SRC = range(5501, 5521)
_old = set(pools25._old) | set(pools25.VAL10) | set(pools26.BSE)
assert not set(SRC) & _old, 'SRC must be disjoint from every earlier pool'
def check(seeds, allow=()):
    bad = [s for s in seeds if s not in set(SRC) and s not in set(allow)]; assert not bad, f"seeds {bad} not allowed in docs/28 (only SRC 5501-5520)"
