# Failure-Aware Alternative-Route Protection in Flying Ad Hoc Networks

*Failure-Aware Alternative-Route Protection in Flying Ad Hoc Networks: A Comparative Evaluation of Packet Duplication and Route Replacement*

Authors: Hala Hattan Filimban and Walla Al-Eidarous (CE6024, Umm Al-Qura University).

This repository holds the code, configuration, pre-declared designs, stored results and manuscript source of the study. The study asks how messages at risk of missing a 2 s deadline can be identified at the source of a flying ad hoc network (15 UAVs, stock AODV, IEEE 802.11b, ns-3.44), and whether an alternative route should be used for selective duplication (LT+E1) or for replacement of the primary route (BS+E1).

## Layout

| Path | Content |
|---|---|
| `paper/` | manuscript source (`main.tex`, `sn-bibliography.bib`, `Pics/`, `supplement/`), change log, and the response to feedback with the target venue |
| `fanet/`, `ns3env/`, `tools/`, `tests/`, `configs/` | code: the decision rules and E1, the ns-3.44 environment (`ns3env/fanet_ns3.py`, `ns3env/exp23/fanet_ns3.hpp`), experiment suites, analysis and verification scripts |
| `docs/` | pre-declared designs, freeze manifests (checksums of the files frozen before each confirmatory run), result tables, the frozen E1 model (`docs/23_cal23.json`), investigation reports |
| `runs/` | stored per-run results of the final evaluations (see `runs/README_RESULTS.md`) |
| `FANET_LT_E1_Reproduction_v4_3.ipynb` | Colab notebook that verifies the freeze and regenerates the published tables |
| `requirements-tested.txt` | package versions of the verified clean-environment run |

Earlier notebooks, logs and the `archive/` folder document the development history and are kept for provenance.

## The three final evaluations

| Name | Question | Seeds | Runs |
|---|---|---|---|
| VAL10 | Does E1-guided duplication (LT+E1) deliver more messages on time than the lifetime rule, random protection with the same number of copies, and primary-only routing? | 5301-5343 (43) | 2,408 |
| BSE | Does replacement (BS+E1) differ from duplication (LT+E1) under identical triggers and feasibility rules? | 5401-5443 (43) | 1,204 |
| SRC | How much of that difference is due to the forwarding mechanism (source-routed copy versus AODV primary)? | 5501-5520 (20) | 840 |

All three use seven scenarios (mf24 base, zone8, hm, hl1, nohello, mf96, mf144). The names are our own labels for these experiments, not standard benchmarks.

## Reproducing

Quick check on Google Colab: open `FANET_LT_E1_Reproduction_v4_3.ipynb` and run all cells. Local Linux (Python 3.12 or 3.13):

```bash
python -m venv .venv_fanet && . .venv_fanet/bin/activate
pip install -r requirements-tested.txt
python tools/verify_freeze.py && python tools/verify_freeze27.py && python tools/verify_freeze28.py
python ns3env/selftest.py
cd runs && for f in ns3_*/w*.jsonl.gz; do gunzip -k "$f"; done && cd ..      # stored per-run records
```

`docs/26_reproduction_guide.md` and the notebook list the remaining analysis commands and the expected messages. What was and was not verified is stated in the manuscript (Reproducibility section): the complete re-simulation of all runs was not repeated.

## Data availability

Per-run records are in `runs/`. The per-run network logs (about 1.1 GB) are provided as GitHub Release files (`FANET_raw_results_part1of5` to `part5of5`; extract all five into one folder).

## Status

Manuscript V4.4 (December 2026). No licence has been chosen yet; all rights remain with the authors until one is added.
