"""Verify the SRC-control files (V4.3) against docs/28_freeze_manifest.json and docs/28_analysis_hash.json (sha256), and run tools/verify_freeze.py and tools/verify_freeze27.py.  Read-only.
Chronology: docs/28_freeze_manifest.json was written before the first SRC run; analysis28.py was hashed (docs/28_analysis_hash.json) while the run was in progress and before any SRC result was looked at.
Usage: python tools/verify_freeze28.py   (exit 1 if a check fails)"""
import os, sys, json, hashlib, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); bad = 0
def h(b): return hashlib.sha256(b).hexdigest()
m = json.load(open(os.path.join(ROOT, 'docs', '28_freeze_manifest.json')))['files']; m.update({k: v for k, v in json.load(open(os.path.join(ROOT, 'docs', '28_analysis_hash.json'))).items() if k.endswith('.py')})
for f, v in sorted(m.items()):
    p = os.path.join(ROOT, f); ok = os.path.exists(p) and h(open(p, 'rb').read()) == v; bad += (not ok); print(('OK   ' if ok else 'FAIL ') + f)
for t in ('verify_freeze.py', 'verify_freeze27.py'):
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', t)], stdout=subprocess.DEVNULL).returncode; bad += (r != 0); print(('OK   ' if r == 0 else 'FAIL ') + 'tools/' + t)
print('FAILED CHECKS:', bad) if bad else print('ALL CHECKS PASSED'); sys.exit(1 if bad else 0)
