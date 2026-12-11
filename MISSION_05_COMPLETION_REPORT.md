# LabShift Energy · Mission 05 completion report

**12 December 2026 IST · BlackSwan · Code Red ’26, Unisys PS09**

## A. Release overview

LabShift is ready for a local technical demo. It combines approved MARTIAN campus operations with the existing energy engine. All nine views consume the same replay state. A real booking or occupancy change can invalidate a computed advisory, and the decision remains visible in the audit trail. The source checkout was preserved. The external submission and Linux host verification remain pending.

## B. MARTIAN integration

The [feature parity matrix](MARTIAN_FEATURE_PARITY.md) records original routes, dependencies, reuse decisions, acceptance and results for all major workflows. It covers campus state and timetable, lab allocation, library, sports, parking, fleet vision, CCTV, device controls, proposals, Gemini intake and persistence. The core campus workflows are native to LabShift’s frontend and Python backend.

## C. Energy intelligence and impact

- **Forecasting.** LabShift generates a 24-hour forecast in 96 quarter-hour slots. The issue-time feature checks and seasonal fallback are visible. Room forecasts and reconciliation support the opportunity evidence. Booking, readiness, occupancy and equipment constraints govern scheduling eligibility.
- **Avoidable load and CP-SAT.** Active and standby power, interval duration and restart energy feed the modeled comparison. In the canonical 14:00–15:30 window, 2.4 kW at full load for 1.5 hours yields 3.6 kWh. One hour at 0.4 kW standby plus half an hour at 2.4 kW gives 1.6 kWh. The difference is 2.0 kWh, or 55.6%, for the eligible workstation group. Preparation and essential equipment remain protected. The two-lab comparison is 6.000 to 3.025 kWh, with at most one startup per shared-circuit slot.
- **Independent validator and review.** The checker recomputes schedule obligations, startup limits and energy from the snapshot. Advice needs explicit review at the standby start with fresh vacancy. A replacement booking or positive occupancy can invalidate the advisory. Old approvals are rejected. Pending recalculation withholds approval.
- **Verification.** An approved snapshot fixes the baseline for simulated meter readings. Missing intervals leave the readback incomplete. A complete replay shows baseline, simulated consumption and the difference together. Campus-wide extrapolation and measured savings require field evidence.

[Architecture](docs/ARCHITECTURE.md) · [Policy and constraint results](evidence/policy_benchmark.json)

## D. Operator experience

The final navigation is **Command Center**, **Campus Operations**, **Live Monitoring**, **Digital Twin**, **Energy Intelligence**, **Optimization Studio**, **Decision Center**, **Scenario Lab**, and **Impact & Evidence**. The timetable and resource views act on real backend workflows. The room twin shows the selected lab’s bookings, occupancy, equipment and scoped advice. Monitoring shows source, freshness, equipment restrictions and meter coverage. Timeline and evidence tables expose the reasons and comparators. Scenario Lab resets create independent runs and retain previous history.

## E. Technical verification

