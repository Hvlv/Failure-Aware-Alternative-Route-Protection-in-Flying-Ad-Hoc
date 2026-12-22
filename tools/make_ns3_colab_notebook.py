"""Builds FANET_NS3_Colab.ipynb (ns-3 environment + six strategies; resumable).  Run: python tools/make_ns3_colab_notebook.py"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cells = []
def md(s): cells.append(dict(cell_type="markdown", metadata={}, source=s.strip("\n").splitlines(True)))
def code(s): cells.append(dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.strip("\n").splitlines(True)))
md("""
# FANET second-copy protection on stock ns-3 (Colab, resumable)

**Phases:** 1 *Environment* (stock ns-3: Gauss-Markov mobility, 802.11b, AODV) with independent validation -> 2 *Our method* (the six original strategies, unchanged) -> 3 *Evaluation* (normal and congested, including replication-based background traffic).

**How to use (3 steps):**
1. Upload `FANET_NS3_package.zip` to Google Drive folder `MyDrive/FANET_LT/` (once).
2. *Runtime -> Run all*.  The first cell asks for Drive access.
3. If the runtime disconnects: *Runtime -> Run all* again.  Every finished job is a line in `runs/ns3_*/results.jsonl` and is skipped next time.

Seeds: calibration 1-10 and regression 9001+ only. **The 30 final-evaluation seeds 1001-1030 are refused by the code.**
Set `FANET_QUICK=1` before *Run all* for a 5-minute smoke test with tiny suites (separate `*_quick` result folders).
Rough times on a 2-core CPU: install ~2 min, self-test ~1 min, validation ~5 min, normal suite ~2 min, congested suites ~40 min.
""")
code("""
# 1. Drive + package (idempotent)
import os, sys, zipfile
try:
    from google.colab import drive
    drive.mount('/content/drive'); BASE = '/content/drive/MyDrive/FANET_LT'
except ImportError:
    BASE = os.path.abspath('.')
os.makedirs(BASE, exist_ok=True); ROOT = BASE + '/FANET_PY'
QUICK = os.environ.get('FANET_QUICK') == '1'      # smoke-test mode: tiny suites, results go to *_quick folders
SUF = '_quick' if QUICK else ''; os.environ['FANET_SUFFIX'] = SUF
zp = BASE + '/FANET_NS3_package.zip'
if not os.path.isdir(ROOT + '/ns3env'):
    assert os.path.exists(zp), 'Upload FANET_NS3_package.zip to ' + BASE
    zipfile.ZipFile(zp).extractall(BASE)
os.chdir(ROOT); sys.path.insert(0, ROOT + '/ns3env'); print('working folder', ROOT)
""")
code("""
# 2. Install ns-3 (pip wheel, Linux x86-64, Python 3.10-3.13) and helpers.  Takes ~1-2 min the first time.
import subprocess, sys
r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'ns3', 'numpy', 'scipy', 'pandas', 'matplotlib', 'scikit-learn'], capture_output=True, text=True)
print(r.stdout[-500:], r.stderr[-800:])
import platform; print('python', platform.python_version())
# ns-3's Python loader silently ignores any library path that contains the text "test" - fail early with a clear message
import importlib.util; _sp = importlib.util.find_spec('ns3'); _where = list(_sp.submodule_search_locations)[0] if _sp else ''
print('ns3 installed at', _where); assert 'test' not in _where.lower(), 'ns-3 install path contains "test": the ns-3 loader would ignore it'
""")
code("""
# 3. Self-test: every line must say PASS (the 'Failed to materialize symbols' lines from cppyy are harmless)
import subprocess, sys
def sh(cmd):
    p = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        if 'materialize' not in line: print(line.rstrip(), flush=True)
    return p.wait()
