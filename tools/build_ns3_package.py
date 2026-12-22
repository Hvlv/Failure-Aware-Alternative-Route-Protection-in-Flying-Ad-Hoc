"""Build FANET_NS3_package.zip (upload to Google Drive: MyDrive/FANET_LT/).  Scratch/debug scripts are left out."""
import zipfile, os, re
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
out = os.path.join(root, 'FANET_NS3_package.zip')
dirs = ['fanet', 'ns3env', 'docs', 'golden', 'tools', 'tests', 'experiments', 'tracker', 'figures', 'configs', 'archive']
scratch = re.compile(r'^(dbg.*|t|t_\d+|test_step|test_determinism|probe.*|feas2|feas3|time_r2?|rangesweep|introspect)\.py$')
n = 0
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for d in dirs:
        for dp, dn, fn in os.walk(os.path.join(root, d)):
            dn[:] = [x for x in dn if x not in ('__pycache__', '.cache')]
            for f in fn:
                if f.endswith(('.pyc', '.log')) or (d == 'ns3env' and scratch.match(f)): continue
                p = os.path.join(dp, f); z.write(p, 'FANET_PY/' + os.path.relpath(p, root)); n += 1
    for dp, dn, fn in os.walk(os.path.join(root, 'runs')):
        for f in fn:
            p = os.path.join(dp, f); rel = os.path.relpath(p, root)
            if rel.startswith('runs/ns3_') and not rel.startswith(('runs/ns3_17_', 'runs/ns3_18_', 'runs/ns3_19_', 'runs/ns3_20_', 'runs/ns3_22_', 'runs/ns3_23_', 'runs/ns3_24_', 'runs/ns3_25_', 'runs/ns3_27_', 'runs/ns3_28_')) and 'quick' not in rel and not f.startswith('.w'):   # docs/17 run files are 2+ GB: regenerate them in Colab (section 7) or ask for them separately; their result tables are in docs/17_*.csv
                z.write(p, 'FANET_PY/' + rel); n += 1
    z.write(os.path.join(root, 'requirements-tested.txt'), 'FANET_PY/requirements-tested.txt'); n += 1
    z.write(os.path.join(root, 'runs', 'FINAL_LOCK.json'), 'FANET_PY/runs/FINAL_LOCK.json'); n += 1
    for nbk in ('FANET_NS3_Colab.ipynb', 'FANET_LT_E1_Reproduction.ipynb', 'FANET_LT_E1_Reproduction_v4_2.ipynb', 'FANET_LT_E1_Reproduction_v4_3.ipynb'):
        z.write(os.path.join(root, nbk), 'FANET_PY/' + nbk); n += 1
print(n, 'files,', round(os.path.getsize(out) / 1e6, 2), 'MB ->', out)
