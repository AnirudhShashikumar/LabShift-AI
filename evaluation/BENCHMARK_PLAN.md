# PS09 benchmark and validation plan

## Mission 07 release evidence

Mission 07 preserves both public forecast reports and the guarded-rule and CP-SAT results. The console shows the original observed-data holdouts, the synthetic equal-energy and equal-peak case, and the separate illustrative demand sensitivity. The strongest guarded rule ties 9.365 kWh and 7.260 kW in the principal case. The sensitivity improves 9.05 to 8.85 kW at equal 9.49 kWh in the stated modeled conditions. The release regression includes isolated-session tests and optional clip inference. The campus environment uses simulated data. [Mission 07 regression artifact](../evidence/release_tests_mission07.json) · [Optimization evidence](../evidence/optimization_mission06.json) · [Release report](../MISSION_07_RELEASE_REPORT.md)

## Mission 06 evaluation

| Evidence | Protocol and outcome |
| --- | --- |
| Public meter review | The original August artifact stays reproducible. The later 1 September to 26 October holdout uses the same three public educational meters and 4,032 hourly targets per method. Candidates use observed lags at each direct 24-hour origin. Fit windows, fixed ensembles and validation-based meter selection precede holdout scoring. [Results and provenance](../evidence/forecast_review.json) |
| Coordinated demand | Four controllable groups, ten quarter-hour slots, reservation and workload deadlines, operating periods and one simultaneous startup. Compare fixed, guarded timetable, guarded occupancy, greedy validated block search and two-stage CP-SAT. Fixed, greedy and CP-SAT produce 16.500, 9.365 and 9.365 modeled kWh. Use matched simulated background for demand scoring. [Comparison](../evidence/optimization_mission06.json) |
| Forecast use | The main forecast removal preserves the computed schedule. A six-amplitude synthetic sensitivity sweep checks an alternative common readiness window. At 2.4 kW additional forecast background, demand-aware scheduling lowers peak from 9.05 to 8.85 kW with both schedules using 9.49 kWh. All points remain visible. [Ablation and sensitivity](../evidence/optimization_mission06.json) |
| Regression | Local pytest evidence includes the optional OpenCV clip and the concurrent booking/approval guard. Field operations, benefit and external service recovery require destination and campus evidence. [Executed tests](../evidence/release_tests_mission06.json) |

## Executed evidence · Mission 05

| Lane | Reproduction | Result and limit |
| --- | --- | --- |
| Public external forecasting | `./run_labshift.sh -m labshift.forecast_bench --csv /path/to/Bear_clean_2016.csv --output evidence/forecast_benchmark.json` | 1,008 held-out hourly predictions per model across three educational meters. Seasonal naive MAE/RMSE 3.865/7.557 kWh. LightGBM 4.564/7.968 kWh. The difference is specific to these external series and held-out windows. |
| Synthetic policy benchmark | `./run_labshift.sh -m labshift.bench` | 40 comparisons across ten scenarios and four policies. Fixed, guarded timetable, guarded occupancy and CP-SAT use the same data and validation. The canonical result is 3.6 → 1.6 kWh. The coordinated result is 6.0 → 3.025 kWh. Optimizer and guarded rules tie in those two fixtures. The test harness includes deliberate violations and records their rejection. |
| Cross-module replay and latency | `./run_labshift.sh -m labshift.mission05_bench --repeat 5` | Ten cases pass across five repetitions using local in-process HTTP and SQLite WAL on Apple silicon. Cancellation p95 43.25 ms, stale approval p95 2.55 ms, two-lab solve p95 16.47 ms. Reset p95 633.86 ms includes first-use initialization. These sample sizes describe this run. |
| Facility impact | Authorized calibrated pilot to be designed with campus facilities. | Opportunities are modeled from power, mode and interval duration. Readback uses simulated intervals. No measured field intervention, staff study or monetary savings are claimed. |

[External dataset and metrics](../evidence/forecast_benchmark.json) · [Simulated policies](../evidence/policy_benchmark.json) · [Timed operations](../evidence/operational_benchmark.json)

## Original evaluation design