assert sh(f'{sys.executable} ns3env/selftest.py') == 0, 'self-test failed - stop here'
""")
md("## 4. Phase 1: environment validation (independent of our method)")
code("""
sh(f'{sys.executable} ns3env/run_validation.py')
print(open('docs/13_ns3_validation.md').read())
""")
md("## 5. Phases 2-3: the six strategies, normal and congested (resumable)")
code("""
# normal load: 10 calibration seeds x 5 MAC-noise replicates x 6 strategies (300 runs)
sh(f"{sys.executable} ns3env/ns3_suite.py --name normal{SUF} --seeds {'1-2' if QUICK else '1-10'} --reps {'0' if QUICK else '0-4'} --r 0")
sh(f'{sys.executable} ns3env/analyze_ns3.py normal{SUF} > /dev/null')
print(open(f'runs/ns3_normal{SUF}/report.md').read()[:6000])
""")
code("""
# congested: replication-based background copies, r = 16/64/128 per foreground message at the generation instant, and r = 256 spread uniformly
sd, rp = ('1-2', '0') if QUICK else ('1-10', '0-1')
sh(f"{sys.executable} ns3env/ns3_suite.py --name congested_burst{SUF} --seeds {sd} --reps {rp} --r {'32' if QUICK else '16,64,128'} --spread burst")
sh(f"{sys.executable} ns3env/ns3_suite.py --name congested_uniform{SUF} --seeds {sd} --reps {rp} --r {'64' if QUICK else '256'} --spread uniform")
for n in ('congested_burst', 'congested_uniform'): sh(f'{sys.executable} ns3env/analyze_ns3.py {n}{SUF} > /dev/null')
print(open(f'runs/ns3_congested_burst{SUF}/report.md').read()[:6000])
""")
code("""
# optional diagnostic control (NOT one of the six strategies): same trigger as the lifetime rule, but the copy repeats the PRIMARY path.
# If it gains nothing, the gain of the real second copy comes from path diversity and not from bypassing AODV.  ~10 min (tiny in QUICK mode).
S3 = 'primary_only,lifetime_rule,diag_samepath'
sh(f"{sys.executable} ns3env/ns3_suite.py --name diag_normal{SUF} --seeds {'1-2' if QUICK else '1-10'} --reps {'0' if QUICK else '0-4'} --r 0 --strategies {S3}")
sh(f"{sys.executable} ns3env/ns3_suite.py --name diag_burst{SUF} --seeds {'1-2' if QUICK else '1-10'} --reps {'0' if QUICK else '0-1'} --r {'32' if QUICK else '16,64,128'} --spread burst --strategies {S3}")
for n in ('diag_normal', 'diag_burst'): sh(f'{sys.executable} ns3env/analyze_ns3.py {n}{SUF} > /dev/null')
print(open(f'runs/ns3_diag_normal{SUF}/report.md').read()[:1500])
sh(f'{sys.executable} ns3env/diag_ns3.py')
""")
md("""
## 6. Novelty reassessment: proof-of-concept experiments (docs/16)
Is a **deadline-aware second-copy admission** rule (P(primary late) x P(copy on time | primary late), airtime cost, per-run copy budget) worth building?  LT stays the baseline.
PoC1/PoC2 are offline on the existing always_copy rows (seconds); PoC3 is a closed loop in ns-3 on **test seeds 6-10** with a model fitted on seeds 1-5 only.
""")
code("""
# PoC1 (failure correlation) and PoC2 (offline admission frontier): no simulation, calibration seeds only
sh(f'{sys.executable} ns3env/poc_admission.py')
""")
code("""
# PoC3: closed-loop admission diagnostics (NOT one of the six strategies).  Refit the pooled model on seeds 1-5, then run seeds 6-10 (~25 min full, seconds in QUICK mode).
sh(f'{sys.executable} ns3env/admission.py')
ST4 = 'adm_pq_A,adm_pq_B,adm_cost_A,rand_A'
if QUICK:
    sh(f"{sys.executable} ns3env/ns3_suite.py --name poc3_quick --seeds 6 --reps 0 --r 0 --strategies {ST4}")
else:
    sh(f"{sys.executable} ns3env/ns3_suite.py --name poc3_normal --seeds 6-10 --reps 0-4 --r 0 --strategies {ST4}")
    sh(f"{sys.executable} ns3env/ns3_suite.py --name poc3_burst --seeds 6-10 --reps 0-1 --r 64,128 --spread burst --strategies {ST4}")
    sh(f"{sys.executable} ns3env/ns3_suite.py --name poc3_uniform --seeds 6-10 --reps 0-1 --r 256 --spread uniform --strategies {ST4}")
    sh(f'{sys.executable} ns3env/poc3_analyze.py')
