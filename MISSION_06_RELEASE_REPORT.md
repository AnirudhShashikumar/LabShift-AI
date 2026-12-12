# LabShift Energy Mission 06 release report

**BlackSwan · Code Red ’26 · Unisys PS09 · 12 December 2026 IST**

LabShift detects when timetable and occupancy changes create a safe opportunity to reduce equipment load, then withdraws outdated advice when teaching needs change. The release adds evidence-based forecasting, coordinated demand scheduling, a clearer campus console and local Linux verification. Campus replay, power ratings and meter outcomes remain simulated. The six-slide submission example still follows the 3.6 → 1.6 kWh path and replacement Hold. [Official challenge traceability](context/PROBLEM_STATEMENT.md) · [MARTIAN feature parity](MARTIAN_FEATURE_PARITY.md)

## Forecasting and decision logic

The public benchmarks score 24-hour forecasts on hourly observed educational meters. The original August results reproduce byte-for-byte. Direct LightGBM had 4.564 kWh MAE against 3.865 for weekly naive, and lost on all three meters. Darrell accounted for about 70% of the pooled gap. Weekly lag captures repeated operating hours directly, while these public meter inputs lack calendar changes, indoor occupancy and weather. These results are consistent with the regularity visible in the meter traces and do not establish a universal best method.

Mission 06 froze May–July fitting, July–August validation, and 1 September–26 October evaluation on the same three meters. Each result covers 4,032 hourly targets. Chronological midnight origins use completed intervals. Residual LightGBM and two fixed blends were compared at those same origins. Selection happens once per meter on the earlier validation period.

| Method | Holdout MAE, kWh | Holdout RMSE, kWh |
| --- | ---: | ---: |
| Weekly seasonal naive | 2.818 | 6.343 |
| Four-week seasonal median | **2.238** | 5.488 |
| Direct LightGBM | 3.392 | 6.262 |
| Residual LightGBM | 3.323 | 5.961 |
| Weekly–residual mean | 2.744 | **5.253** |
| Validation-selected per meter | 2.318 | 5.561 |

Validation-based selection reduced MAE by 17.7% relative to weekly naive on this holdout. The best pooled MAE and RMSE belong to different methods. The console runs its own 96 quarter-hour forecasts with a simulated meter per room. The selected method, validation MAE and later calibration coverage are visible. In the signature replay Lab A selected the seasonal median and Lab B selected the weekly–median mean. Nominal 80% ranges covered 79.9% of the subsequent simulated calibration samples in both rooms. This is in-period calibration, and field coverage remains unmeasured. [Original benchmark](evidence/forecast_benchmark.json) · [Later holdout and protocol](evidence/forecast_review.json)

## Scheduling and ablation

Coordinated demand models four controllable groups across two labs over ten quarter-hour slots. It includes a protected warm-up, classroom preparation and minimum operating periods. At most one group can start per slot. CP-SAT first minimizes modeled electrical energy. Given that optimum, it minimizes peak 15-minute average demand and then reduces mode changes. The demand estimate adds available forecast background once per room and includes intervalized startup energy. The independent validator checks service and circuit feasibility separately from the objective.

| Policy | Modeled kWh | Energy saved, kWh | Simulated peak, kW | Failed service / constraint checks |
| --- | ---: | ---: | ---: | ---: |
| Fixed current plan | 16.500 | 0.000 | 7.302 | 0 / 0 |
| Guarded timetable | 13.310 | 3.190 | 7.869 | 0 / 0 |
| Guarded occupancy | 11.210 | 5.290 | 7.260 | 0 / 0 |
| Guarded block search | 9.365 | 7.135 | 7.260 | 0 / 0 |
| CP-SAT | 9.365 | 7.135 | 7.260 | 0 / 0 |

Guarded block search tries every single contiguous standby block and keeps the best validated edit until it cannot improve. This strongest comparator ties CP-SAT in energy and peak. CP-SAT certified both objective stages in the tracked execution. Local runtimes in that run were about 5 ms for CP-SAT and 21 ms for guarded block search, with smaller local times for the simpler rules. These are fixture timings from one machine. The preserved earlier cases also contain guarded-rule ties.

