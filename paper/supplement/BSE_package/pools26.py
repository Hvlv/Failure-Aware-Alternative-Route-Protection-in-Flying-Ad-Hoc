"""docs/27 seed pool BSE = 5401..5443 (43 seeds, same N as VAL10 for comparability). Disjoint from every earlier pool (asserted)."""
import pools25
BSE = range(5401, 5444)
_old = set(pools25._old) | set(pools25.VAL10)
assert not set(BSE) & _old, 'BSE must be disjoint from every earlier pool'
def check(seeds, allow=()):
    bad = [s for s in seeds if s not in set(BSE) and s not in set(allow)]; assert not bad, f"seeds {bad} not allowed in docs/27 (only BSE 5401-5443)"
