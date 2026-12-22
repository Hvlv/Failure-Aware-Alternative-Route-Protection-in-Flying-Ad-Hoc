# Simulation research questions (supervisor item 6)

Defined before the experiments. Each experiment sheet gives the question, independent variables, controlled variables, metrics, conditions and the evidence needed to answer it. A scenario is either **LIT-REF** (parameters from the cited protocol papers, kept as the reference) or **STRESS** (designed by us, not restricted to literature traffic). Every table and figure states which. All six strategies see identical external conditions in every run.

## Congestion design

Two load axes are varied separately and then together.
- Axis A, original traffic rate: the interval between foreground messages is shortened (LIT-REF: 2 s per message; JarmRout 1 to 3 packets per second per flow; QTAR 2 Mbps).
- Axis B, replication-based background traffic: each foreground message additionally spawns r background copies injected into the network on other routes, at replication level r = 0, 1, 2, 4, 8 (planned grid). The background copies are generated before the run, are identical for all strategies, and are not decisions of any strategy.
- Levels low, moderate, high and extreme are defined from measurement, not guessed: low is the LIT-REF load; moderate is where queue length first grows; high is where deadline misses of primary-only exceed a declared share; extreme is beyond the saturation point where delivery falls. The thresholds are declared from the calibration sweep (seeds 1 to 10) before any final run.
- Saturation point: the offered load at which mean channel utilization stops rising with load or queues grow without bound within the run, found from the sweep and reported with its confidence interval.

## Sheets

**RQ1 Information model.** How do the information model (oracle, Hello beacons, route-request collection) and the resulting information age change primary-route failure and wasted second copies? IV: model, Hello interval factor tau, speed. Controlled: LIT-REF traffic, deadline, strategies. Metrics: primary failure share, unnecessary copies per 100 messages, missed failures, control transmissions. Evidence: per-message log of the age used, the route, the true outcome.

**RQ2 Strategies at the reference load.** At LIT-REF load, what do the six strategies gain and what do they cost? IV: strategy. Controlled: mobility, traffic, primary, candidates, observations, deadline. Metrics: timely delivery, four-way backup outcome, delay percentiles, transmissions. Evidence: 30 final seeds, 95% intervals, paired differences.

**RQ3 Original traffic rate.** How does raising the foreground rate alone change each strategy, and where does the network saturate? IV: message interval (axis A), strategy. Controlled: r = 0, mobility. Metrics: utilization, queue length, retransmissions, collisions, delay, deadline misses, delivery. Evidence: utilization-versus-load curves per strategy.

**RQ4 Replication level.** How does background replication change the same metrics, separate from the rate effect? IV: r (axis B), strategy. Controlled: foreground rate at the LIT-REF value.

**RQ5 Rate and replication together.** Do the two axes interact? IV: full grid of A and B. Evidence: interaction term and whether the saturation point shifts.

**RQ6 No primary route.** What do rediscovery, waiting within the remaining deadline, an alternative route and shortest-route priority gain over immediate failure, and at what cost? IV: policy. Metrics: recovered deliveries, extra delay, route-search time, control transmissions.

**RQ7 Prediction error and resource cost.** How often is a backup sent although the primary arrived on time, and how does this depend on the predictor's under-estimation? IV: information model, speed. Metrics: unnecessary copies, signed prediction error inside predicted groups.

**RQ8 Speed, density, deadline.** When do the gains disappear? IV: speed, number of UAVs, deadline (predeclared grids). Metrics: as RQ2, with the crossover condition stated.

**RQ9 Equal extra-transmission budget.** Do the strategies still differ when each may use the same number of extra hop transmissions? IV: budget, strategy.

**RQ10 Collision model.** How sensitive are the conclusions to the collision model? IV: collision model off or on. Metrics: as RQ3. Evidence: same scenarios under both.

## Rules for every experiment
- Calibration seeds 1 to 10; regression seeds 9001 and up; final seeds are 30 new ones, untouched until the design is frozen.
- No parameter is tuned to favour the proposed method; grids are declared before final runs and are identical for all strategies.
- Unverified explanations of a result get a controlled side experiment; assumptions are not reported as facts.