""")
md("""
## 7. Investigation phase (docs/17): causes of correlated failures, RAPID-style baseline, multi-flow load, local information, matched airtime budgets
Uses the **fresh diagnostic seed pool 5001-5030** (FIT 5001-5010 for fitting/diagnosis, TEST 5011-5030 evaluated once); the final seeds 1001-1030 and the regression pool stay untouched (`ns3env/pools.py` refuses them).
QUICK mode only runs a tiny cause-tracing job on seed 5001 (no model fitting, no TEST seeds, nothing in `models17/` is overwritten).  The full test phase takes about 2.5 hours on 2 cores.
""")
code("""
# 7a. failure-cause attribution (per-hop MAC ACK/drop + IP drop + positions): FIT seeds, primary_only and always_copy, oracle information
if QUICK:
    sh(f"{sys.executable} ns3env/suite17.py --name cause{SUF} --seeds 5001 --strategies primary_only,always_copy --workloads single,mf24 --info oracle")
else:
    sh(f"{sys.executable} ns3env/suite17.py --name cause --seeds 5001-5010 --strategies primary_only,always_copy --workloads single,bg64,bg128,bg256,bg128_flows,mf24,mf48,mf96,mf144 --info oracle")
sh(f'{sys.executable} ns3env/analysis_causes.py cause{SUF}')
""")
code("""
# 7b. (full mode) exploration + LT runs on the FIT seeds, fit the admission models per workload and information mode, then the whole TEST phase (b1_paced, b2_mf, b3_period)
if not QUICK:
    sh(f"{sys.executable} ns3env/suite17.py --name fit --seeds 5001-5010 --strategies rand@f0.25,lifetime_rule --workloads mf24,mf48,mf96,mf144 --info oracle,local")
    sh(f'{sys.executable} ns3env/fit17.py fit')
    sh('bash ns3env/run_test_phase.sh')        # about 2 hours
    for a in ('b1', 'b2', 'calib'): sh(f'{sys.executable} ns3env/analysis_b.py {a}')
else:
    print('QUICK mode: model fitting and the TEST phase are skipped (they would consume the TEST seeds).')
""")
code("""
# 7c. why LT does not outperform: all six strategies on the FIT seeds, then flag recall by failure cause, path-level comparison, margin replay
if QUICK:
    sh(f"{sys.executable} ns3env/suite17.py --name cause6{SUF} --seeds 5001 --strategies primary_only,lifetime_rule,always_copy,no_shared_relays,spatial_sep,better_single --workloads single --info oracle")
else:
    sh(f"{sys.executable} ns3env/suite17.py --name cause6 --seeds 5001-5010 --strategies primary_only,lifetime_rule,always_copy,no_shared_relays,spatial_sep,better_single --workloads single,mf24,mf96 --info oracle")
