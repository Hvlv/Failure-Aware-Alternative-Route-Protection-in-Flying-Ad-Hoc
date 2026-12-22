"""Freeze the method for the final evaluation (docs/20): hash the frozen files, write docs/20_freeze_manifest.json and the lock token in runs/FINAL_LOCK.json.
 python3 tools/freeze_final.py          (prints the token; the final suite needs it in FANET_FINAL_TOKEN)"""
import hashlib, json, glob, os, datetime
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
files = sorted(glob.glob(os.path.join(ROOT, 'fanet', '*.py'))) + [os.path.join(ROOT, 'ns3env', f) for f in
        ('ns3strat.py', 'fanet_ns3.py', 'fanet_ns3.hpp', 'srfwd.hpp', 'pools.py', 'lt2.py', 'adm17.py', 'admission.py', 'suite20.py', 'analysis20.py', 'analysis18.py', 'analyze17.py')] + [os.path.join(ROOT, 'docs', '20_final_design_predeclared.md')]
man = dict(created=datetime.datetime.now().isoformat(timespec='seconds'), files={os.path.relpath(f, ROOT): hashlib.sha256(open(f, 'rb').read()).hexdigest() for f in files})
mp = os.path.join(ROOT, 'docs', '20_freeze_manifest.json')
assert not os.path.exists(os.path.join(ROOT, 'runs', 'FINAL_LOCK.json')), 'already frozen'
json.dump(man, open(mp, 'w'), indent=1)
tok = hashlib.sha256(open(mp, 'rb').read()).hexdigest()[:32]
json.dump(dict(token=tok, manifest='docs/20_freeze_manifest.json'), open(os.path.join(ROOT, 'runs', 'FINAL_LOCK.json'), 'w'))
print('frozen', len(man['files']), 'files; token', tok)