Current forecast demand ranks eligible room opportunities. In Coordinated demand, subtracting the forecast's reference equipment leaves background for the peak objective. The primary ablation strips background from the objective and scores both resulting plans on the same full demand profile. It found the same schedule, 9.365 kWh and 7.260 kW. The separate sensitivity uses a common 16:00 readiness deadline and six simulated noncontrolled-demand pulses. At 2.4 kW of extra 15:45 demand, using the forecast changes startup order and models 8.85 kW peak versus 9.05 kW for the equipment-only result. Both validated plans use 9.49 kWh. [Five policies, runtimes and full sensitivity](evidence/optimization_mission06.json)

## Product and verification

- **Operator workflow.** The Command Center surfaces advice, source health, preparation and forecast demand. The Digital Twin shows room evidence, bookings, equipment and advisory status. Campus Operations and Live Monitoring update the backend snapshot. Impact & Evidence shows the actual benchmark artifacts with scope, limitations and test counts.
- **Cross-module decision.** Cancelling Lab A’s 14:00 class produces the 2.0 kWh modeled opportunity. Approval requires fresh vacancy at the standby start. An approved 14:00 replacement lab allocation supersedes that advice. Decision Center shows Hold and the invalidated record. Past approvals return HTTP 409.
- **Regression.** 74 passed with OpenCV. A standard runtime skips the optional clip test. Tests cover malformed plans, occupied and stale rooms, protection, conflicting bookings, duplicate and out-of-order observations, concurrent approval and rebooking, restart, reset, decoder failure and retry, timeout, infeasibility and invalid requests. The suite emits a TestClient dependency deprecation warning. [Executed suite](evidence/release_tests_mission06.json)
- **Browser.** Chrome exercised all nine routes at 390 and 1366 px. End-to-end verification covered cancellation, approval, replacement allocation, Hold, stale approval, and the integrated evidence screens. The screens were checked for document and panel overflow, exceptions, and unexpected transport failures.
- **Vision.** Optional OpenCV decoded a generated recording. Uncalibrated frames reporting zero people remain Unknown. An aggregate positive observation protects affected lab equipment. Live cameras and field detector accuracy remain unverified. Physical equipment is operated outside LabShift.
- **Linux.** Verified an ARM64 Debian 13 guest using the pinned Python 3.12 image filesystem and native LightGBM/OR-Tools wheels. Liveness, readiness, forecast, solver, signature workflow, isolated reset and persisted history after server restart passed. Clean wheel installation also passed for Linux x86-64. A local proxy smoke covered allowed origins, HTTPS forwarding and operator authorization. Readiness took about 1.05–1.15 seconds and one post-smoke process sample used about 213 MiB RSS. The remaining deployment gates are an actual Docker-engine build and the authorized HTTPS destination. [Deployment and reproduction](docs/DEPLOYMENT.md)

## Impact and adoption

A single 2.0 kWh modeled opportunity corresponds to ₹16 gross electricity value at the illustrative ₹8/kWh tariff and 1.4 kg CO₂e using the illustrative factor of 0.70 kg CO₂e/kWh. Both apply to the eligible group and the matched interval. Energy is tallied once per group and interval. Net benefit depends on realized savings, meter and integration costs, operator time and maintenance. The supplied project report proposes a read-only pilot in two to four labs. Map the affected equipment to one agreed meter boundary, calibrate aggregate occupancy, and confirm preparation thresholds with lab staff. Use repeated matched windows and log operational overrides before estimating field impact. A larger deployment needs access roles, isolated tenants, calibrated data and independent workload testing.

## Competition walkthrough

