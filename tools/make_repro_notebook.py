"""Generate FANET_LT_E1_Reproduction.ipynb (the reproducibility notebook for the final validated study).  Run: python tools/make_repro_notebook.py"""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
cells = []
def md(s): cells.append({'cell_type': 'markdown', 'metadata': {}, 'source': s.strip('\n').splitlines(True)})
def code(s): cells.append({'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': s.strip('\n').splitlines(True)})

md(r"""
# LT+E1 in FANETs — reproducibility notebook (Python + ns-3 + Google Colab)

Reproduces the **final validated study** (docs/25, VAL10: 43 fresh seeds, 7 scenarios, 8 strategies, 2,408 simulation runs) without changing the algorithm, thresholds, simulation parameters or experimental design. Nothing in this notebook tunes or re-designs anything; the frozen method files are hash-checked first and the notebook stops if any differs.

**What it does (in order):** mount Drive → unpack the project package → install ns-3 and Python dependencies → verify the frozen files (sha256) → ns-3 self-test → *reproducibility check* (re-runs 10 VAL10 jobs and compares each, message by message, with the stored result) → optional re-run of VAL10 (one scenario or all) with continuous saving to Drive → statistical analysis → tables and figures → copy everything to Drive.

**Before the first run (once):** put `FANET_NS3_package.zip` in `MyDrive/FANET_LT/`. Optional, to analyse the stored results without re-simulating: put `FANET_VAL10_summary_data.tar.gz` (and, for the failure-cause and scenario-verification sections, `FANET_VAL10_raw_logs_part1.tar` and `_part2.tar`) in `MyDrive/FANET_LT/data/`.

**Choose a mode in the next cell, then Runtime → Run all.**

| mode | `RERUN` | what you get | time on a 2-vCPU Colab runtime |
|---|---|---|---|
| A. check only | `'none'`, no data archive | install, hash check, self-test, 10-job reproducibility check | ≈ 5–10 min |
| B. analyse stored results | `'none'` + data archive in `data/` | A + all VAL10 tables and figures from the stored raw results | ≈ 15–25 min |
| C. one scenario | `'mf24:base'` (any `workload:scenario`) | A + 301 + 43 fresh runs of that scenario, compared seed by seed with the stored cells | ≈ 25–40 min |
| D. full re-run | `'all'` | A + all 2,408 runs from scratch, full analysis, comparison with the reported tables | ≈ 3–4 h (keep the tab open; re-run the notebook if the runtime stops: finished jobs are skipped) |

Results are written on the runtime's local disk and **copied to Drive every few minutes** (`MyDrive/FANET_LT/results/rerun_val10/`), so a disconnected session loses at most a few minutes of work. Final tables/figures/logs go to `MyDrive/FANET_LT/outputs/`.
""")
code(r"""
#@title 0. Configuration (the only cell you need to edit)
DRIVE_FOLDER      = 'FANET_LT'      # folder in MyDrive that holds the package, data/, results/, outputs/, logs/
RERUN             = 'none'          # 'none' | 'mf24:base' (or any 'workload:scenario', comma separated) | 'all'
RUN_SELFTEST      = True            # ~1 min: ns-3 range, MAC delay, determinism
RUN_REPRO_CHECK   = True            # ~2-4 min: 10 VAL10 jobs must be identical to the stored results
ANALYSE           = True            # statistical analysis of whatever data is present
FIGURES           = True
WORKERS           = None            # None = number of CPUs (Colab free: 2)
""")
code(r"""
# 1. Drive, folders, project package (idempotent: safe to run again after a disconnect)
import os, sys, zipfile, shutil, subprocess, time, json, platform, threading, glob, tarfile
ON_COLAB = False
try:
    from google.colab import drive
    drive.mount('/content/drive'); DRIVE = '/content/drive/MyDrive'; ON_COLAB = True
except ImportError:                        # not on Colab: use a local stand-in folder
    DRIVE = os.environ.get('FANET_DRIVE', os.path.expanduser('~/FANET_drive'))
BASE = os.path.join(DRIVE, DRIVE_FOLDER)
for sub in ('data', 'results', 'outputs', 'logs', 'frozen'): os.makedirs(os.path.join(BASE, sub), exist_ok=True)
WORK = '/content' if ON_COLAB else os.environ.get('FANET_WORK', os.path.expanduser('~/fanet_work'))
os.makedirs(WORK, exist_ok=True); ROOT = os.path.join(WORK, 'FANET_PY')
zp = os.path.join(BASE, 'FANET_NS3_package.zip')
if not os.path.isdir(os.path.join(ROOT, 'ns3env')):
    assert os.path.exists(zp), f'Upload FANET_NS3_package.zip to {BASE} first (see the top of this notebook)'
    zipfile.ZipFile(zp).extractall(WORK)
os.chdir(ROOT); print('project folder:', ROOT, '| Drive folder:', BASE, '| on Colab:', ON_COLAB)
NCPU = WORKERS or os.cpu_count() or 2
STAMP = time.strftime('%Y%m%d_%H%M%S')
def sh(cmd, log=None, cwd=None, env=None):
    # run a command, stream its output (cppyy's harmless 'Failed to materialize symbols' lines are hidden), optionally tee to a log file
    p = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=cwd or ROOT, env=env)
    f = open(log, 'a') if log else None
    for line in p.stdout:
        if f: f.write(line)
        if 'materialize' not in line and 'cling' not in line.lower(): print(line.rstrip(), flush=True)
    if f: f.close()
    return p.wait()
""")
code(r"""
# 2. Install ns-3 (pip wheel 'ns3', Python bindings via cppyy) and the Python dependencies; record the environment on Drive
r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'ns3', 'numpy', 'scipy', 'pandas', 'matplotlib', 'scikit-learn'], capture_output=True, text=True)
print(r.stdout[-400:], r.stderr[-600:])
import importlib.util
sp = importlib.util.find_spec('ns3'); where = list(sp.submodule_search_locations)[0] if sp else ''
print('ns3 installed at', where)
assert where, 'ns3 did not install: see the pip output above'
assert 'test' not in where.lower(), 'the ns-3 loader ignores library paths containing "test"'
env_txt = os.path.join(BASE, 'logs', f'environment_{STAMP}.txt')
with open(env_txt, 'w') as f:
    f.write(f'python {platform.python_version()}  {platform.platform()}\ncpus {os.cpu_count()}\n')
    f.write(subprocess.run([sys.executable, '-m', 'pip', 'freeze'], capture_output=True, text=True).stdout)
print('python', platform.python_version(), '| cpus', os.cpu_count(), '| environment recorded in', env_txt)
""")
code(r"""
# 3. Verify the frozen method (sha256 of the 43 frozen files: decision code, E1 coefficients, suites, analysis scripts, designs)
rc = sh(f'{sys.executable} tools/verify_freeze.py')
assert rc == 0, 'A frozen file differs from the validated version: stop here and re-extract the package.'
for f in ('docs/20_freeze_manifest.json', 'docs/24_freeze_manifest.json', 'docs/25_freeze_manifest.json', 'docs/23_cal23.json', 'docs/25_design_predeclared.md', 'docs/25_power.json', 'docs/25_repro_reference.json', 'runs/FINAL_LOCK.json'):
    if os.path.exists(f): shutil.copy2(f, os.path.join(BASE, 'frozen', os.path.basename(f)))
print('frozen configuration copied to', os.path.join(BASE, 'frozen'))
""")
code(r"""
# 4. ns-3 self-test (every line must say PASS; ~1 min)
LOG = os.path.join(BASE, 'logs')
if RUN_SELFTEST:
    assert sh(f'{sys.executable} ns3env/selftest.py', log=os.path.join(LOG, f'selftest_{STAMP}.log')) == 0, 'self-test failed: stop here'
""")
code(r"""
# 5. Reproducibility check: re-run 10 VAL10 jobs (seed 5301: all 8 strategies on mf24 base, LT+E1 on mf24 hl1 and mf96 base) and compare each, message by message, with the stored result
if RUN_REPRO_CHECK:
    rc = sh(f'{sys.executable} repro25_check.py', cwd=os.path.join(ROOT, 'ns3env', 'exp23'), log=os.path.join(LOG, f'repro_check_{STAMP}.log'))
    print('\nREPRODUCIBILITY CHECK:', 'PASSED - this runtime reproduces the stored VAL10 results exactly' if rc == 0 else 'DIFFERENCES FOUND - see the log; do not interpret re-run results until this is understood')
""")
code(r"""
# 6. Helpers: continuous, crash-safe copy of results to Drive (appends only complete JSON lines of the big .jsonl files)
RUNDIR = os.path.join(ROOT, 'runs', 'ns3_25_val10'); DRIVE_RUN = os.path.join(BASE, 'results', 'rerun_val10')
def sync(src, dst):
    n = 0
    for dp, dn, fn in os.walk(src):
        rel = os.path.relpath(dp, src); os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for f in fn:
            s = os.path.join(dp, f); d = os.path.join(dst, rel, f)
            try:
                ss = os.path.getsize(s); ds = os.path.getsize(d) if os.path.exists(d) else -1
                if ds == ss: continue
                if f.endswith('.jsonl'):
                    # append only complete lines; if the destination is not a clean prefix of the source (e.g. a copy was interrupted), rewrite it
                    with open(s, 'rb') as a:
                        clean = ds >= 0 and ds <= ss
                        if clean and ds > 0:
                            a.seek(ds - 1); clean = a.read(1) == b'\n'
                            if clean:
                                with open(d, 'rb') as b0: b0.seek(ds - 1); clean = b0.read(1) == b'\n'
                        if not clean: ds = 0
                        a.seek(ds); data = a.read()
                    cut = data.rfind(b'\n') + 1
                    if cut == 0 and ds > 0: continue
                    with open(d, 'ab' if (clean and ds > 0) else 'wb') as b: b.write(data[:cut])
                else: shutil.copy2(s, d)
                n += 1
            except OSError as e: print('sync warning:', e)
    return n
def restore(src, dst):
    # Drive -> local; drops a possibly incomplete last line of each .jsonl
    n = sync(src, dst) if os.path.isdir(src) else 0
    for f in glob.glob(os.path.join(dst, '*.jsonl')):
        b = open(f, 'rb').read(); cut = b.rfind(b'\n') + 1
        if cut != len(b): open(f, 'wb').write(b[:cut])
    return n
class BgSync(threading.Thread):
    def __init__(self, src, dst, every=300): super().__init__(daemon=True); self.src, self.dst, self.every, self.stop = src, dst, every, threading.Event()
    def run(self):
        while not self.stop.wait(self.every): sync(self.src, self.dst)
def nlines(d): return sum(sum(1 for _ in open(f)) for f in glob.glob(os.path.join(d, 'w*.jsonl')))
""")
code(r"""
# 7. Mode B: restore the stored VAL10 results from Drive/data (only when RERUN == 'none')
DATA = os.path.join(BASE, 'data'); HAVE_STORED = False; HAVE_RAW = False
if RERUN == 'none':
    os.makedirs(RUNDIR, exist_ok=True)
    a = os.path.join(DATA, 'FANET_VAL10_summary_data.tar.gz'); bs = sorted(glob.glob(os.path.join(DATA, 'FANET_VAL10_raw_logs*.tar')))
    if os.path.exists(a) and not glob.glob(os.path.join(RUNDIR, 'w*.jsonl')): tarfile.open(a).extractall(os.path.join(ROOT, 'runs'))
    if bs and not os.path.isdir(os.path.join(RUNDIR, 'raw')):
        for b in bs: tarfile.open(b).extractall(os.path.join(ROOT, 'runs'))
    HAVE_STORED = bool(glob.glob(os.path.join(RUNDIR, 'w*.jsonl'))); HAVE_RAW = os.path.isdir(os.path.join(RUNDIR, 'raw')) and len(os.listdir(os.path.join(RUNDIR, 'raw'))) > 0
    print('stored VAL10 summaries:', HAVE_STORED, '| stored raw logs:', HAVE_RAW, '| lines:', nlines(RUNDIR) if HAVE_STORED else 0)
    if not HAVE_STORED: print('No data archive in', DATA, '- analysis is skipped (mode A). Use RERUN to simulate.')
""")
code(r"""
# 8. Modes C/D: re-run VAL10 (resumable).  Stage 1 = 7 strategies, stage 2 = the budget-matched random trigger.  Finished jobs are skipped after any restart.
SCEN_ARG = 'all' if RERUN == 'all' else RERUN
NSC = 7 if RERUN == 'all' else len(RERUN.split(','))
if RERUN != 'none':
    assert not glob.glob(os.path.join(RUNDIR, 'w*.jsonl')) or os.path.isdir(DRIVE_RUN), 'runs/ns3_25_val10 already holds data from another mode in this runtime: choose Runtime > Disconnect and delete runtime, then run the notebook again with the mode you want'
    os.makedirs(RUNDIR, exist_ok=True); print('restored from Drive:', restore(DRIVE_RUN, RUNDIR), 'files')
    bg = BgSync(RUNDIR, DRIVE_RUN); bg.start()
    for stage, per in ((1, 43 * 7), (2, 43)):
        log = os.path.join(LOG, f'suite25_stage{stage}_{STAMP}.log'); expected = None
        p = subprocess.Popen([sys.executable, 'suite25.py', '--stage', str(stage), '--workers', str(NCPU), '--scen', SCEN_ARG], cwd=os.path.join(ROOT, 'ns3env', 'exp23'), stdout=open(log, 'w'), stderr=subprocess.STDOUT)
        t0 = time.time()
        while p.poll() is None:
            time.sleep(60); print(f'stage {stage}: {nlines(RUNDIR)} result lines in total, {(time.time() - t0) / 60:.0f} min elapsed', flush=True)
        assert p.returncode == 0, f'stage {stage} failed; see {log}'
    bg.stop.set(); print('final copy to Drive:', sync(RUNDIR, DRIVE_RUN), 'files')
    total = nlines(RUNDIR); want = NSC * 43 * 8
    print(f'completed result lines: {total} (expected {want})'); assert total >= want, 'some jobs are missing: run this cell again (finished jobs are skipped)'
""")
code(r"""
# 9. Statistical analysis (frozen scripts, run once on the data present)
OUT_TAG = '25_val10_repro'; ANALYSED = False
have_all = RERUN == 'all' or (RERUN == 'none' and HAVE_STORED)
if ANALYSE and RERUN not in ('none', 'all'):
    sh(f'{sys.executable} ns3env/exp23/compare_subset25.py runs/ns3_25_val10')        # seed-by-seed comparison with docs/25_val10_cells.csv
elif ANALYSE and have_all:
    envs = dict(os.environ, A25_RUN=RUNDIR, A25_OUT=OUT_TAG)
    assert sh(f'{sys.executable} ns3env/exp23/analysis25.py', env=envs, log=os.path.join(LOG, f'analysis25_{STAMP}.log')) == 0
    import difflib
    new = open(f'docs/{OUT_TAG}_results.md').read().splitlines(); ref = open('docs/25_val10_results.md').read().splitlines()
    diff = [l for l in difflib.unified_diff(ref, new, 'reported', 'reproduced', lineterm='', n=0) if not l.startswith(('---', '+++', '@@'))]
    print('\nCOMPARISON WITH THE REPORTED RESULTS (docs/25_val10_results.md):', 'IDENTICAL' if not diff else f'{len(diff)} differing lines')
    if diff: print('\n'.join(diff[:30])); print('(Without the raw logs the scenario-verification table and the failure-cause section cannot be computed: differences limited to those parts are expected in mode B without the raw-log archives.)' if not HAVE_RAW and RERUN == 'none' else '')
    ANALYSED = True
    txt = open(f'docs/{OUT_TAG}_results.md').read(); i = txt.find('CONFIRMATORY'); print(txt[max(0, i - 40): i + 2200])
elif ANALYSE: print('No VAL10 data present (mode A): analysis skipped.')
""")
code(r"""
# 10. Figures (from the derived tables; Fig. 4 additionally from the raw per-message results if present)
if FIGURES:
    figdir = os.path.join(ROOT, 'figures', 'final25_repro')
    sh(f'{sys.executable} ns3env/exp23/figures25.py {figdir} {RUNDIR}')
    from IPython.display import Image, display
    for f in sorted(glob.glob(os.path.join(figdir, '*.png'))): display(Image(f))
""")
code(r"""
# 11. Save everything to Drive: tables, figures, logs (nothing is lost when the session ends)
OUTD = os.path.join(BASE, 'outputs', STAMP); os.makedirs(OUTD, exist_ok=True)
for pat in ('docs/25_val10_repro_*', 'figures/final25_repro/*'):
    for f in glob.glob(os.path.join(ROOT, pat)): shutil.copy2(f, OUTD)
for f in glob.glob(os.path.join(LOG, f'*{STAMP}*')): shutil.copy2(f, OUTD)
shutil.copy2(env_txt, OUTD)
print('saved to', OUTD); print(sorted(os.listdir(OUTD)))
if RERUN != 'none': print('raw results and logs of the re-run:', DRIVE_RUN)
""")
md(r"""
## Appendix — what is and is not reproduced here

* **Reproduced by this notebook:** the final validation (docs/25, VAL10): simulation (ns-3.44, stock AODV, 802.11b, 15 UAVs), decision layer (LT, E1, comparators, matched random trigger), statistics (paired sign-flip permutation, paired bootstrap, Holm), tables, figures.
* **Earlier investigations** (docs/01–24: literature, environment validation, failure-cause analysis, failed and inconclusive experiments, TEST7/8/9) are documented in `docs/INDEX_investigations.md` with design files, seeds, code and result tables. The original pipeline for docs/01–20 is the notebook `FANET_NS3_Colab.ipynb` (kept unchanged). The seed pools used by earlier stages are refused by the VAL10 guard, so earlier data cannot be overwritten by this notebook.
* **Not part of this notebook:** MATLAB (abandoned by decision of 2026-12-20; the unused side-product is archived and documented).
* Re-running with a different ns-3/cppyy build can change results; the reproducibility check in cell 5 tells you whether your runtime reproduces the stored runs exactly.
""")
nb = {'cells': cells, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}, 'language_info': {'name': 'python'}, 'colab': {'provenance': [], 'name': 'FANET_LT_E1_Reproduction.ipynb'}}, 'nbformat': 4, 'nbformat_minor': 5}
out = os.path.join(ROOT, 'FANET_LT_E1_Reproduction.ipynb'); json.dump(nb, open(out, 'w'), indent=1); print('wrote', out, len(cells), 'cells')