| Check | Executed result |
| --- | --- |
| LabShift automated suite | **67 passed, zero failed or skipped** with optional OpenCV 4 installed for verification. Python and JavaScript parse checks and Git whitespace checks passed. The run emitted a Starlette TestClient dependency deprecation warning. |
| Baseline regression context | LabShift baseline `6ba9eda` had 32 passing tests. MARTIAN at `e31431d` had 33 passing and four PostgreSQL tests skipped because its test database was unavailable. |
| Forecast on public data | 1,008 predictions per model across three held-out external education-meter series. Seasonal naive **3.865 kWh MAE / 7.557 RMSE**. LightGBM **4.564 / 7.968 kWh**. |
| Simulated policy comparisons | 40 checks across ten scenarios. Guarded timetable, guarded occupancy and CP-SAT tie at 2.0 kWh in the canonical case and 2.975 kWh in the two-lab case. An independently forged invalid plan was rejected. |
| Cross-module repeatability and latency | Ten cases passed across five repetitions through in-process HTTP and SQLite WAL on Apple silicon. Cancellation median/p95 **14.80/43.25 ms**. Allocation approval to Hold **15.04/17.71 ms**. Two-lab solve **15.41/16.47 ms**. Stale approval rejection **2.37/2.55 ms**. Reset p95 **633.86 ms**, including first-use initialization. These timings exclude client and network latency. |
| Browser | All nine routes at 390 and 1366 px with no page-width overflow. Verified timetable cancellation, fresh approval, replacement Hold, time-specific lab allocation to Hold, synthetic gate entry, aggregate presence, multi-room shared circuit, simulated meter readback and both health endpoints. Browser console reported no errors during the checks. |
| Computer vision | OpenCV decoded and ran the detector on a generated blank local clip. It correctly returned Unknown because that input cannot establish vacancy. The API separately verified that a controlled positive count reaches Hold without exposing the file path. Precision and recall on classrooms are unmeasured. |

[Public data results](evidence/forecast_benchmark.json) · [Synthetic policy results](evidence/policy_benchmark.json) · [Operational latency](evidence/operational_benchmark.json)

## F. Startup and delivery

```sh
cd "/Users/anirudhshashikumar/Documents/Projects/CodeRed/LabShift AI"
./run_labshift.sh
```

