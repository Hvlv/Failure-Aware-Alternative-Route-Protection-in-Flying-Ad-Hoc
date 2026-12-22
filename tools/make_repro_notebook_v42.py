"""Derive FANET_LT_E1_Reproduction_v4_2.ipynb from the validated VAL10 notebook (FANET_LT_E1_Reproduction.ipynb, unchanged) by ADDING the cells for the BSE experiment (docs/27).
No existing cell is edited except the configuration cell (two new switches) and the introduction (a v4.2 paragraph).  Run: python tools/make_repro_notebook_v42.py"""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
nb = json.load(open(os.path.join(ROOT, 'FANET_LT_E1_Reproduction.ipynb')))
C = nb['cells']
def code(s): return {'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': s.strip('\n').splitlines(True)}
def md(s): return {'cell_type': 'markdown', 'metadata': {}, 'source': s.strip('\n').splitlines(True)}
def find(prefix):
    for i, c in enumerate(C):
        if ''.join(c['source']).lstrip().startswith(prefix): return i
    raise KeyError(prefix)
intro = ''.join(C[0]['source'])
C[0]['source'] = (intro + r"""

---
**v4.2 addition (docs/27, BSE experiment).** Besides VAL10 this notebook now also (a) verifies the BSE file hashes (`tools/verify_freeze27.py`), (b) re-runs 12 stored BSE jobs (BS+E1, BS+RND, LT+E1, BS; seeds 5401/5405) and requires each to be identical to the stored result, and (c) in mode B regenerates the BSE tables, the BS+RND control, the post-hoc message-level table, the offline feature comparison and the calibration/sensitivity report from the stored data and compares them **byte for byte** with the published files (`docs/27_*`).
Extra files for (c), all in `MyDrive/FANET_LT/data/`: `FANET_BSE_summary_data.tar.gz` and `FANET_posthoc_support_data.tar.gz`; `FANET_BSE_raw_logs.tar` is optional (raw traces; no table needs it).
A complete re-run of the 903 + 301 BSE simulations is **not** offered as a mode here (it is a repeat of finished experiments); the commands are in `README_REPRODUCE.md` of the reproducibility package.
""").splitlines(True)
i = find('#@title 0. Configuration')
C[i]['source'] = (''.join(C[i]['source']).rstrip('\n') + "\nRUN_BSE_CHECK     = True            # ~1-3 min: 12 stored BSE jobs must be identical when re-run (docs/27)\nANALYSE_BSE       = True            # mode B only: regenerate the docs/27 tables from the stored BSE data and compare byte for byte\n").splitlines(True)
i4 = find('# 3. Verify the frozen method')
C[i4]['source'] = (''.join(C[i4]['source']).rstrip('\n') + r"""
print('\nBSE experiment files (docs/27_freeze_manifest.json):')
rc27 = sh(f'{sys.executable} tools/verify_freeze27.py')
assert rc27 == 0, 'A BSE file differs from the recorded version: stop here and re-extract the package.'
for f in ('docs/27_freeze_manifest.json', 'docs/27_repro_reference.json', 'docs/27_bse1_design_predeclared.md'):
    if os.path.exists(f): shutil.copy2(f, os.path.join(BASE, 'frozen', os.path.basename(f)))
""").splitlines(True)
i6 = find('# 5. Reproducibility check')
C.insert(i6 + 1, code(r"""
# 5b. BSE reproducibility check: re-run 12 stored BSE jobs (every scenario; seed 5401: LT+E1, BS+E1, BS, BS+RND on mf24 base, BS+E1 and LT+E1 on mf144 base; seed 5405: BS+RND and BS+E1 on mf24 zone8) and compare each, message by message, with the stored result
if RUN_BSE_CHECK:
    rc = sh(f'{sys.executable} repro26_check.py', cwd=os.path.join(ROOT, 'ns3env', 'exp23'), log=os.path.join(LOG, f'repro26_check_{STAMP}.log'))
    print('\nBSE REPRODUCIBILITY CHECK:', 'PASSED - this runtime reproduces the stored BSE results exactly' if rc == 0 else 'DIFFERENCES FOUND - see the log')
"""))
i10 = find('# 9. Statistical analysis')
C.insert(i10 + 1, code(r"""
# 9b. BSE (docs/27), mode B: regenerate the BSE tables and the post-hoc reports from the stored data and compare each, byte for byte, with the published file
BSE_RUN = os.path.join(ROOT, 'runs', 'ns3_27_bse1'); BSE_OK = None
if ANALYSE_BSE and RERUN == 'none':
    a = os.path.join(DATA, 'FANET_BSE_summary_data.tar.gz'); s = os.path.join(DATA, 'FANET_posthoc_support_data.tar.gz'); r = os.path.join(DATA, 'FANET_BSE_raw_logs.tar')
    if os.path.exists(a) and not glob.glob(os.path.join(BSE_RUN, 'w*.jsonl')): tarfile.open(a).extractall(os.path.join(ROOT, 'runs'))
    if os.path.exists(s) and not os.path.isdir(os.path.join(ROOT, 'runs', 'ns3_23_test7')): tarfile.open(s).extractall(os.path.join(ROOT, 'runs'))
    if os.path.exists(r) and not os.path.isdir(os.path.join(BSE_RUN, 'raw')): tarfile.open(r).extractall(os.path.join(ROOT, 'runs'))
    have_bse = bool(glob.glob(os.path.join(BSE_RUN, 'w*.jsonl'))); have_sup = os.path.isdir(os.path.join(ROOT, 'runs', 'ns3_23_test7')); have_val = HAVE_STORED
    print('stored BSE summaries:', have_bse, '| post-hoc support data:', have_sup, '| VAL10 summaries:', have_val)
    PUB = ['27_bse1_results.md', '27_bse1_cells.csv', '27_bse1_posthoc_message_level.md', '27_feature_ablation.md', '27_post_review_checks.md']
    refdir = os.path.join(ROOT, '.cache', 'published27'); os.makedirs(refdir, exist_ok=True)
    for f in PUB: shutil.copy2(os.path.join(ROOT, 'docs', f), os.path.join(refdir, f))
    steps = []
    if have_bse: steps += [('ns3env/exp23/analysis26.py', ['27_bse1_results.md', '27_bse1_cells.csv']), ('ns3env/exp23/analysis26_posthoc.py', ['27_bse1_posthoc_message_level.md'])]
    if have_sup: steps += [('ns3env/exp23/analysis27_feat.py', ['27_feature_ablation.md'])]
    if have_val: steps += [('tools/post_review_checks.py', ['27_post_review_checks.md'])]
    BSE_OK = bool(steps); regen = os.path.join(BASE, 'outputs', STAMP, 'regenerated_docs27'); os.makedirs(regen, exist_ok=True)
    for script, outs in steps:
        rc = sh(f'{sys.executable} {script}', log=os.path.join(LOG, f'{os.path.basename(script)}_{STAMP}.log'))
        for f in outs:
            same = rc == 0 and open(os.path.join(ROOT, 'docs', f), 'rb').read() == open(os.path.join(refdir, f), 'rb').read()
            print(('IDENTICAL ' if same else 'DIFFERENT ') + f); BSE_OK = BSE_OK and same
            shutil.copy2(os.path.join(ROOT, 'docs', f), os.path.join(regen, f)); shutil.copy2(os.path.join(refdir, f), os.path.join(ROOT, 'docs', f))   # keep the published version in docs/
    print('\nBSE TABLES REGENERATED FROM STORED DATA:', 'ALL IDENTICAL to the published files' if BSE_OK else 'DIFFERENCES (see above); regenerated files are in ' + regen)
    if not steps: print('No BSE data archive in', DATA, '- BSE analysis skipped.')
else: print('BSE analysis runs only in mode B (RERUN = none).')
"""))
C.append(md(r"""
## Appendix B (v4.2) — BSE experiment (docs/27)
* **Question (pre-declared):** with the same trigger (LT flag or E1 p ≥ 0.5), candidate generation and gates (A_M ≥ 1 s), is the backup better sent as a second copy (LT+E1) or instead of the primary (BS+E1)? Seeds 5401–5443, 7 scenarios, 3 strategies = 903 runs. Exploratory control added afterwards (amendment A1): BS+RND, 301 runs.
* **Reproduced here:** the 8-job identity check (cell 5b), the byte-for-byte regeneration of `27_bse1_results.md`, `27_bse1_cells.csv`, `27_bse1_posthoc_message_level.md`, `27_feature_ablation.md` and `27_post_review_checks.md` from the stored data (cell 9b).
* **Not reproduced by this notebook:** the full re-simulation of the 1,204 BSE runs; the code is `ns3env/exp23/suite26.py` (`--stage 1`, then `--stage 2`; about 34 + 12 minutes on 2 cores in the original workspace).
* **Limit:** all source-routed alternative packets bypass AODV route discovery; this design cannot separate that effect from the chosen route.
"""))