Use `./run_labshift.sh` and the loopback console on port 8788. Select the standard Teaching Lab A replay or click **Reset run**. A fresh per-demo database keeps the rehearsal isolated, and the demo runs without camera hardware, credentials or network services. [Startup and fallback](README.md#start-the-demo)

### 60 seconds

1. **0:00–0:10.** Show scheduled preparation and the current decision in Command Center.
2. **0:10–0:25.** Cancel Teaching Lab A’s 14:00 session in Campus Operations. Show **3.6 → 1.6 kWh**, eligible workstations and preserved preparation.
3. **0:25–0:40.** Open Command Center. Confirm start-of-window vacancy, approve, and show the validator result.
4. **0:40–1:00.** In Lab requests, submit the default 14:00–15:00 Lab A request and approve that exact time. Show Hold and the invalidated advisory in Decision Center. On a strict one-minute slot, stage the lab request after cancellation before the walkthrough begins, or use the direct replacement booking control from Command Center.

### 3 minutes

1. **0:00–0:35.** Start on Command Center and Digital Twin. Show timetable, monitoring and preparation from one run. Briefly identify the room and eligible equipment.
2. **0:35–1:20.** Cancel the class. In Optimization Studio inspect the interval schedule and independent checks. State the 2.0 kWh modeled difference.
3. **1:20–2:10.** Confirm vacancy, approve, submit the exact lab allocation and approve it. Open Decision Center. Show the replacement trigger, Hold and invalidated record.
4. **2:10–3:00.** Open Impact & Evidence. Show the guarded block search tie, forecast comparison and synthetic meter boundary. Close on a supervised lab pilot.

### 5 minutes

Use the three-minute path. Add Energy Intelligence after cancellation to show room-specific selection and the calibration range. After Hold, run the Coordinated demand scenario, cancel the class, show the shared startup constraint and inspect energy and demand over ten intervals. Describe the primary ablation tie and the synthetic sensitivity at 2.4 kW. Finish by resetting to Lab A, approving the vacancy-confirmed advisory and recording the simulated meter outcome in Scenario Lab. In case of a hosted outage, screen-share the same local replay and open the benchmark artifacts.

## Jury review

| PS09 category | Internal assessment | Evidence and outstanding question |
| --- | ---: | --- |
| Problem understanding | 14/15 | Booking, preparation, occupancy and equipment obligations are explicit. A campus facilities team still needs to validate the assumptions. |
| Innovation | 17/20 | A real lab request triggers electrical revalidation. Demand-aware schedules respond under stress. A strong guarded baseline ties the principal fixture. |
| Technical implementation | 23/25 | Chronological evidence, native solver, independent checks, automatic invalidation, regression and Linux execution. Large and diverse field workloads remain untested. |
| Business and user impact | 13/20 | Clear equipment-level calculation and a practical pilot scope. Field savings, cost and institutional adoption are still hypotheses. |
| Responsible AI, security and privacy | 9/10 | Human review, aggregate occupancy, stale evidence protection and scoped advisory. Per-user campus identity and calibrated sensors remain pilot work. |
| Demo and scalability | 8/10 | Reproducible workflow, responsive console and Linux test. Destination HTTPS, production load and campus-scale performance remain open. |
| **Total** | **84/100** | Internal planning assessment, up from 82 primarily on forecasting, proof and Linux verification. |

[Official weights](context/OFFICIAL_JUDGING_CRITERIA.md)

- **Why optimization?** A fixed timer cannot account for conflicting readiness deadlines, minimum operating periods and a shared circuit. A strong greedy policy can match an optimum here. CP-SAT resolves the explicit constraints jointly and reports whether it proved the objective.
- **What does the forecast add?** It prioritizes already-eligible opportunities and contributes a time-aligned background estimate for coordinated peak demand. A separate validator, current occupancy and human approval determine safe eligibility.
- **What came from MARTIAN?** The campus intake, room and resource workflows, parking, occupancy contract and operational audit adapted existing logic. LabShift adds prediction, energy accounting, the solver, independent guard, advisory invalidation and measurement comparison. [Feature parity](MARTIAN_FEATURE_PARITY.md)
- **What has been measured?** External forecasting error, local software behavior and local latency. Meter readback and the energy, cost, carbon and demand figures in the demo use simulated assumptions.

## Release decisions

The current repo and baseline checkpoint were used for a targeted upgrade. Model selection remains evidence-driven and preserves unfavorable results. Energy stays the primary objective, with peak demand considered only within equal-energy coordinated schedules. The release keeps local SQLite, same-origin UI and one worker so it can run offline. It ships without live equipment dependencies. Deployment still requires a verified destination and organizer sharing instructions.