Open [the loopback console](http://127.0.0.1:8788/). The verified local workflow uses one FastAPI worker and persistent SQLite. [Setup and controlled-host instructions](README.md#runtime-and-controlled-hosting) cover the container, `/data` mount, HTTPS, allowed hosts, secret, liveness and readiness. On a destination host, verify authorized writes, reset and persistence after restart before sharing. The local screen-share route needs no external service. A Docker-compatible runtime was unavailable for a Linux image run in this workspace. The destination URL, exact submission hour, upload instructions and receipt are unverified.

## G. Provisional judging assessment

Internal review against the documented PS09 weights. Round-specific judging instructions and external scores are unverified.

| Criterion | Internal score | Evidence and most valuable remaining proof |
| --- | ---: | --- |
| Problem understanding | 14/15 | Distinguishes booked service requirements, uncertainty and avoidable idle load. Validate prep times and power assumptions with campus facilities. |
| Innovation | 16/20 | Shared operational state turns an approved resource change into energy revalidation. Guarded rules tie the solver in fixture tests. Demonstrate large, independently selected instances where constraints force trade-offs. |
| Technical implementation | 22/25 | Native solver, independent validation, 67 tests and a working browser demo. A hosted restart, authenticated users and a larger workload test would extend the evidence. |
| Business and user impact | 13/20 | Clear facility action and transparent comparison. Operator usability, realized energy and costs need a supervised pilot. |
| Responsible AI, security and privacy | 9/10 | Aggregate data, fail-safe Hold, review and no actuation. A pilot needs per-role identity, audited access and a calibrated sensor. |
| Demo and scalability | 8/10 | Reproducible browser demo and two-room coordination. Only local timings and small-fixture scale are verified. |
| **Total** | **82/100** | **Internal planning estimate.** Rehearse the signature demo and prepare the tested local fallback. The highest-value field evidence is utility-grade interval readback under facilities supervision. |

[Documented judging criteria](context/OFFICIAL_JUDGING_CRITERIA.md)

## H. Demo scripts

### 60 seconds

| Time | On screen and narration |
| --- | --- |
| 0:00–0:12 | Open Command Center. “LabShift protects scheduled teaching. Here is Teaching Lab A before the class changes.” |
| 0:12–0:30 | In Campus Operations cancel the 14:00 teaching session. Return to Command Center. “The same timetable change releases this window. LabShift calculates 3.6 versus 1.6 modeled kWh while preserving the 15:00 preparation period.” |
| 0:30–0:45 | Confirm start-of-window vacancy and approve. “The operator authorizes advice only after the evidence and service guards pass.” |
| 0:45–1:00 | Add replacement booking. Open Decision Center and show Hold and history. “The new booking invalidates that approval immediately. The operator can see both the cause and the decision.” |

### 3 minutes

1. **0:00–0:35** · Show the timetable and select Lab A in Digital Twin. “The timetable, occupancy and equipment are tied to one replay run. A fixed sleep timer has no concept of a changed class, preparation or a protected workload.”
2. **0:35–1:15** · Cancel the 14:00 class from Campus Operations. Compare the six 15-minute slots in Optimization Studio. Show the 2.0 kWh modeled difference, readiness, protected loads, solver status and independent validator.
3. **1:15–2:00** · Confirm vacancy, approve and introduce a replacement booking. Open Decision Center to show Hold and the invalidated advisory. For the cross-module branch, approve the 14:00–15:00 Lab A request in Campus Operations after cancellation. Its reservation triggers the same Hold. A newly occupied room can also trigger protection.
4. **2:00–2:35** · Start Multi-room campus in Scenario Lab. Open Optimization Studio, switch between both groups and show the one-startup circuit cap. “The guarded rules tie CP-SAT in our fixtures. The solver is useful when a policy needs to satisfy several constraints together.”
5. **2:35–3:00** · In Impact & Evidence, show the public forecast metrics and simulated operations separately. Close on the proposed read-only facilities pilot and its meter and service checks.

### 5 minutes

1. **0:00–0:45** · Establish the operational problem and inspect both labs in the digital twin. Identify the timestamp, source and room-specific requirements.
2. **0:45–1:40** · Cancel a class and read Energy Intelligence. Show the 96 forecasts, explain issue-time source checks and why seasonal repetition may outperform learned features on the held-out educational meters.
3. **1:40–2:30** · Examine CP-SAT and the independent validator. Explain energy accumulation by slot, startup caps, current vs proposed states, service checks and the synthetic accounting.
4. **2:30–3:20** · Approve only after confirming vacancy. Create a replacement booking or run the presence replay. Show Hold, archived decision ID and timeline. Explain that superseded IDs fail review.
5. **3:20–4:10** · Reset and demonstrate Multi-room campus, then show a contextual parking or library action. Explain that only linked academic, occupancy and equipment events revise energy advice.
6. **4:10–5:00** · Reset to the single-room approval path and select **Record simulated meter outcome**. Show the readback, benchmark split and pilot requirements. Close with one supported claim: a campus event can change an independently checked energy advisory before class service is compromised.

## I. Engineering decisions

- Kept one FastAPI/SQLite service and same-origin UI to preserve offline reliability. A durable command first commits campus changes and then publishes a solve for the same energy epoch.
- Scoped energy decisions to the modeled room and equipment groups. Library, sports and parking retain operational events without feeding unrelated signals into the energy model.
- Chose an aggregate, optional OpenCV replay adapter because no authorized live classroom source was available for testing. Uncalibrated empty frames cannot clear a room. Equipment control remains advisory and simulated.
- Preserved the published forecast evidence and used equal constraints across policy comparisons. Live console predictions and observed external meter scores retain their own provenance.
- Kept the verified work in the local working tree for review. The original checkout and any upstream remotes were preserved.

## J. Known limits

Campus schedules, resource IDs, parking arrivals, equipment draw, room counts and meter intervals use synthetic demo data. Clip replay is optional. An authorized live camera, licensed model weights and room-specific calibration would be needed to validate occupancy in a real deployment. Vehicle/plate inference, identity tracking, Gemini intake and physical actuation remain outside this release. The private-host shared operator key is a demo guard. Role-based identity, tenant isolation and measured runtime at campus scale remain to be evaluated. External dataset scores and modest replay benchmarks support their particular tests. No on-campus energy intervention or hosted production deployment was validated.

MISSION 05 COMPLETE — LABSHIFT INTEGRATED, FUNCTIONAL AND VERIFIED.
