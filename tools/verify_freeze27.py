"""Verify the BSE experiment files against docs/27_freeze_manifest.json (sha256), and check the frozen base files they depend on.  Read-only.
Chronology (see docs/27_bse1_design_predeclared.md): the design, strat26/suite26/pools26/analysis26/test26 and the frozen base files were hashed BEFORE the 903 primary BSE runs.
After the primary result was known, amendment A1 (BS+RND) changed strat26.py, suite26.py, analysis26.py and appended a section to the design file; the manifest key 'pre_A1' keeps the earlier hashes of those four files.
What can still be checked: (1) every file listed with its CURRENT hash, (2) the design file with the appended A1 section removed must equal its pre-A1 hash, (3) the frozen base files (strat23.py, pred23.py, fanet_ns3.hpp, 23_cal23.json) are unchanged
(they are also part of tools/verify_freeze.py).  The pre-A1 versions of strat26/suite26/analysis26 are not stored; their behaviour for the pre-A1 strategies is instead checked by re-running stored jobs (repro26_check.py).
Usage: python tools/verify_freeze27.py   (exit 1 if a check fails)"""
import os, sys, json, hashlib, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); bad = 0
def h(b): return hashlib.sha256(b).hexdigest()
m = json.load(open(os.path.join(ROOT, 'docs', '27_freeze_manifest.json'))); pre = m.get('pre_A1', {})
files = {k: v for k, v in m.items() if k != 'pre_A1' and isinstance(v, str)}
def locate(f):      # exact relative path first; the manifest also lists a few files by their path below ns3env/exp23 (same name, no other candidate directories are searched)
    for p in (os.path.join(ROOT, f), os.path.join(ROOT, 'ns3env', 'exp23', os.path.basename(f))):
        if os.path.exists(p): return p
for f, v in sorted(files.items()):
    p = locate(f)
    ok = p is not None and h(open(p, 'rb').read()) == v; bad += (not ok); print(('OK   ' if ok else 'FAIL ') + f)
d = open(os.path.join(ROOT, 'docs', '27_bse1_design_predeclared.md'), 'rb').read(); i = d.find(b'\n## Amendment A1')
ok = i > 0 and 'docs/27_bse1_design_predeclared.md' in pre and h(d[:i]) == pre['docs/27_bse1_design_predeclared.md']
if not ok:                                  # tolerate the newline that separated the appended section
    ok = i > 0 and any(h(d[:i + k]) == pre.get('docs/27_bse1_design_predeclared.md') for k in (0, 1))
bad += (not ok); print(('OK   ' if ok else 'FAIL ') + 'design file before amendment A1 equals the pre-A1 hash')
print('pre-A1 hashes kept for:', ', '.join(sorted(pre)))
r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'verify_freeze.py')], stdout=subprocess.DEVNULL).returncode; bad += (r != 0); print(('OK   ' if r == 0 else 'FAIL ') + 'tools/verify_freeze.py (43 frozen VAL10-era files)')
print('FAILED CHECKS:', bad) if bad else print('ALL CHECKS PASSED'); sys.exit(1 if bad else 0)
