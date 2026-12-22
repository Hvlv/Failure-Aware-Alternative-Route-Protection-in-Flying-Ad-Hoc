"""Verify that the frozen method files are byte-identical to the validated ones (sha256).  Read-only.
Manifests checked: docs/20 (24 files, frozen before the final evaluation), docs/24 (TEST9), docs/25 (VAL10, includes the E1 coefficients docs/23_cal23.json and the frozen decision code).
Exit code 1 if any file differs.   Usage: python tools/verify_freeze.py"""
import sys, os, json, hashlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def locate(f):
    for p in (os.path.join(ROOT, f), os.path.join(ROOT, 'ns3env', f.split('/', 1)[1] if '/' in f else f)):
        if os.path.exists(p): return p
bad = 0; total = 0
for name in ('20_freeze_manifest.json', '24_freeze_manifest.json', '25_freeze_manifest.json'):
    m = json.load(open(os.path.join(ROOT, 'docs', name))); items = m.get('files', m); b = []
    for f, h in items.items():
        total += 1; p = locate(f)
        if p is None: b.append((f, 'missing')); continue
        if hashlib.sha256(open(p, 'rb').read()).hexdigest() != h: b.append((f, 'DIFFERENT'))
    bad += len(b); print(('OK   ' if not b else 'FAIL ') + f'docs/{name}: {len(items)} files', '' if not b else b)
print(f'{total - bad}/{total} frozen files verified'); sys.exit(1 if bad else 0)