Targets below describe the original plan. Use the executed evidence above for measured results.

Record each outcome, including failures and holds.

| Hypothesis | Dataset, comparator and truth | Target and acceptance | Caveat |
| --- | --- | --- | --- |
| Forecast adds value | Real external meter lane, rolling origins, same historical cutoff for seasonal naive, median and linear/degree-term baseline. Native meter target. | Report MAE, RMSE, WAPE when denominator nonzero and pinball loss. Target ≥10% MAE improvement over strongest simple baseline and empirical 75–90% coverage for nominal 80% interval. If accuracy or coverage worsens, ship clearly labeled baseline. | External data supports only forecast accuracy in its own domain. |
| Waste evidence catches avoidable intervals | Time-separated paired simulation with blinded ground-truth event labels, plus approved manual labels where available. Threshold on after-hours use and timetable-only rule comparators. | Target precision ≥0.85 and recall ≥0.70 on eligible labeled episodes. Warn ≥30 min ahead on median detected case. Report false positives and abstention denominator. | Simulated truth is conditional. Human review and device mapping needed for measured data. |
| Optimization helps beyond schedule rules | Compare fixed policy, timetable-only, occupancy threshold, and the same planner with seasonal forecasts on identical scenarios, policy floors, horizon and data. | Zero hard violations across all runs. Positive paired kWh reduction on eligible wastage episodes. Report median delta and bootstrap uncertainty by day/episode, instance IDs, plan gap, hold rate and p95 runtime. | Include an efficient no-waste baseline and cases where solver makes no change. |
| Service is preserved in replay | Independent service checker and latent occupancy plus maintenance/override records. Replay unexpected entry, exam, handoff, stale sources and infeasible requests. | Zero occupied-room shutdown, loss of essential service, readiness failure and timetabled session disruption in declared cases. Report holds and false negative opportunity rate. | A simulated pass is not evidence of perceived comfort or field safety. |
| Product usable and responsive | Two facility-role reviewers attempt standard review/hold tasks, review logs on a documented reference laptop. | Target two of two completing within 90 sec unaided, p95 view load <1 sec with cached runs and solve ≤5 sec for 10 groups × 96 slots in demo mode. Publish device/config and timings. | Small usability sample. No production-scale SLA claim. |
| Business case can be verified | Agreed submeter and an adjusted baseline, read-only shadow and supervised pilot if authorized in the future. | Report estimated and measured energy, identified influences, operator effort, illustrative economics and any unresolved counterfactual conflict. | Month/season and tariff uncertainty matter. No payback commitment. |

## Protocol

1. Freeze dataset versions, license, scenarios, physical coefficients, split windows, reference profiles and metrics. Preserve a git revision or artifact digest after implementation is authorized. Bind each run to tenant, model, config, seeds, issue-time cutoff and reference policy.
2. Hold out final 2–4 weeks or use season/site holdout where valid. Tune on earlier periods only. Flag meter gaps and exclude only by prespecified rules. For a real forecast benchmark with no as-of weather archive, compare without weather or use a declared lagged forecast. For simulation use separate realized weather and a surrogate issued earlier.
3. Fairness means the same exogenous scenario and permitted action set. Forecast variants see the same issue-time facts except the deliberate ablation. Historical truth is kept from model training features and solver. Comparison policies stay subject to the same hard protection floors.
4. Run cases for late cancellation, unexpected occupancy, dropout, heat/humidity, equipment drift, events, exams, holidays, overlapping actions, override during approval, minimum timing and infeasibility. Keep scenario-level results as well as aggregate counts.
5. Ablate weather, timetable, occupancy and asset signals separately. Then compare default policy, strong rules, forecast with rules and forecast with optimizer. Track the number of decisions reversed and why. Test explanations in blinded task review if time permits. The twin is outside the core ablation.
6. Stress runtime at one building, then ten independent buildings. Report where cross-site optimization or meter mapping breaks the assumption. Avoid extrapolating the timing result without a scale test. [Data strategy](../docs/DATA_STRATEGY.md) · [Optimization cases](../docs/OPTIMIZATION_DESIGN.md)
