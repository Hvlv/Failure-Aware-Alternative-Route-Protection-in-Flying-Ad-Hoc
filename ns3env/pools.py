"""Seed pools (docs/17).  Disjoint by construction; run_one / the suite refuse anything else.
  CAL   1-10        calibration pool (docs/13-16 used it; test seeds 6-10 of PoC3 are CONSUMED, never evaluate new policies on them again)
  REG   9001+       regression pool (identity/regression checks only)
  FINAL 1001-1030   final evaluation: never touched
  DIAG3 5071-5100   docs/19: Per-Hop Survival ablation, one-shot
  DIAG2 5031-5070   docs/18: FIT2 5031-5040 (calibration), TEST2 5041-5070 (30 seeds, one-shot)
  DIAG  5001-5030   FRESH diagnostic pool for docs/17: FIT 5001-5010 (model fitting, thresholds, tuning), TEST 5011-5030 (one-shot evaluation)"""
CAL = range(1, 11); REG = range(9001, 9100); FINAL = range(1001, 1031)
DIAG_FIT = range(5001, 5011); DIAG_TEST = range(5011, 5031); DIAG = range(5001, 5031)
DIAG2_FIT = range(5031, 5041); DIAG2_TEST = range(5041, 5071); DIAG2 = range(5031, 5071)      # docs/18: FIT2 = calibration of the trigger thresholds; TEST2 = one-shot evaluation
DIAG3 = range(5071, 5101)      # docs/19: ablation of the feasibility condition (30 seeds, one-shot)
def final_unlocked():
    """The final-evaluation seeds 1001-1030 can only be used by the frozen final suite (docs/20): the environment variable FANET_FINAL_TOKEN must equal the token that
    tools/freeze_final.py wrote into runs/FINAL_LOCK.json after hashing the frozen method, the pre-declared design and the analysis script."""
    import json, os
    try: tok = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs', 'FINAL_LOCK.json')))['token']
    except Exception: return False
    return bool(tok) and os.environ.get('FANET_FINAL_TOKEN') == tok
def check(seeds, allow=('CAL', 'REG', 'DIAG', 'DIAG2', 'DIAG3', 'FINAL')):
    ok = set()
    for n in allow: ok |= set(globals()[n])
    bad = [s for s in seeds if s not in ok or (s in FINAL and not final_unlocked())]
    assert not bad, f"seeds {bad} not allowed (final 1001-1030 only through the frozen final suite; allowed pools {allow})"
assert not (set(CAL) | set(REG) | set(DIAG) | set(DIAG2)) & set(FINAL) and not set(CAL) & set(DIAG) and not set(REG) & set(DIAG) and not set(DIAG) & set(DIAG2) and not (set(CAL) | set(REG)) & set(DIAG2)
assert not set(DIAG3) & (set(CAL) | set(REG) | set(DIAG) | set(DIAG2) | set(FINAL)), 'DIAG3 must be disjoint from every other pool'