sh(f"{sys.executable} ns3env/analysis_paths.py cause6{SUF}")
sh(f"{sys.executable} ns3env/analysis_lt.py cause6{SUF}")
""")
md("""
## 8. docs/18: AODV-state risk trigger and the theta_M threshold, tested separately (fresh pool DIAG2)
FIT2 = seeds 5031-5040 (feature study, threshold calibration, matched random controls), TEST2 = 5041-5070 (evaluated once).  Design and amendments: `docs/18_design_predeclared.md`.  All decisions use **local** information (reports + the source's own AODV table).  QUICK mode runs one seed and skips calibration and the TEST2 evaluation.  The full evaluation takes about 3 hours on 2 cores.
""")
code("""
# 8a. identity checks: lt2 with the original trigger and theta = 1 s equals lifetime_rule message for message; the AODV watch is read-only
if QUICK:
    sh(f"{sys.executable} ns3env/suite18.py --name fit2{SUF} --seeds 5031 --strategies lifetime_rule,lt2:th1:none,lt2:th1:all,lt2:th0:all --workloads single --info local")
else:
    sh(f"{sys.executable} ns3env/suite18.py --name fit2 --seeds 5031-5040 --strategies primary_only,lifetime_rule,lt2:th1:all,lt2:th0:all --workloads single,mf24,mf96,mf144 --info local")
    sh(f"{sys.executable} ns3env/fit18.py fit2")
    sh(f"{sys.executable} ns3env/suite18.py --name fit2 --seeds 5031-5040 --strategies lt2:th1:T,lt2:th0:T --workloads single,mf24,mf96,mf144 --info local")
    sh(f"{sys.executable} ns3env/fit18.py rand_b")
""")
code("""
# 8b. one-shot TEST2 evaluation (amendments A2/A3 included) and the paired analysis (permutation test, Holm, paired bootstrap)
if not QUICK:
    os.environ['PY'] = sys.executable; os.environ['NOWAIT'] = '1'
    sh('bash ns3env/run_test2.sh'); sh('bash ns3env/run_test2b.sh')
    sh(f"{sys.executable} ns3env/analysis18.py test2 rep0"); sh(f"{sys.executable} ns3env/analysis18.py test2 all")
else:
    print('QUICK mode: TEST2 seeds are never run in the smoke test.')
""")
md("""
## 9. docs/19: ablation of the backup feasibility condition (Per-Hop Survival vs whole-route lifetime)
Pool DIAG3 = seeds 5071-5100 (one-shot).  Arms: `lt3:ph` (= lifetime_rule), `lt3:wr` (min link lifetime >= delivery time), `lt3:wd` (min link lifetime >= remaining deadline).  Only the feasibility condition of the backup differs.  Design: `docs/19_design_predeclared.md`.  QUICK mode: one seed, one workload, no DIAG3 seeds.
""")
code("""
if QUICK:
    sh(f"{sys.executable} ns3env/suite18.py --name abl19{SUF} --seeds 5031 --strategies lifetime_rule,lt3:ph,lt3:wr,lt3:wd --workloads single --info local")
else:
    os.environ['PY'] = sys.executable
    sh('bash ns3env/run_abl19.sh'); sh(f"{sys.executable} ns3env/analysis19.py")
""")
md("""
## 10. docs/20: frozen final evaluation (seeds 1001-1030)
The method was frozen by `tools/freeze_final.py` (sha256 manifest `docs/20_freeze_manifest.json`; design `docs/20_final_design_predeclared.md`).  The final seeds are opened only with the token in `runs/FINAL_LOCK.json`; `suite20.py` refuses to start if any frozen file differs from the manifest.  **QUICK mode never touches seeds 1001-1030**: it runs the pipeline on one DIAG3 seed (`--dry`).  The full mode re-runs the whole final evaluation (2,880 runs, about 1-4 hours, ~2.6 GB of raw output) and the analysis; results are expected to be bit-identical to `docs/20_final_*.csv` if the environment is the same.
""")
code("""
if QUICK:
    sh(f"{sys.executable} ns3env/suite20.py --dry --seeds 5071 --workloads single --workers 1")
    sh(f"{sys.executable} ns3env/analysis20.py dry")
else:
    import json
    os.environ['FANET_FINAL_TOKEN'] = json.load(open(ROOT + '/runs/FINAL_LOCK.json'))['token']
    sh(f"{sys.executable} ns3env/suite20.py --workers 2"); sh(f"{sys.executable} ns3env/analysis20.py final")
""")
code("""
# figures and a zip of everything produced
sh(f'{sys.executable} ns3env/make_figures.py')
import shutil; shutil.make_archive(BASE + f'/FANET_NS3_results{SUF}', 'zip', ROOT, 'runs'); print('results zip:', BASE + f'/FANET_NS3_results{SUF}.zip')
""")
nb = dict(cells=cells, metadata=dict(kernelspec=dict(name="python3", display_name="Python 3"), language_info=dict(name="python")), nbformat=4, nbformat_minor=5)
out = os.path.join(ROOT, "FANET_NS3_Colab.ipynb"); json.dump(nb, open(out, "w"), indent=1); print("wrote", out)
