# Stored results of the three final evaluations

| Folder | Evaluation | Seeds | Scenarios | Runs |
|---|---|---|---|---|
| `ns3_25_val10/` | VAL10: confirmatory validation of LT+E1 | 5301-5343 (43) | 7 | 2,408 |
| `ns3_27_bse1/` | BSE: duplication (LT+E1) versus replacement (BS+E1) | 5401-5443 (43) | 7 | 1,204 |
| `ns3_28_srctrl/` | SRC: source-routing control, six arms | 5501-5520 (20) | 7 | 840 |

## Per-run records (in this repository)

`w*.jsonl.gz` hold one line per run, compressed because GitHub rejects files above 100 MB. The analysis scripts read the uncompressed names, so decompress first:

```bash
cd runs && for f in ns3_*/w*.jsonl.gz; do gunzip -k "$f"; done
```

Each line has `summary` (seed, strategy, scenario tag, message count, copies, replacements, airtime and transmission counts by traffic class, AODV and MAC counters, timely share at 1, 2 and 3 s, delay median and 95th percentile) and `rows` (one record per message: generation time, source, trigger flags, E1 score `pmiss`, primary and extra arrival times, first arrival, `timely_2s`). `SHA256SUMS_per_run_records.txt` lists checksums.

## Network logs (GitHub Release, about 1.1 GB)

The per-run network logs (`raw/<scenario>_s<seed>_<strategy>.log.gz` and `.mp.gz`) are too large for the repository and are published as release files named `FANET_raw_results_part1of5 ... part5of5`. Extract all five into one folder; the archive contains its own README (file formats, strategy-name glossary) and `SHA256SUMS.txt`. In the archive, `:` and `@` in strategy names are replaced by `_` and `_at_`.

The files are the stored outputs of the runs reported in the paper, as produced. The complete re-simulation of these runs has not been repeated.

## Development-phase records used by the paper

`ns3_23_fit5/` (E1 training, seeds 5171-5176), `ns3_23_fit5b/` and `ns3_23_test7/` (offline feature comparison, TEST7 seeds 5181-5200) hold the per-run records (compressed `w*.jsonl.gz`) that the post-hoc analyses of the paper read. Their network logs are not included. Other development and diagnostic runs are not part of this repository.
