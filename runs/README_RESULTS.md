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

## Network logs (about 1.1 GB, in this repository)

The per-run network logs are in `network_logs/` inside each evaluation folder: `ns3_25_val10/network_logs/` (VAL10, 2,408 runs), `ns3_27_bse1/network_logs/` (BSE, 1,204 runs) and `ns3_28_srctrl/network_logs/` (SRC, 840 runs). Each run has two gzip files, `<scenario>_s<seed>_<strategy>.log.gz` and `.mp.gz` (8,904 files in total). The `.log` file holds node positions (`POS`) and the packet event trace (`GEN`, `IPTX`, `TX`, `RX`, `ACKED`, `IPDELIVER`, `RAWDELIVER`, `MACDROP`, `L3DROP`). The `.mp` file holds per-node state samples (`NS`) and per-packet MAC service records (`MP`: node, traffic class, message, copy, enqueue, head-of-line, first-transmission and completion times, outcome, number of transmissions, receiving node). Column definitions follow the C++ helper `ns3env/fanet_ns3.hpp`.

In file names, `:` and `@` in strategy names were replaced so that the repository can be checked out on Windows (`:` became `_`, `@` became `_at_`). The `strategy` field inside the per-run records keeps the original names. `SHA256SUMS_network_logs.txt` lists a checksum for every network-log file (`sha256sum -c runs/SHA256SUMS_network_logs.txt` from the repository root).

## Strategy names

| Name in files | Name in the paper | Meaning |
|---|---|---|
| `primary_only` | PO | stock AODV, no protection |
| `lifetime_rule` | LT | one copy when the primary survival test fails |
| `always_copy` | AC | the LT copy whenever an eligible backup exists |
| `no_shared_relays` | NSR | node-disjoint backup, earliest predicted arrival |
| `spatial_sep` | SS | node-disjoint backup, maximum spatial separation |
| `better_single` | BS | replace the primary with the LT-ranked path, no extra copy |
| `lt23:E1@0.5` | LT+E1 | LT trigger or E1 risk >= 0.5; original plus one copy |
| `lt23:BSE1@0.5` | BS+E1 | same trigger and ranking; replacement, no extra copy |
| `lt23:RND@x` | RND | LT trigger or budget-matched random admission (x = matched admission probability) |
| `lt23:BSRND@x` | BS+RND | random replacement, exploratory |
| `lt23:SRPO@0.5` | SR-PO | every primary source-routed (SRC control) |
| `lt23:SRE1@0.5` | LT+E1/SR | LT+E1 with source-routed primary (SRC) |
| `lt23:SRBSE1@0.5` | BS+E1/SR | BS+E1 with source-routed primary (SRC) |

The files are the stored outputs of the runs reported in the paper, as produced. The complete re-simulation of these runs has not been repeated.

## Development-phase records used by the paper

`ns3_23_fit5/` (E1 training, seeds 5171-5176), `ns3_23_fit5b/` and `ns3_23_test7/` (offline feature comparison, TEST7 seeds 5181-5200) hold the per-run records (compressed `w*.jsonl.gz`) that the post-hoc analyses of the paper read. Their network logs are not included. Other development and diagnostic runs are not part of this repository.
