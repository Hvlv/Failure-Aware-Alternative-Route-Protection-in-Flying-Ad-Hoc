"""Derive FANET_LT_E1_Reproduction_v4_3.ipynb from the v4.2 notebook (FANET_LT_E1_Reproduction_v4_2.ipynb, unchanged) by ADDING the cells for the source-routing control (SRC, docs/28).
No existing cell is edited except the configuration cell (two new switches), the introduction (a v4.3 paragraph) and the freeze-verification cell (one added call).  Run: python tools/make_repro_notebook_v43.py"""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
nb = json.load(open(os.path.join(ROOT, 'FANET_LT_E1_Reproduction_v4_2.ipynb')))
C = nb['cells']
def code(s): return {'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': s.strip('\n').splitlines(True)}
def md(s): return {'cell_type': 'markdown', 'metadata': {}, 'source': s.strip('\n').splitlines(True)}
def find(prefix):
    for i, c in enumerate(C):
        if ''.join(c['source']).lstrip().startswith(prefix): return i
    raise KeyError(prefix)
C[0]['source'] = (''.join(C[0]['source']) + r"""

---
**v4.3 addition (docs/28, source-routing control SRC).** This notebook now also (a) verifies the SRC file hashes (`tools/verify_freeze28.py`), (b) re-runs 12 stored SRC jobs (`ns3env/exp23/repro28_check.py`; every scenario and every new arm) and requires each to be identical to the stored result, and (c) in mode B regenerates `docs/28_srctrl_results.md` and `docs/28_srctrl_cells.csv` from the stored SRC summaries and compares them byte for byte with the published files.
Extra file for (c), in `MyDrive/FANET_LT/data/`: `FANET_SRC_summary_data.tar.gz` (the `w*.jsonl` summaries of `runs/ns3_28_srctrl`; the raw traces are not needed by any table). A complete re-run of the 840 SRC simulations is not offered as a mode (about 35 minutes on 2 cores; commands in `README_REPRODUCE.md`).
""").splitlines(True)
i = find('#@title 0. Configuration')
C[i]['source'] = (''.join(C[i]['source']).rstrip('\n') + "\nRUN_SRC_CHECK     = True            # ~2-4 min: 12 stored SRC jobs must be identical when re-run (docs/28)\nANALYSE_SRC       = True            # mode B only: regenerate the docs/28 tables from the stored SRC summaries\n").splitlines(True)
i4 = find('# 3. Verify the frozen method')
C[i4]['source'] = (''.join(C[i4]['source']).rstrip('\n') + r"""
print('\nSRC control files (docs/28_freeze_manifest.json, docs/28_analysis_hash.json):')
rc28 = sh(f'{sys.executable} tools/verify_freeze28.py')
assert rc28 == 0, 'An SRC file differs from the recorded version: stop here and re-extract the package.'
""").splitlines(True)
i5 = find('# 5b. BSE reproducibility check')
C.insert(i5 + 1, code(r"""
# 5c. SRC reproducibility check: re-run 12 stored SRC jobs (all six arms on seed 5501 mf24 base; further jobs cover zone8, hm, hl1, nohello, mf96 and mf144) and compare each, message by message, with the stored result
if RUN_SRC_CHECK:
    rc = sh(f'{sys.executable} repro28_check.py', cwd=os.path.join(ROOT, 'ns3env', 'exp23'), log=os.path.join(LOG, f'repro28_check_{STAMP}.log'))
    print('\nSRC REPRODUCIBILITY CHECK:', 'PASSED - this runtime reproduces the stored SRC results exactly' if rc == 0 else 'DIFFERENCES FOUND - see the log')
"""))
i9 = find('# 9b. BSE')
C.insert(i9 + 1, code(r"""
# 9c. SRC (docs/28), mode B: regenerate the SRC tables from the stored summaries and compare each, byte for byte, with the published file
SRC_RUN = os.path.join(ROOT, 'runs', 'ns3_28_srctrl'); SRC_OK = None
if ANALYSE_SRC and RERUN == 'none':
    a = os.path.join(DATA, 'FANET_SRC_summary_data.tar.gz')
    if os.path.exists(a) and not glob.glob(os.path.join(SRC_RUN, 'w*.jsonl')): tarfile.open(a).extractall(os.path.join(ROOT, 'runs'))
    if glob.glob(os.path.join(SRC_RUN, 'w*.jsonl')):
        PUB = ['28_srctrl_results.md', '28_srctrl_cells.csv']; refdir = os.path.join(ROOT, '.cache', 'published28'); os.makedirs(refdir, exist_ok=True)
        for f in PUB: shutil.copy2(os.path.join(ROOT, 'docs', f), os.path.join(refdir, f))
        rc = sh(f'{sys.executable} ns3env/exp23/analysis28.py', log=os.path.join(LOG, f'analysis28_{STAMP}.log')); SRC_OK = (rc == 0)
        regen = os.path.join(BASE, 'outputs', STAMP, 'regenerated_docs28'); os.makedirs(regen, exist_ok=True)
        for f in PUB:
            same = rc == 0 and open(os.path.join(ROOT, 'docs', f), 'rb').read() == open(os.path.join(refdir, f), 'rb').read()
            print(('IDENTICAL ' if same else 'DIFFERENT ') + f); SRC_OK = SRC_OK and same
            shutil.copy2(os.path.join(ROOT, 'docs', f), os.path.join(regen, f)); shutil.copy2(os.path.join(refdir, f), os.path.join(ROOT, 'docs', f))
        print('\nSRC TABLES REGENERATED FROM STORED DATA:', 'ALL IDENTICAL to the published files' if SRC_OK else 'DIFFERENCES (see above)')
    else: print('No SRC summary archive in', DATA, '- SRC analysis skipped.')
else: print('SRC analysis runs only in mode B (RERUN = none).')
"""))
C.append(md(r"""
## Appendix C (v4.3) — source-routing control SRC (docs/28)
* **Question (pre-declared before the first run):** how much of the replacement advantage seen in BSE comes from the forwarding mechanism (explicit source route versus AODV) and how much from the strategy (replace versus duplicate)? Six arms (PO, SR-PO, LT+E1, BS+E1, LT+E1/SR, BS+E1/SR), seeds 5501–5520, 7 scenarios = 840 runs. Primary contrast: LT+E1/SR − BS+E1/SR.
* **Reproduced here:** the 12-job identity check (cell 5c) and the byte-for-byte regeneration of `28_srctrl_results.md` and `28_srctrl_cells.csv` (cell 9c).
* **Not reproduced by this notebook:** the full re-simulation of the 840 SRC runs (`ns3env/exp23/suite28.py`, about 35 minutes on 2 cores).
* **Limit:** N = 20 seeds (control-sized: effects below about 1 point are not resolved); source routes are not repaired en route.
"""))
nb['cells'] = C
out = os.path.join(ROOT, 'FANET_LT_E1_Reproduction_v4_3.ipynb'); json.dump(nb, open(out, 'w'), indent=1); print('wrote', out, len(C), 'cells')
