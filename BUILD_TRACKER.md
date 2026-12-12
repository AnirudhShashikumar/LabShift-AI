# LabShift Energy build tracker

## Mission 08 deployment checkpoint

| Gate | Result |
| --- | --- |
| Release protection | `labshift-mission07` remains at `f67834d`. Deployment branch `deploy/mission08`; local tag `labshift-mission08-deploy`. |
| Native runtime | Local Caddy TLS, independent replays, 413 body cap, native Linux ARM64, SQLite restart and all 77 optional-OpenCV tests verified. [Deployment evidence](evidence/deployment_mission08.json) |
| Competition fallback | [Verified local launch](README.md), [recording and scripts](presentation/DEMO_PLAN.md), [submission status](planning/COMPETITION_SUBMISSION_CHECKLIST.md) |
| External acceptance | Pending authorization, approved host and hostname. Docker engine unavailable locally. [Deployment report](MISSION_08_DEPLOYMENT_REPORT.md) |

## Mission 07 release freeze

| Gate | Result |
| --- | --- |
| Baseline and release | Based on `aa906ab`. Final local checkpoint `labshift-mission07`. User’s unrelated workspace files remain unstaged. |
| Isolation and regression | Independent browser replay, approvals and audit. 77 tests with OpenCV on macOS and Linux ARM64. [Release evidence](evidence/release_tests_mission07.json) |
| Browser and replay | All nine views tested at two widths. Canonical cancellation, approval, replacement and Hold repeated. Persisted history verified after restart. |
| Demo and submission | [Judge scripts](presentation/DEMO_PLAN.md) · [Submission checklist](planning/COMPETITION_SUBMISSION_CHECKLIST.md) · [Release report](MISSION_07_RELEASE_REPORT.md) |
| Remaining delivery | Docker-engine and destination HTTPS acceptance pending. Organizer slot, artifact requirements and submission receipt remain team-dependent. |

## Mission 06 release candidate

| Gate | Result | Evidence |
| --- | --- | --- |
| Baseline and rollback | Source checkpoint `b02b707`. Mission 05 baseline reran with 66 passes and one optional clip skip. Original benchmark artifacts retained. | [Mission 05](MISSION_05_COMPLETION_REPORT.md) |
| Forecast | Later hourly public holdout with 4,032 predictions per method. The console uses simulated per-room chronological selection and later calibration. | [Forecast review](evidence/forecast_review.json) |
| Scheduling | Added a four-group, two-lab demand case, strong block search, same-profile ablation and demand sensitivity. | [Optimization results](evidence/optimization_mission06.json) |
| Verification | Rebooking, review races, infeasibility, clip failure and retry included in regression. Nine-view Chrome check at 390 and 1366 px. | [Release test counts](evidence/release_tests_mission06.json), [release report](MISSION_06_RELEASE_REPORT.md) |
| Runtime | macOS and nonroot Linux ARM64 runs verified locally. Container build verification and the selected HTTPS destination are open. | [Deployment runbook](docs/DEPLOYMENT.md) |
| Competition delivery | Signature script, extended walk-through and evidence ready for a local screen share. Submission remains a team action. | [Release report](MISSION_06_RELEASE_REPORT.md) |

## Mission 05 release · 12 December 2026 IST

**Status** · Integrated local release. Organizer-approved reuse scope confirmed by BlackSwan. Hosted Linux verification and external delivery remain open.

