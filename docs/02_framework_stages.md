# Staged framework (supervisor item 4)

Each stage has a purpose, inputs, processes, outputs, dependencies and verification tests. A stage may only read the outputs of earlier stages. The Python module that implements it is named in brackets. Status is tracked in `tracker/progress_tracker.csv`.

## Overview

S0 Provenance and setup -> S1 Scenario generation -> S2 Information exchange -> S3 Route computation -> S4 Prediction -> S5 Backup candidates and selection -> S6 Protection decision (six strategies) -> S7 Delivery simulation -> S8 Metrics -> S9 Verification and reporting. S7 is the only stage that decides what actually happens to a packet. S3 to S6 see only what S2 delivers. The figure `figures/framework_overview.png` shows this; stage figures are in `figures/stage_*.png`.

## Stages

### S0 Provenance and setup [`config.py`, `runlog.py`]
- Purpose: make every number traceable to a configuration, seed, script and raw data.
- Inputs: scenario definition (LIT-REF or STRESS), seed, strategy list.
- Processes: write `config.json`, git-style hash of the scripts, seed streams (1 mobility, 2 traffic, 3 MAC backoff, 4 background traffic, 5 information exchange).
- Outputs: run folder with manifest, config, raw logs, CSV.
- Depends on: nothing.
- Tests: V-S0-1 same config and seed give byte-identical outputs; V-S0-2 manifest lists every file written.

### S1 Scenario generation [`mobility.py`]
- S1.1 Mobility: 3D Gauss-Markov trace and velocities. Tests: V-S1-1 bounds, V-S1-2 speed range, V-S1-3 velocity matches position change, V-S1-4 extended trace prefix equals the short trace.
- S1.2 Foreground traffic: periodic messages with source, destination, generation time, deadline. Tests: V-S1-5 message count, V-S1-6 same list for every strategy.
- S1.3 Background traffic (STRESS only): replication-based and rate-based extra packets, generated before the run and identical for every strategy. Tests: V-S1-7 identical across strategies, V-S1-8 offered load equals the declared level.
- S1.4 Export: trace, velocities, messages, background list, backoff table to files for MATLAB. Test: V-S1-9 re-import reproduces the arrays exactly.
- Depends on: S0.

### S2 Information exchange [`info.py`, planned]
- Purpose: decide what each UAV knows and how old it is, from an explicit mechanism and not from a manual age.
- Models: A oracle, B Hello beacons (QTAR style, interval = tau x shortest link duration, tau 0.5), C route-request collection (JarmRout style, velocity added as [IMPL]). Fixed-age view is a diagnostic only.
- Inputs: S1 trace, channel state from S7 for beacon loss (B).
- Outputs: per-UAV neighbour table with position, velocity, age.
- Tests: V-S2-1 oracle gives age 0; V-S2-2 beacon ages never exceed the expiry rule; V-S2-3 control packets are counted as channel use; V-S2-4 fixed-age view reproduces the T0 diagnostic.
- Depends on: S1, S7 (control traffic shares the channel).

### S3 Route computation [`graph.py`]
- S3.1 Believed graph from S2. S3.2 Minimum-hop primary route (tie-break: BFS, ascending node index). S3.3 No-primary handling: fail immediately (current), rediscover, wait within the remaining deadline, alternative route, shortest-route priority.
- Tests: V-S3-1 hand-built graphs; V-S3-2 route validity on the believed graph; V-S3-3 each no-primary policy on a case built by hand.
- Depends on: S2.

### S4 Prediction [`predict.py`]
- S4.1 Link lifetime from constant relative motion. S4.2 Per-hop timing (link i must survive until the cumulative end of hop i; queue waiting added from the backlog in a later step). S4.3 Route feasibility.
- Tests: V-S4-1 analytic against brute force (max error 0.001 s, passed); V-S4-2 special cases (out of range, no relative motion); V-S4-3 per-hop rule against whole-route rule (T0 diagnostic, passed).
- Depends on: S2, S3.

### S5 Backup candidates and selection [`graph.py`, `select.py` planned]
- S5.1 Candidate pool by repeated shortest paths with suppression ([IMPL] pattern). S5.2 Deadline gate. S5.3 Ranking by predicted lifetime and threshold theta_M; spatial separation for the separation strategy ([IMPL] for direct routes).
- Tests: V-S5-1 candidates distinct from primary and each other; V-S5-2 pool not required to be node-disjoint; V-S5-3 selection reproducible.
- Depends on: S3, S4.

### S6 Protection decision [`strategies.py`, planned]
- Six strategies on identical inputs: primary only; current lifetime rule; always copy; no shared relays; spatial separation; better single route. A budget-matched variant caps extra transmissions equally. At most one extra copy.
- Tests: V-S6-1 identical primary, candidates, observations and deadline for all strategies; V-S6-2 only always-copy ignores the risk trigger; V-S6-3 decision log complete for every message.
- Depends on: S4, S5.

### S7 Delivery simulation [`netsim.py`]
- Per-node FIFO queues, stop-and-wait, carrier sense, backoff, retries; true motion decides every hop. Planned additions: collision model (switchable), queue-length and channel-utilization logging.
- Tests: T1 to T18 (passed in Python); planned T19 and later for collisions and logging.
- Depends on: S1 (and S6 for the jobs it is given).

### S8 Metrics [`metrics.py`, planned]
- Timely delivery ratio; four-way backup outcome; median and 95th-percentile delay; deadline-miss share; data and control transmissions with retries; queue wait; channel busy time and utilization; collisions; route-search time; prediction-error rates inside predicted groups; unnecessary copies (backup sent, primary on time).
- Tests: V-S8-1 each message counted once; V-S8-2 hand-built outcomes reproduce the metrics.

### S9 Verification and reporting [`tests/`, `runlog.py`]
- Regression against T0 after every significant change, seed policy checks, confidence intervals over 30 final seeds, investigation reports with traceability (configuration, seed, script, raw data, calculation, evidence).
