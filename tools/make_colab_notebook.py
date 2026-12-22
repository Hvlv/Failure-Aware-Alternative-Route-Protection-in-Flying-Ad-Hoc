"""Builds FANET_Colab.ipynb (resumable, minimal manual steps).  Run:  python tools/make_colab_notebook.py"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cells = []
def md(s): cells.append(dict(cell_type="markdown", metadata={}, source=s.strip("\n").splitlines(True)))
def code(s): cells.append(dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.strip("\n").splitlines(True)))

md("""
# FANET second-copy simulation – Python reference implementation (Colab, resumable)

**What this notebook does:** runs every test, the T0 regression, all control-plane suites (Hello/RREQ on the shared channel, queue information,
replica timing, no-route recovery, MAC sensitivity, diagnostics for items 4 and 5), builds all tables and figures, and zips the result.

**How to use it (3 steps):**
1. Upload `FANET_Python_package.zip` to your Google Drive folder `MyDrive/FANET_LT/` (once).
2. *Runtime → Run all.* (First Drive prompt: allow access.)
3. If the runtime disconnects or you stop it: *Runtime → Run all* again. Every finished task is a file on Drive (`runs/<suite>/tasks/*.json.gz`)
   and is skipped next time, so nothing is recomputed.

The package already contains the finished raw data of all suites (`runs/ctrl_*/tasks`), so *Run all* first re-verifies and then only builds tables and figures (a few minutes).
To recompute a suite from scratch, delete its `runs/ctrl_<suite>/tasks` folder on Drive. Rough times on a 2-core CPU (estimates; round 2 took 27 min in the cloud workspace used here): tests + regression + reproduction check about 5 min; round 1 about 1-2 h; round 2 about 30-40 min. Use *Runtime → Change runtime type → High-RAM* if offered; no GPU is needed.

**Seed policy:** calibration seeds 1–10 only. Regression seeds 9001+ are never used to tune anything. The 30 final evaluation seeds (1001–1030)
are **not used anywhere in this notebook**. Do not run MATLAB migration until the methodology is frozen.
""")
code("""
# 1. Mount Drive, unpack the package once, set the working folder (idempotent)
import os, sys, zipfile
try:
    from google.colab import drive
    drive.mount('/content/drive')
    BASE = '/content/drive/MyDrive/FANET_LT'
except ImportError:                       # running somewhere else (local): use the current folder
    BASE = os.path.abspath('.')
ROOT = BASE + '/FANET_PY'
os.makedirs(BASE, exist_ok=True)
zp = BASE + '/FANET_Python_package.zip'
if not os.path.isdir(ROOT + '/fanet'):
    assert os.path.exists(zp), 'Upload FANET_Python_package.zip to ' + BASE
    zipfile.ZipFile(zp).extractall(BASE)
os.chdir(ROOT); sys.path.insert(0, ROOT)
os.environ['FANET_WORKERS'] = str(os.cpu_count() or 2)
print('working folder', ROOT, '| workers', os.environ['FANET_WORKERS'])
""")
code("""
# 2. Environment
import numpy, scipy, pandas, matplotlib, platform
print(platform.python_version(), numpy.__version__, scipy.__version__, pandas.__version__, matplotlib.__version__)
""")
md("## 3. Tests (every line must say `0 ... failed`)")
code("""
import subprocess
def sh(cmd, tail=None):
    # run a shell command and stream its output line by line (so a long cell shows progress)
    p = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    lines = []
    for line in p.stdout:
        lines.append(line.rstrip())
        if tail is None: print(line.rstrip(), flush=True)
    p.wait()
    if tail: print('\\n'.join(lines[-tail:]))
    return p.returncode
for t in ('test_netsim', 'test_strategies', 'test_control'):
    print('==', t); sh(f'python tests/{t}.py | grep -E "SUMMARY|FAIL"')
""")
md("## 4. T0 regression (collision-free simulator must reproduce the saved baseline exactly)")
code("""
import json
sh('python tests/regression_T0.py runs/T0_new 1:11 > /dev/null')
a = json.load(open('runs/T0_regression/summary.json')); b = json.load(open('runs/T0_new/summary.json'))
print('T0 regression identical to the saved baseline:', a == b)
assert a == b, 'T0 regression differs: stop and investigate before using any result'
""")
md("## 4b. Reproduction check: Colab must reproduce the stored raw data exactly (about 2 min)")
code("""
rc = sh('python -W ignore experiments/check_reproduce.py')
assert rc == 0, 'Colab results differ from the stored raw data: report this before using any new result'
""")
md("""
## 5. Suites (resumable)
`run_suite(name, hours)` runs one suite and stops cleanly between tasks after `hours`; run the cell again to continue. The call returns `DONE` when finished.
Round 1 answers items 1–3 and 6 (information models x load x replica timing; queue information; no-route wait). Round 2 holds the diagnostics for items 4, 5, 7.
""")
code("""
def run_suite(name, hours=3.0, env=''):
    print('==', name)
    return sh(f'{env} FANET_MAXSEC={int(hours*3600)} python -W ignore experiments/ctrl_suites.py {name} | tail -2')
for s in ('info_channel', 'queue_info'): run_suite(s)
""")
code("""
run_suite('queue_flows', env='FANET_STRATS=primary_only,lifetime_rule,always_copy')
run_suite('noroute')
""")
code("""
for s in ('service', 'select', 'mac', 'ctrlprio', 'overhead'): run_suite(s)
""")
md("## 6. Tables (CSV in `tables/`) – every number in the report comes from these files")
code("""
import warnings; warnings.filterwarnings('ignore')
for s in ('info_channel', 'queue_info', 'queue_flows', 'noroute', 'service', 'select', 'mac', 'ctrlprio', 'overhead'):
    if os.path.isdir(f'runs/ctrl_{s}/tasks'):
        print('=====', s); sh(f'python -W ignore analysis/ctrl_analysis.py {s} tables', tail=12)   # full tables are written to tables/*.csv
""")
code("""
sh('python -W ignore analysis/ctrl_report.py', tail=2)   # docs/11_results_tables.md (T1-T10)
""")
md("## 7. Figures and the package of results")
code("""
sh('python analysis/ctrl_figures.py')
import glob; print(sorted(glob.glob('figures/*.png')))
""")
code("""
import shutil
shutil.make_archive(BASE + '/FANET_results', 'zip', ROOT, 'tables')
print('tables zipped to', BASE + '/FANET_results.zip', '(raw per-task data stays in runs/ on Drive)')
""")
md("""
## Where everything is
`runs/ctrl_<suite>/tasks/*.json.gz` raw per-task data (summaries and per-message, per-hop logs) · `tables/*.csv` results · `figures/*.png` · `docs/` design, parameter register
(`04_parameter_register.csv`), MAC verification, reconciliation, results · `tests/` · `logs/`.
""")
nb = dict(cells=cells, metadata=dict(kernelspec=dict(display_name="Python 3", language="python", name="python3"),
                                    language_info=dict(name="python"), colab=dict(provenance=[])), nbformat=4, nbformat_minor=5)
json.dump(nb, open(os.path.join(ROOT, "FANET_Colab.ipynb"), "w"), indent=1)
print("written FANET_Colab.ipynb with", len(cells), "cells")