| Gate | Result | Evidence |
| --- | --- | --- |
| M0–M1 · Baselines and source audit | LabShift baseline at `6ba9eda`, 32 passing tests. MARTIAN at `e31431d`, 33 passing with four PostgreSQL checks skipped. Original checkout was preserved with its existing workspace edits. | [Parity matrix](MARTIAN_FEATURE_PARITY.md) |
| M2–M3 · Functional integrations | Campus resources, versioned timetable, monitoring, equipment and meter evidence write through one run. Lab approvals may change the energy epoch. Parking, sports and library stay contextual. | [Campus regressions](tests/test_campus.py), [resource regressions](tests/test_operations.py), [monitoring regressions](tests/test_monitoring.py) |
| M4 · Console | Nine routes, scoped Digital Twin, real review and scenario actions. Revision rejection and Hold visible from the common decision history. | Loopback browser and backend verification in [report](MISSION_05_COMPLETION_REPORT.md). |
| M5 · Forecast, solver and benchmark | Preserved external forecast benchmark and added multi-room constraint and dynamic workflow timings. | [Forecast](evidence/forecast_benchmark.json), [policy](evidence/policy_benchmark.json), [operations](evidence/operational_benchmark.json) |
| M6–M7 · Verification and runtime | Local restart and controlled-host access policy tested. Deterministic run reset and health endpoints. Linux image execution and authorized-host smoke test pending. | [Runtime and deployment](README.md#runtime-and-controlled-hosting), [completion report](MISSION_05_COMPLETION_REPORT.md) |
| Team delivery | Exact IST submission time, authorized destination and receipt are still open. | [Round readiness](planning/ROUND_READINESS.md) |

## Mission 03 baseline · historical record

This record describes the 11 December baseline. Use the Mission 05 table for current clearance, scope and verification.

**11 December 2026, IST**  
**Status** — LabShift local build implemented and verified. External release and competition reuse clearance open.  
**Delivery** — Team says 12 December. Exact submission hour and Meet slot open.  
**Build route** — MARTIAN reuse-first derivative. [Engineering blueprint](ULTIMATE_BUILD_BLUEPRINT.md) · [Reuse audit](MARTIAN_REUSE_AUDIT.md)

Use this table during the build. A role assignment or proposed duration does not establish work completed. Record an exact commit or artifact hash and a test command/result when moving a gate.

## Decisions and open inputs

| ID | Decision or dependency | State and owner |
| --- | --- | --- |
| D1 | BLACKSWAN qualified, four-person team, Unisys PS09 | Team-confirmed. Organizer upload receipt and round slot unseen. Lead. |
| D2 | Later six-slide export and project report form baseline | Verified locally. Preserve LightGBM, CP-SAT, service validator, advisory lifecycle, verification/audit and named energy scenario. |
| D3 | Native Python and real dataset | Disposable CP-SAT, LightGBM with OpenMP, FastAPI and SQLite probes passed. DOE Bear education hourly series fetched and checked. Fresh build environment and final platform smoke outstanding. |
| D4 | Implementation approval and foundation | User approved the build and selected MARTIAN. Local derivative under labshift/ with source baseline e31431d. |
| D5 | Time and external deliverables | Team date is 12 December. Lead confirms exact IST hour, Meet slot, upload method, repository/URL/video, disclosure and allowed tools. Use internal deadlines, not public date discrepancies, for tonight’s build. |
| D6 | Hosting and release | Local browser workflow verified. Container recipe prepared. External account, persistence, URL, access and Code Red reuse clearance remain open. D/lead. |

## Actual delivery

| Workstream | Result | Proof |
| --- | --- | --- |
| Foundation and native environment | Five versioned inputs, deterministic fixtures, typed imports, Python 3.12 environment from pinned packages. Original MARTIAN tree clean. | Baseline source tests 33 passed and 4 PostgreSQL tests skipped. Source commit e31431d. |
| Forecast and evidence | Actual LightGBM training and inference, evidence-backed serving fallback, interval predictions, as-of weather, same-window known-load reconciliation. | Public benchmark reproduced byte-for-byte. 1,008 held-out hourly predictions per model. Pooled MAE 4.564 kWh LightGBM versus 3.865 seasonal naive. [Results](evidence/forecast_benchmark.json) |
| Solver and service validation | Real CP-SAT, independent validator, physical accounting and replayable commands. | Canonical 3.6/1.6/2.0 kWh, changed-power 3.0/1.4/1.6, replacement Hold, stale approval 409. [Executed 36 policy comparisons](evidence/policy_benchmark.json) |
| Operator app and integrity | SQLite persistence, invalidation/history, conditional approval, post-window simulated readback, live UI and benchmark views. | Local automated suite 32 passed. In-browser cancellation, replacement/Hold, separate fresh approval and meter readback verified. |
| Local delivery | Loopback launcher and quick start, reproducible tests and benchmark artifacts. | `./run_labshift.sh`, [run instructions](README.md#start-the-demo). Linux container recipe remains unverified. |

Verified local source fingerprint SHA-256 `b7fbab76b619cfcb5753a941409216fbb70f9295f61ee72380e4e784279ced1b` over 26 implementation, test, evidence and runtime setup files. The digest combines each sorted relative path, a NUL separator and its binary SHA-256. Original MARTIAN remained clean at e31431d.

## Original task estimates

Durations are per-role estimates for the standard plan and run in parallel where dependencies allow. P0 tasks are release requirements. A risk or failed build check goes into the evidence column before reducing scope.

| ID | Stream / priority / est. | Output and dependencies | Acceptance / required test | Main risk → fallback | State |
| --- | --- | --- | --- | --- | --- |
| F01 | D, P0, 20 min | Private root/branch strategy, Python/uv lock, env config after D4 | CP-SAT solve, LightGBM fit/predict, SQLite write/WAL, FastAPI render on new environment | OpenMP resolver → verified scoped bridge, Ridge with disclosed delta if needed | Smoke only |
| F02 | A, P0, 25 min | Versioned schema and seed contract, five adapters and lab fixtures; D4, joint F01 | Good case validates. Reject scope, bad units/negative power and duplicates; preserve unknown vs zero | Source ambiguity → local fixtures plus data flags | Ready |
| F03 | B, P0, 20 min | Freeze dataset and selected meters/splits, hash and sample manifest; D3 | Re-fetch or hash caches, validate all 3 series/time grid; no target peeking | Source fetch → verified cache, then UCI with narrower claim | Sample verified |
| F04 | A, P0, 45 min | Replay present/stale, protected workload, cancel/rebook and realistic history; F02 | Seed reproducibility, interval/accounting oracle, show labeled provenance | Time → one room and minimal variant fixtures | Planned |
| I01 | B, P0, 60 min | Native hourly and separate 15-min forecast, LightGBM and baseline artifact; F01/F02/F03 | Valid 24-hour outputs at issue time, choose output with clear model ID; no forecast leakage | Underperform/fail → report all, serve strongest valid fallback | Planned |
| I02 | C, P0, 50 min | Candidate scorer and actual CP-SAT, bounded status/Wh; F01/F02 | 3600→1600 Wh case, protected timeline, no-benefit/infeasible, 2.0-kW perturbation | Scope → one group, six compare slots with prep/carryover | Planned |
| I03 | C, P0, 30 min | Independent validator, structured evidence; F02 (can start before I02) | Reject forged standby, stale/occupied/protected, bounds and invalid transitions | Incomplete validator → Hold/no approval, release blocked | Planned |
| L01 | D + A, P0, 55 min | Versioned SQLite transactions, audit/API and recompute projection; F01/F02 | CAS, old update, duplicate idempotency, approve vs rebook and stale result publish | Race bugs → serialize writes and narrow scenario scope | Planned |
| U01 | D, P0, 45 min | Dashboard/decision two timelines, source flags, event/demo controls and audit; F02 shared response contract | Keyboard actions and actual backend values, disabled/expired Hold state | Frontend time → plain Jinja forms/table and one view | Planned |
| E01 | All, P0, 40 min | Integrated signature vertical slice; F04, I01–I03, L01, U01 | Reset twice; cancel, review, rebook, Hold, stale approval conflict; separate successful approval replay | Integration drift → use canonical fixture and live projection contract | Planned |
| E02 | B + C, P0, 45 min | Held-out forecast packs, paired rule/solver cases, results manifest; I01/I02/I03, F04 | Actual run commands and score outputs with caveats, runtime and failure/no-op cases | Too little time → smaller prespecified suite, report denominators | Planned |
| E03 | C + D, P0, 35 min | Release tests and read-only/role checks; E01 | All critical adversarial cases, kWh oracle and race tests execute. No unsupported claims. | Failed critical tests → fix or label incomplete and withhold approvals | Planned |
| R01 | D, P0, 35 min | Approved host deployment or confirmed permitted Meet fallback; E01, D5/D6 | Fresh import/ready, HTTPS if hosted, persistence/restart, second client | Host unavailable → same laptop build and Meet if permitted | Planned |
| R02 | D + B, P0, 35 min | Release pack, reset, two rehearsals, judge proof and rollback artifact; E02/E03/R01 | 60-sec and 3-min rehearsals, peer rerun, known gaps, configured access | Failed critical check → retain last verified artifact, explicitly record gap | Planned |
| R03 | Lead, P0, 15 min | Verify accepted format, upload and receipt under team instructions; D5/D6, R02 | Correct track, account permissions, file and submission receipt | Pending authorization/terms → team handles authorized route | Pending |
| X01 | A/B/D, P1, 30–60 min | Optional source-health depth, calibrated chart or room grid after E03 | One real data-driven extension and rerun of critical suite | Any slip → drop feature before freeze | Deferred |

## Milestone gates

| Gate | Entry, maximum standard clock and exit | Test / artifact | Current result |
| --- | --- | --- | --- |
| M0 Preparation | Source audit, PS09 rules, verified compute/data route, scope and provisional submission clock. | Blueprint, tracker and reuse evidence. | Complete |
| M1 Foundation | Separate app root, installed clean Python 3.12 environment and fixed fixtures. | Scope/schema, bad inputs and all five data inputs checked. | Complete |
| M2 Engines | Forecast, candidate, genuine schedule, independent validation. | Forecast issue-time tests, energy oracle and forged-plan rejection. | Complete |
| M3 Lifecycle | Versioned operator decision, stale handling and persisted read model. | Atomic invalidation, idempotency, late solve and approval checks. | Complete |
| M4 Vertical slice | Canonical and replacement-branch replays. | API and real browser transitions, perturbed load and persisted audit. | Complete |
| M5 Operator experience | Timeline, status, scenario lab and evidence. | Browser check with actual payloads and audit. | Complete locally |
| M6 Bench and harden | Frozen public data, simulation policies and release regressions. | Results saved and test suite passed. | Complete locally |
| M7 Deployment | Loopback demonstration and container recipe. | Verified local app startup, browser, reset and SQLite restart test. | Local ready. Hosting and reuse approval open. |
| M8 Judge review | Demonstration and proof packet. | Local review followed cancel/rebook and approval/readback routes. | Team live slot and authorized sharing open. |
| Submit | Confirm team 12 December cutoff and authorized artifact route. R03. | Team receipt, actual UTC/IST time, approved artifact fingerprint. | Pending |

## Test and release log

| Verification | Current result |
| --- | --- |
| Disposable local native stack | CP-SAT 9.15.6755 toy solves, LightGBM 4.7.0 fit/predict using scoped libomp, Ridge 1.10.0, FastAPI/Jinja2 import/request and SQLite WAL verified. These checks predate the application. |
| Public benchmark readiness | DOE BDG2 Bear 2016 downloaded and hashed. Prespecified three education meters have 8,784 contiguous positive hourly values; same values in both checked DOE variants. |
| Product tests, robustness, benchmark runs | 32 local tests passed. Observe source, simulated and modeled limits in evidence files. |
| App startup, judge path, deployment, live replay | Browser checked on loopback. External host and judging eligibility open. |
| Release status | Local prototype complete. No external submission or hosting was performed. |

### Next work session

1. Run the local console with the instructions in the README and rehearse both decision branches.
2. Lead checks the exact 12 December cutoff and obtains organizer guidance on any use of MARTIAN-derived components.
3. If the organizer clears reuse and requires a link, verify approved access, Linux runtime and persistent storage before sharing.
