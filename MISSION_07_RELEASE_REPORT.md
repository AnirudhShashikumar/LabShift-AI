# LabShift Energy final release report

**BlackSwan · Unisys PS09 · Code Red ’26 · 12 December 2026 IST**

LabShift is locally ready for competition evaluation. The frozen checkpoint is the local Git tag `labshift-mission07`, based on Mission 06 commit `aa906ab`. The release keeps the original MARTIAN attribution and the previous forecast and optimization artifacts. External HTTPS destination verification remains open. [Run and reproduce](README.md) · [MARTIAN attribution](MARTIAN_FEATURE_PARITY.md)

## Release changes

- **Independent judge sessions.** Hosted synthetic mode uses a signed HttpOnly cookie to scope the current run, reset, readback, history, and writes. Cross-session reads and writes return 404. Reset creates a new run and keeps that session’s previous history. Same-origin writes and the existing booking, vacancy and epoch checks remain in force. Shared-mode installations and databases from earlier versions migrate on startup.
- **Synthetic launch.** Isolated mode blocks raw imports and requires generated booking IDs and simulated meter reports. A configured camera clip prevents isolated startup. Separate windows or profiles with independent cookies create independent runs. Tabs in the same profile share their active run. One SQLite writer and worker remain shared across profiles.
- **Product demonstration.** The current console opens on demand, academic requirements, advice and source health. An approved advisory links directly to Lab Requests. The replacement trigger, Hold, and invalidated decision remain visible. Impact & Evidence shows the current regression artifact, the earlier benchmark results and what a facilities pilot would need.
- **Delivery and recovery.** The HTTP smoke now supports isolated browser cookies, checks separation, and verifies stored advice after a service restart. Native Linux and Docker runbooks include the target checks, with the local console as a fallback. [Deployment](docs/DEPLOYMENT.md)

## Verification

| Check | Actual result |
| --- | --- |
| Clean install | A temporary Git checkout installed all 37 exact development pins into a fresh macOS ARM64 Python 3.12 environment. Dependency consistency check passed. No prior application cache, database or model artifact was required. |
| macOS regression | **77 passed** with optional OpenCV, including three new session tests. The standard environment passes 76 and skips the optional clip test. |
| Linux ARM64 | Debian 13 with the pinned Python 3.12.16 image filesystem, native LightGBM 4.7.0, OR-Tools 9.15.6755 and SQLite WAL. **77 passed** with OpenCV and **76 passed, 1 skipped** without it. Nonroot startup reached readiness in approximately 1.04–1.15 seconds across five observed starts. |
| Local API | Repeated two clean resets and full signature replays. Verified 96 forecast slots, solver optimality, independent validation, approval, time-specific resource allocation, Hold, stale approval conflict, and cross-session access rejection. Both shared and isolated histories survived a Linux process restart. |
| Chrome | All nine views at 390 and 1366 px. Verified the signature path, library check-in, sports checkout/return, parking, occupancy propagation, forecast room and interval controls, coordinated demand and evidence. Page-width and browser runtime checks passed with no unexpected request transport failures or uncaught JavaScript exceptions. |
| Docker and online | Docker-engine build/restart remain unverified because the workspace has no Docker-compatible engine. Linux ARM64 native execution is verified. Earlier AMD64 wheel installation is separate evidence. An authorized external host and HTTPS URL are pending. |

The test suite emits dependency deprecation warnings. The lab and meter feeds are simulated. OpenCV was exercised with a generated local clip. Live cameras, physical control, actual campus savings and campus-scale throughput remain unverified. [Executed test artifact](evidence/release_tests_mission07.json)

## Judge evidence

- **Signature.** Cancelling Teaching Lab A’s 14:00 booking changes the eligible group from **3.6 to 1.6 kWh** in the 90-minute scenario while preserving preparation. A fresh vacancy check enables approval. A replacement lab allocation invalidates the advisory and returns Hold. The older approval receives HTTP 409.
- **Forecasting.** The later temporal holdout contains **4,032 hourly predictions per method** across three observed public education meters. The seasonal median had the lowest **MAE of 2.238 kWh** and the weekly–LightGBM residual blend the lowest **RMSE of 5.253 kWh**. MAE weights errors linearly, while RMSE emphasizes larger misses. Per-room selection in the product uses its own chronologically validated synthetic series and labeled calibration. [Holdout protocol](evidence/forecast_review.json)
- **Optimization.** CP-SAT proves both objectives and ties the strongest guarded search at **9.365 kWh and 7.260 kW** in the four-group case. The primary ablation keeps the same plan. In the separate simulated **2.4 kW** background sensitivity, forecast-informed startup order changes peak **9.05 → 8.85 kW** at **9.49 kWh** in both schedules. Constraints and energy values use the same comparison boundary. [Policies and sensitivity](evidence/optimization_mission06.json)
- **Business impact.** The **2.0 kWh** canonical case implies **₹16 gross electricity value** at the illustrative ₹8/kWh and **1.4 kg CO₂e** at 0.70 kg CO₂e/kWh. The calculation applies only to the eligible equipment and modeled window. A two-to-four-lab pilot would map equipment to an agreed meter and calibrate occupancy, then compare matched intervals against service and operator outcomes. Net economics need actual tariffs and operating costs.

## Demonstration and submission

Run `./run_labshift.sh` and open [the local console](http://127.0.0.1:8788/). Reset to Teaching Lab A. Lead with cancellation, the computed plan and service check, fresh approval, a replacement Lab A allocation, Hold and Decision Center history. The recording script is modular for the organizer’s confirmed duration. [60-second, 3-minute, 5-minute and recording scripts](presentation/DEMO_PLAN.md)

The PS09 export requests a forecasting demo, optimization demo and dashboard. The organizer’s mirror currently lists Round 2 Google Meet evaluation on 13–14 December. The exact BlackSwan slot, upload instructions and any Round 2 recording limits require the team’s organizer message. Sharing an external live link requires the approved destination and authorization. [Submission checklist](planning/COMPETITION_SUBMISSION_CHECKLIST.md) · [Organizer schedule](https://codered26.vercel.app/#schedule)

## Internal judge assessment

| PS09 criterion | Score | Evidence and remaining gap |
| --- | ---: | --- |
| Technical implementation | 23/25 | Independent validation, actual native solver, 77 passing tests, repeatable replay and persisted isolation. Docker-engine and destination checks are open. |
| Innovation | 17/20 | Campus allocation can undo previously approved energy advice. Guarded rules tie the strongest fixture and the modeled sensitivity is narrow. |
| Business and user impact | 13/20 | Explicit equipment, tariff and carbon assumptions, with a facilities pilot. Actual net value and staff workflow are unmeasured. |
| Problem understanding | 14/15 | The demo protects class, preparation and essential equipment. Facility-specific assumptions still require field validation. |
| Responsible AI, security and privacy | 9/10 | Freshness, human review, isolated synthetic data and aggregate observations. Campus identity and sensor calibration are future pilot requirements. |
| Demo and scalability | 9/10 | Repeatable reset, nine tested views, isolated readers and an offline fallback. External end-to-end behavior and campus-scale capacity remain open. |
| **Total** | **85/100** | Internal assessment. The one-point increase reflects verified demo isolation and repeatability. |

[PS09 judging weights](context/OFFICIAL_JUDGING_CRITERIA.md) · [Judge questions](presentation/DEMO_PLAN.md#judge-questions)