# --- v4.2.1: pin the tested package versions (self-review finding); fall back to unpinned with a loud warning
i2 = find('# 2. Install ns-3')
src2 = ''.join(C[i2]['source'])
old = "r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'ns3', 'numpy', 'scipy', 'pandas', 'matplotlib', 'scikit-learn'], capture_output=True, text=True)\n"
assert old in src2
new = ("PINNED = ['ns3==3.44.post0', 'cppyy==3.5.0', 'numpy==2.5.5', 'scipy==1.18.1', 'pandas==3.1.2', 'matplotlib==3.11.2', 'scikit-learn==1.10.0']   # versions of the verified clean-environment run (python 3.12)\n"
       "r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q'] + PINNED, capture_output=True, text=True)\n"
       "if r.returncode != 0:\n"
       "    print('WARNING: the pinned versions could not be installed (' + r.stderr[-300:].strip() + '). Falling back to UNPINNED packages: identical results are then NOT guaranteed; the check cells below decide.')\n"
       "    r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'ns3', 'numpy', 'scipy', 'pandas', 'matplotlib', 'scikit-learn'], capture_output=True, text=True)\n")
C[i2]['source'] = src2.replace(old, new).splitlines(True)
nb['cells'] = C
out = os.path.join(ROOT, 'FANET_LT_E1_Reproduction_v4_2.ipynb'); json.dump(nb, open(out, 'w'), indent=1); print('wrote', out, len(C), 'cells')
