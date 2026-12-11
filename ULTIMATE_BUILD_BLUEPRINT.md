# LabShift Energy implementation blueprint

## Implementation update, 11 December

The user approved the build and explicitly selected MARTIAN for reuse. The local derivative is in [labshift](labshift/), with a separate [runtime entry point](run_labshift.sh). MARTIAN's application layout, transactional ledger, replay pattern and console patterns informed and were adapted into this build. Its source Git tree, remote, vision, actuators and unrelated competition surfaces are separate. Read the [reuse audit](MARTIAN_REUSE_AUDIT.md), [feature mapping](MARTIAN_TO_LABSHIFT_MAPPING.md) and [actual build tracker](BUILD_TRACKER.md) for current results. Sections below retain the pre-build specification and estimates.

The implementation serves one Python/FastAPI service, with the adapted static HTML/JS console instead of Jinja/HTMX. It persists SQLite events and versioned recommendations. It ships executed public-meter and simulated policy results. The verified delivery path is local. External release requires guidance on Code Red's restriction on pre-existing projects and confirmation of the team's access and delivery instructions.

**BLACKSWAN, Code Red ’26, Unisys Track 05, PS09**  
**Mission 03 pre-build decision, 11 December 2026, IST**  
**Operating principle** — Save energy. Never compromise learning.  
**Build boundary** — Execute the first milestone after the team approves this plan. The current work covers audit, research and disposable feasibility probes.

## A. Current state and Round 2 requirements

**Decision.** Build one reproducible teaching-lab workflow. On cancellation, compute a conditional standby advisory. On replacement booking, invalidate the persisted advisory, recompute, protect service and display Hold. Connect the forecast, decision and audit to real backend outputs. Use one deployable Python service and retain the same runnable local artifact.

| Component | Verified state on 11 December | Next action |
| --- | --- | --- |
| Competition status | Team reports qualification after the PPT screen and four members on PS09. User reports submission by **12 December**. Exact IST cut-off, slot, link and team upload instructions are open. | Lead checks invite/portal. Target a candidate and rehearsal tonight. |
| Submission materials | Read both six-page deck exports. The 4 December export, [submission reference](../CODERED%2726%20PPT%20Template-2.pptx.pdf), matches the Mission 03 wording, named stack and 55.6% example. Its upload receipt was unavailable. The [2 December design export](../BLACKSWAN%20%E2%80%94%20LabShift%20Energy%20_%20Code%20Red%20%E2%80%9926.pdf) carries the same storyline. | Preserve later deck commitments. Use the [Word report](docs/LabShift_Energy_Full_Project_Report.docx) and [production master](presentation/SLIDE_NARRATIVE.md#canonical-scenario-shared-by-slides-15) for detailed timing and assumptions. |
| Project and design | Read the final report text and tables, 43 project Markdown files inventoried, and checked existing engineering, evaluation and strategy. UI wireframes are documented. PPTX template and solution video are present. No working application, install manifest, populated design assets, benchmark outputs or deployed endpoint found here. | Create one application root alongside the existing planning files after approval. Treat deck assertions about zero stale actions or protected readiness as design/test obligations. |
| Git and infrastructure | No Git repository or nested .git in the inspected workspace. Branch, history and clean status are inapplicable. No project dependency, Docker, hosting or local environment config. No Docker/hosting CLI or GitHub CLI on PATH. No recognized cloud or dataset credential variables set in this process. Account access remains unverified. | Nominate one integrator and a private repo or a versioned local workspace. Use an already approved Linux host if available. |
| Runtime | ARM64 macOS on Apple M5, 10 logical cores, 16 GB memory and 225 GiB free on the data volume during audit. The planned build uses CPU. PATH Python 3.9.6, separate ARM64 Python 3.12.13 with SQLite 3.50.4, uv 0.11.3, Node 24.14.1 and npm 11.11.0. Default Python 3.12 site lacks the proposed app and ML packages. | Lock Python 3.12 in an isolated environment with a writable uv cache. Confirm native LightGBM/OpenMP and CP-SAT on the release machine and target host. Time a cold start and inference. |
| Data and evidence | No campus data or imported benchmark dataset in the workspace. No authorized site measurements or model/solver scores. Verified small public source and native dependency probes are recorded below. | Ship reproducible public meter forecast evidence and separate labeled academic simulation. |

The published brief requires occupancy, timetable, equipment utilization, weather and actual or simulated electricity. It asks for predictive waste identification and optimized, explainable recommendations that preserve student and faculty experience. **Forecasting, optimization and a dashboard** are explicit artifacts. A digital twin is optional. The brief’s 2.5-hour and 12% example is illustrative. The weights below are the published PS09 rubric. A round-specific replacement rubric remains unverified. [Official PS09 brief](https://www.codered26.xyz/tracks/track-5/problems/ps-9) · [Supplied export, pp. 2–7 and 9](references/official/PS09_WEB_EXPORT.pdf)

**Online round.** The [participant brochure, PDF pp. 3 and 7–8](references/official/Brochure%20CR%2726.pdf) and earlier [published schedule](planning/MILESTONES.md) give 12–13 December and online evaluation. The organizer-branded [Vercel site](https://codered26.vercel.app/) lists 13–14 December via Google Meet. Treat these as conflicting public windows. The team’s own instruction to submit by 12 December drives the plan. The dedicated deadline timestamp, team slot, live duration, upload location, repo or deployment requirements, required video, external/AI tools policy and precise maturity bar remain open. The public FAQ allows standard open-source libraries and public APIs and describes showing the prototype, methodology and defense. Verify track-specific terms before publication. [Organizer homepage FAQ](https://codered26.vercel.app/) · [Rules §§7 and 9, PDF p. 6 for §9](references/official/rules.pdf) · [Code of Conduct §8, PDF p. 5](references/official/COC%20CR%2726.pdf) · [Unisys track notice](https://www.codered26.xyz/tracks/track-5/problems)

## B. Product scope and signature demonstration

| Tier | Acceptance boundary |
| --- | --- |
| **P0 tonight** | Version and validate all five input types. Run an actual 24-hour forecast with fair baselines, calculate eligible load, solve with CP-SAT, independently validate the plan, persist versioned advice and reviews, invalidate stale advice, expose a replay UI and audit, calculate kWh server-side, report reproducible metrics and pass critical release tests. Rehearse an accessible online path. Prepare a simulated verification record or show pending measurement explicitly. |
| **P1 after P0** | Calibrated uncertainty band, room grid, multi-group constrained case, scenario compare controls, benchmark explorer, deeper source/constraint inspection and export. Promote any one only if the core passes before feature freeze. |
| **P2/P3 later** | Live weather feeds or IoT adapters, interactive 2D building diagram, grounded explainer, paid-site authorization integration, advanced reporting, thermal or 3D twin, autonomous control, multi-campus orchestration. |

**Positioning.** Facilities managers need to see a proposed change, why it is permissible, what service stays protected and what changed. Academic revisions, equipment eligibility, computed scheduling and replayable approval evidence are the product’s differentiators. A strong approved timer or timetable rule can match the canonical case. Compare where guards, cross-slot constraints and revision handling matter rather than claiming solver gains on every case. A fixed-scope pilot and per-building license remain hypotheses. [Product strategy](strategy/PRODUCT_STRATEGY.md) · [Competitor analysis](strategy/COMPETITOR_ANALYSIS.md)

### Canonical deterministic run

| Step, IST | Event and expected backend result |
| --- | --- |
| 13:20 | Cancel the 14:00–15:00 lab booking. Existing policy has the eligible group active at 2,400 W. Keep the 15:00–15:30 prep for the next class. |
| 13:25 | Under the new timetable, a verified mapping and fresh evidence support **Review advisory**, conditional on a new vacancy and policy check at 14:00. If permitted, four 15-minute slots at 400 W standby replace 2,400 W active. Both plans keep two active prep slots. |
| 14:00–15:30 | Within this group and horizon, current plan 3,600 Wh. Proposed plan 1,600 Wh. Modeled difference 2,000 Wh, 55.6% of the eligible baseline only. Essential network, ventilation and required lighting are outside this displayed group calculation and stay protected. |
| 13:28, alternate branch | Before approval, restore the 14:00 class and its 13:30 prep. Persist the booking and invalidate the old advisory immediately. Recompute the episode and return **Hold**, no standby, zero eligible kWh, reason and audit reference. Attempting an old approval produces a conflict with no approval side effect. |
| Separate approval replay | Reset into a fresh run ID, retain history, advance the scenario clock, provide fresh 14:00 vacancy evidence, recompute/revalidate the current version and accept or decline the advisory. Approval records an operational intent. Facility authority and equipment control stay outside the app. |

The numbers are expected assertions derived from assumed power in the fixture, never UI constants. Changing active power to 2,000 W with all other assumptions unchanged must produce 3.0 versus 1.4 kWh and 1.6 kWh difference. Extra scenarios inject unexpected presence, stale or absent vacancy, and protected work or equipment. The scheduled class, efficient no-op case and infeasible case stay visible in benchmark evidence.

## C. Technical architecture

```mermaid
flowchart LR
  S[Versioned public meter or seeded campus data] --> I[Validate schema, scope, units and known-at]
  I --> A[(Immutable snapshot and source versions)]
  A --> F[24-hour current-policy forecast]
  A --> C[Eligibility and protected service evidence]
  F --> C
  C --> O[CP-SAT candidate schedules]
  A --> V[Independent service validator]
  O --> V
  V --> P[Version-checked publish advisory or Hold]
  P --> U[FastAPI, Jinja and HTMX operator interface]
  U --> T[(SQLite decision and audit transaction)]
  R[Booking, occupancy or policy revision] --> T
  T --> A
  T --> H[Decision history and verification status]
```

**Stack.** Python 3.12, pandas, LightGBM and scikit-learn, OR-Tools CP-SAT, FastAPI/Pydantic, Jinja/HTMX, CSS and small vendored chart assets, SQLite WAL and pytest. The existing stack supports the deliverable and keeps server-rendered HTML and API on one origin. A SPA would increase build, integration and deployment work. A minimal Jinja page with form posts is the emergency UI. Use seasonal fallback openly if LightGBM fails evidence or platform gates. If genuine CP-SAT cannot be run, report the release as incomplete and retain a validated rules-based engineering preview. [CP-SAT docs](https://developers.google.com/optimization/cp/cp_solver/) · [LightGBM docs](https://lightgbm.readthedocs.io/en/latest/Parameters.html)

### Native feasibility verified

The disposable Python 3.12.13 ARM64 environment passed OR-Tools 9.15.6755 toy solves at 1,600 Wh with standby and 3,600 Wh under a fully protected replacement case. A real LightGBM 4.7.0 fit/predict passed with command-scoped access to LLVM OpenMP from scikit-learn 1.10.0. Plain LightGBM import failed without OpenMP on this Mac. Ridge, FastAPI 0.167.0 TestClient, Jinja2 3.1.6 and SQLite WAL passed. pandas 3.1.2, Uvicorn 0.56.0, pytest 9.2.0 and HTTPX 0.29.0 installed in the probe environment. HTTPX emitted a compatibility deprecation warning on the TestClient path. Pin the tested combinations only after a clean smoke and choose Linux libgomp or a documented macOS OpenMP runtime. The scoped macOS test used the venv’s sklearn/.dylibs as the command-level library path. Default shell DNS failed for raw.githubusercontent.com and PyPI. An approved network fetch succeeded. All probe artifacts are disposable under /private/tmp/labshift-mission03-check. These are feasibility checks. Application verification starts after build approval. [OR-Tools release](https://pypi.org/project/ortools/9.15.6755/) · [LightGBM installation](https://lightgbm.readthedocs.io/en/latest/Installation-Guide.html)

### Shared data contract and storage

Use Pydantic models with explicit ranges and an additive schema version. Store UTC ISO timestamps, project to IST, use [start,end) intervals, and drive freshness and expiry off an injectable scenario clock. Public lane retains its native grain. Represent absent, zero, stale, contradictory and invalid distinctly. Reject cross-site group mapping, overlapping meter scopes used for totals, duplicate versions with conflicting payloads, negative draw and unknown units. Each event records stable source/entity ID, revision, known_at, occurred_at, site/room, data origin and quality flags. Pin fixture seed and checksum. [Data dictionary](docs/DATA_STRATEGY.md#schema)

| Data family | P0 payload |
| --- | --- |
| Equipment/registry | Site → building → room → group. Eligible mode list, W per mode, initial mode, safe timing, meter mapping and policy version. Record authorized, assumed or simulated provenance. |
| Five feeds | Booking and revision, aggregate occupied/vacant/unknown plus age, equipment state and required workload, interval Wh or typed native readings, issued weather fields with target and issue timestamps. |
| Snapshot and run | Source versions, cutoff, fixture ID, run ID, feature/model version, forecast origin and Wh/slot, solver status, run duration and objective bound. |
| Recommendation and audit | Stable run/room key, recommendation ID and version, policy/booking epoch, expiry, baseline and plan, units and scope, validation checks/reasons, status, actor role, event and before/after version. |
| Verification | Linked decision plus observed or simulated post-state and adjusted baseline method. Pending when any required observation, attribution or service check is missing. |

Keep a compact schema: scenario run/current epoch, event log, immutable snapshots/results, recommendations, decision events and idempotency records. Store bounded forecast/plan arrays as structured JSON in a versioned record. All write operations return a current version, typed reason and audit ID when applicable.

### Forecast and eligibility

Build two evidence lanes, each with its own model artifact. Use direct multi-horizon rows (1–24 hours on external hourly meters, 1–96 15-minute slots for campus). Inputs include hour/day, horizon, origin-known 1/24/168-hour lags for hourly data or equivalent at 15 minutes, past-only rolling features, and published schedule/weather vintages where available. An observed lag indexed at the target can only be used when its timestamp is available at issue time. Never feed a later booking revision, actual future occupancy, or future observed weather into earlier origins. For real meter data with no forecast vintages, omit weather from the model and record why. In campus simulation the planned operating states and stored weather forecast vintages are known at issue time. Use actual LightGBM inference to populate the chart. Store version, horizon, feature schema and model SHA. Quantiles/calibration are P1.

Calculate candidates from contiguous eligible asset/slot intervals with permitted alternative state, mapped power, booking/occupancy evidence and a service-equivalent alternative. An anomaly is an unexplained forecast residual. Unknown data stays unknown. Use positive scoped W·minute difference and a configurable threshold, preserve signed deltas in evidence, and avoid overlapping group/slot totals. Forecast estimates timing and expected scale. A policy and validator determine service eligibility independently of forecast accuracy. [Forecast design](docs/FORECASTING_DESIGN.md)

### Optimization and independent validation

For each allowed group g and 15-minute slot t, use binary x(g,t): 1 active, 0 approved standby. Set x=1 or fix the designated policy state when booked, in readiness, occupied or unknown, on a protected workload, or under override. Preserve essential/noncontrollable groups, prior state, minimum on/off runs, transitions and horizon tail. Make transition indicators faithful in both directions and use startup W·min when relevant. Objective per group is **Σ [15 × (Pstandby + x × (Pactive − Pstandby)) + start cost]** in integer W·min. Divide by 60,000 for kWh. Minimize energy, then minimize switching within the chosen energy objective when budget allows. Keep tariff, movable jobs and peak objectives out of P0 unless already modeled and verified under the freeze. Matching baseline and alternative share affected assets, intervals and service. Unknown or infeasible solver output with no validated beneficial incumbent yields Hold. If the existing policy itself fails a constraint, escalate and provide the reason. Target five-second cap, one reproducible worker and recorded actual runtime. [Formulation](docs/OPTIMIZATION_DESIGN.md)

Implement `validate(snapshot, plan, policy, now)` without importing the solver’s masks, constraint builders or feasibility flags. Independently reconstruct the booking/prep windows from revisions and lead time, re-evaluate occupancy/override freshness and eligible states, and walk transitions and horizon carryover. Check full plan coverage, expected power/units, mapping, IDs and unchanged protected groups. Return `passed`, per-check result, violated group/interval, source/policy revisions, validation timestamp and reason code. Shared domain types and canonical units are allowed. Prove independence by deliberately giving the validator an invalid standby during prep or protected work. A conditional future plan is a separate result class. It may be computed when current vacancy evidence is fresh and the booking and equipment policy permit it, under the explicit assumption that vacancy is re-confirmed at the proposed start. Stale or unknown current evidence yields Hold. A future conditional slot never authorizes any immediate change.

### Lifecycle and concrete endpoints

The dashboard reads **Pending compute**, **Review advisory**, **Hold**, **Approved advisory**, **Declined**, **Expired** and **Invalidated**. An advisory row has a version, scope epoch and expiry. A decision/booking mutator authorizes scope, hashes the payload under an idempotency key and serializes in a short SQLite transaction. Same key and payload replays the original outcome. Same key with a different payload returns conflict. Discard older revisions and record their disposition. Accept a new relevant revision and expire the prior advisory in the same transaction. Publish a safe interim Hold/rechecking state. Solve outside the write transaction and publish only if the snapshot epoch and run ID still match. At approval use an independent freshness/eligibility recheck and conditional write against current epoch, version and expiry. Approval winning a race first remains historical and is superseded on conflicting update. Audit all committed transitions. A reset starts a new run namespace and never recycles active IDs or destroys prior decisions.

| Endpoint | Contract |
| --- | --- |
| `GET /healthz`, `GET /readyz` | Process liveness and dependency, model/fixture and DB readiness. |
| `GET /v1/runs/{run_id}` | Scoped projection with versions, provenance, forecast and same-window schedules, constraint evidence, kWh values and review details. |
| `POST /v1/scenarios/{scenario_id}/runs` | Operator creates/reset a seeded run and returns new run ID. Never mutates another operator’s run. |
| `POST /v1/runs/{run_id}/events` | Controlled fixture event or validated source batch, event ID, revision and scenario time. Validate, invalidate, start recompute, return current state or processing. |
| `POST /v1/recommendations/{id}/decision` | Approved advisory or decline with version, reason and idempotency key. 409 stale/conflict, 422 insufficient evidence, 403 wrong scope, 429 bounded compute queue. |
| `GET /v1/runs/{run_id}/audit` | Immutable, ordered transitions and verification status. Keep bad inputs and sensitive configuration out of exports. |

### Module ownership and integration

Create `app/` entrypoint and templates, `domain/` shared types plus fixture/policy contracts, `services/` ingest/forecast/decision/validator, `bench/`, `tests/`, `fixtures/` and release metadata under the project only after approval. Data owns fixtures and schema, Forecast owns feature/metrics code and manifest outputs, Solver owns optimizer and validator, App/Release owns HTTP, state, templates and deployment. App and Data pair on event persistence. The integrator alone changes shared contracts, dependencies and main. Use one private branch per workstream once a private repo is approved, or nonoverlapping local directories with one integrator if Git access is unavailable. Take checkpoint snapshots at M1/M4/M6 and keep a verified release artifact and DB backup. Pin dependency versions after native smoke and commit hashes, config example and allowlisted fixtures only. Keep raw downloads, state, credentials, caches and model scratch out of source control. Build a release from an exact revision or local artifact hash.

## D. Data, evaluation and impact

### Data to use

**Forecast evidence.** Use the downloaded [DOE BuildingsBench v2.0.0 BDG2 Bear 2016 file](https://oedi-data-lake.s3.us-west-2.amazonaws.com/buildings-bench/v2.0.0/BuildingsBench/BDG-2/Bear_clean%3D2016.csv), **4,945,306 bytes**, SHA-256 **b67d16a8ccdccc13aabf8228dd2b1b96b8fdbda75c2933646f68de12c04c160a**. The CSV contains a timestamp and 78 meter columns. The fixed columns are Bear_education_Lidia, Bear_education_Lewis and Bear_education_Darrell. Each has 8,784 contiguous, finite positive hourly kWh values. Their values match the alternate DOE with-outliers variant. The timestamp grid is source-native and naive. Use it at hourly grain and keep any eventual timezone assignment metadata-backed. This is cleaned observed building data. Keep datasets out of Git, credit upstream authors and retain the CC BY-SA 4.0 attribution and terms where applicable. Verify any redistribution permission separately. [Dataset access and format](https://github.com/NatLabRockies/BuildingsBench/blob/main/docs/getting_started.md) · [BDG2 author repository and license](https://github.com/buds-lab/building-data-genome-project-2/blob/master/LICENSE)

**Alternates.** Full BDG2 cleaned electricity is about 167 MiB as a Git LFS object. The smaller verified DOE object avoids it. ASHRAE GEPIII overlaps BDG2 and requires its own access and terms. HKUST offers campus-domain evidence only after per-meter extraction and native-grain validation. The UCI Appliances dataset is an observed 10-minute domestic appliance-load fallback if the verified DOE cache and download route both fail. It tests forecast mechanics with narrower external validity. UCI Occupancy can test aggregate proxies only. [ASHRAE data](https://www.kaggle.com/competitions/ashrae-energy-prediction/data) · [HKUST data](https://www.nature.com/articles/s41597-024-04106-1) · [UCI Appliances](https://archive.ics.uci.edu/dataset/374/appliances+energy+prediction)

**Campus replay.** Generate 8 calendar weeks at 15-minute resolution (5,376 slots per room), one building and one focal lab with protected load and a standby-eligible workstation group. Add a second room as P1 if released. Freeze 5/1/2 weeks for train/validation/test and 24-hour guard bands by target time. Seed normal week, exam/holiday, schedule revisions, background jobs, sensor uncertainty and deliberately different held-out dropout/event patterns. Keep real latent occupancy distinct from what the engine sees. Simulate electricity from equipment W × slot duration, essential base, and optional weather-sensitive load plus bounded error. Make time-correlated weather and separately dated forecast vintages. Store the 90-minute canonical fixture separately from model training and use explicit room/equipment IDs in both. Hold on stale or unsafe operational inputs. Log source type **observed external**, **simulated**, **assumed rating**, **derived**, or **predicted** on each displayed value.

**Campus pilot.** No local source or facility permission is established. Future site diagnostics require approved meter-to-equipment coverage, read-only extracts, room booking revisions, policy, aggregate freshness and actual electricity. Never join a real public meter to a synthetic campus schedule and then attribute a real intervention. [Data strategy and access request](docs/DATA_STRATEGY.md)

### Benchmarks and release metrics

- **Forecasting.** Freeze code, feature contract, origins every day, horizon, chronological splits and missing rules before held-out scoring. Use half-open target windows on the frozen hourly source grid: train 6 June–1 August 2016, validation 2–16 August, held-out test 17–31 August, with 24-hour buffers and origin-coverage counts. Preserve prior data for legitimate lags. Include only origins whose entire target horizon falls in the declared split. Compare previous-day, seasonal weekly, median by time and Ridge to LightGBM on common origins and targets. Report MAE, RMSE and WAPE only with positive denominator. For calibrated quantiles add coverage and pinball loss. Report the winning baseline if applicable. Keep public and simulated results in separately identified rows.
- **Candidate detection.** Run independently labeled eligible, protected, anomalous and uncertain fixture episodes. Report precision, recall, F1, false-positive rate, median lead time and abstention counts where meaningful. Accepted opportunity = eligible mapping and defensible positive joint delta. Use an efficient normal policy and no-op cases in the mix.
- **Optimization and safety.** Compare current fixed policy, timetable rule, occupancy rule, and guarded optimized plan under identical allowed actions, service minima, exogenous events and accounting. Report ties, coverage, no-op/hold reasons, signed kWh, violations by class, stale-approval conflicts and runtimes. Compare forecast contribution through an ablation with the same solver. Use an exhaustive tiny-case oracle and a forged-plan check before broader benchmarks.
- **Product performance.** Report median and p95 with sample count for forecast/API/solver/scenario/expiry actions, hardware and config. Prior internal targets are 10% MAE improvement, candidate precision ≥0.85 and recall ≥0.70, median 30-minute lead for detected eligible episodes, nominal 80% interval coverage 75–90% if shown, cached view p95 under one second, and solver ≤5 seconds for 10 groups × 96 slots. Treat these as targets. **Gate** zero hard modeled violations and zero accepted stale approvals in the declared tests, even if other targets are missed.
- **Reproduction.** Save one machine-readable result file and one short judge-readable summary from the same run. Include data hashes, fixture seeds, split boundaries, trial IDs, comparator, source types, version, package pins, status/metrics, failures, runtime device and the one rerun command. Rehearse rerun on a second machine or target host. [Benchmark specification](evaluation/BENCHMARK_PLAN.md)

### Accounting and verification

Compute both schedules by summing unique equipment × interval Wh over one boundary, including affected prep, startup, carryover and rebound where modeled. The canonical fixture excludes transition draw as an explicit assumption. If a meter sees fixed plus controllable load, retain the fixed contribution and replace the current modeled group term once. Reconcile the map and hold on an implausible residual. Store actual or simulated observed kWh apart from counterfactual and forecast. Express reduction as signed Δ divided by positive baseline. Multiply eligible kWh by tariff and emissions factor only if the UI carries the documented source and assumption. Use kWh only if the inputs are unknown. Time-of-use and billed demand need the actual tariff and compare full matched windows. Use a distinct **pending measurement**, **simulated verification** or **site-verified** result and no campus-wide annualization without field evidence. [Impact model](evaluation/IMPACT_MODEL.md)

## E. Product experience

Keep three main views and one evidence view. Build the canonical interaction before adding navigation.

| View | Data, interaction and acceptance |
| --- | --- |
| **Operations** | Latest run, status and source age, upcoming booking changes, native-unit 24-hour forecast with baseline or historical overlay, opportunity list. Default to Teaching Lab A. Empty/invalid data retain a clear Hold reason with no speculative metric. |
| **Decision** | Same axis for booking, preparation and current/proposed equipment states. One reconciled zero-based energy comparison, visible units and assumed/observed source badge, eligibility checks, expiry/version and scoped approve/decline. Keyboard and text-equivalent timelines. No active controls for stale or unsafe state. |
| **Scenario lab** | Reset on a new run, cancel, rebook, inject presence, stale input or protected work. Send a real event and return server-computed reason, retained audit and current state. Show processing and safe conflict recovery. Keep one fixture selector. |
| **Evidence and audit** | Ordered input/version changes, validation check, decision and estimated/observed outcome. Toggle public forecast versus simulated policy benchmark with data boundary and denominators. Pilot reads remain pending until approved. Show a readable no-results state while scoring runs. |

Use a light neutral workspace and dark ink consistent with the existing design notes, slate current plan, blue forecast, teal feasible action, amber Hold and red invalidation, all with text labels. Use 15-minute or native time ticks, contrast, tabular numerals, no remote font/API dependency, responsive table fallback and meaningful errors. Show one dominant comparison and the relevant constraint. A later 2D room grid can mirror real backend state. Geometry work is outside the critical path. [Design system](design/DESIGN_SYSTEM.md) · [Operator workflows](design/USER_WORKFLOWS.md)

## F. Execution and deployment

**Time budget.** User confirmed the submission date is Saturday, 12 December, IST. The hour and live slot are open. Choose the 5-hour plan on approval, with the 3-hour stop line delivering a candidate or an explicit failure report tonight. If approved at 19:30 IST on 11 December, the rescue freeze is 21:50, local rehearsal starts about 22:15 and the rescue package is due 22:30. The standard freeze is 23:00 and the standard package is due 00:30 on 12 December. These are provisional team milestones. Use the 8-hour extension only after confirming the actual cutoff and preserving a releasable package. Keep the early 12 December window for organizer checks, a final rerun and upload buffer.

| Build clock from approval | Critical sequence | Freeze and release |
| --- | --- | --- |
| **3 hours, rescue** | 0–20 min contract, wheel/data/host smoke. 20–75 engines and one screen in parallel. 75–110 persisted cancellation → Hold. 110–140 held-out forecast, replay and critical tests. | Freeze +140 min. +140–165 deploy if already approved or validate permitted local/online share. +165–180 reset twice, rehearse, package and disclose gaps. |
| **5 hours, standard** | 0–30 contract and artifact seed. 30–115 parallel engines/lifecycle/UI. 115–165 integration. 165–210 harden and complete benchmark evidence. | Freeze +210 min. +210–245 tests and deploy. +245–275 cold start/restart and second browser/network. +275–300 rehearsal and release package. |
| **8 hours, extended** | 0–30 foundation. 30–140 module work. 140–210 P0 integration. 210–330 add at most one verified P1 and larger evidence suite. | Freeze +330 min. +330–390 test and deploy. +390–450 cross-device smoke, restart/race and approved fallback capture. +450–480 final buffer and package. |

**Four roles, assignment pending.** A owns input registry, source imports and scenarios. B owns forecast, baselines and benchmark manifest. C owns CP-SAT and the independent validator. D owns the app and release, with A pairing on revision persistence while C builds the solver. B and C run comparative checks while D deploys. One integrator updates contracts after joint review. Critical path is **versioned fixtures → engine outputs → independent validation → transactional decision and revision → interactive run → proof and deployment**. Public forecast acquisition, UI shell and host compatibility run in parallel with the contract. Cut P1, view polish and room count first. Detailed task gates, estimated effort, tests and owners are in the [live build tracker](BUILD_TRACKER.md).

### Deployment choice and reliability

Preferred hosted path is **one approved Linux service with HTTPS and a persistent SQLite volume**, one Uvicorn worker, bounded solver/ML threads, ready checks and a preloaded image. An approved team VM or Render Docker service with a paid persistent disk can support this architecture. Provisioning, costs, visibility permissions and credentials need team confirmation. Render free services spin down and lose local SQLite writes, so they cannot be used to prove restart persistence. Keep pinned Python wheels, Linux libgomp for LightGBM where needed, static assets and fixture/model manifest in the image. Use a conservative planning target of 1 vCPU/1 GiB and measure actual startup, RSS and response before choosing final resource size. Mount `LABSHIFT_DB_PATH` outside ephemeral layers, bind to the assigned PORT, run readiness before opening traffic, and keep verified release/rollback versions. [Render Docker docs](https://render.com/docs/docker) · [Persistent disks](https://render.com/docs/disks) · [Free service limits](https://render.com/docs/free)

Preferred **immediate evaluation** path with no approved host is the same locally runnable build, browser on loopback and live Meet screen share if the team’s round instructions permit it. Prepare a read-only or isolated demo if a URL is required, use only synthetic fixtures and authorized aggregate results, and keep mutating actions operator-scoped. No live electrical access. Test from a second browser/network, cold-start, restart persistence and a double reset. Keep a short authentic recording as a fallback only if permitted, clearly labeled with build ID and data origin. Do not replace a required URL or working demo with a video without organizer permission.

### Critical release acceptance

All cases run against the same domain contracts and use replay clocks. The [20-case acceptance matrix](planning/MISSION03_ACCEPTANCE_MATRIX.md) specifies input, engine and audit expectations. Non-release cases may remain queued if the existing workflow is sound and the limitation is visible.

| Case | Must observe before release |
| --- | --- |
| Normal class, canonical cancellation and rebooking | Normal protection. Cancellation independently checks 3.6/1.6/2.0 kWh. Rebooking updates epoch, locks 13:30 preparation and 14:00 class, withdraws standby and shows zero eligible kWh. History preserves both states. |
| Unexpected or absent/stale occupancy, protected group or workload | Plan refuses standby for the affected slot/group. Reason and safe alternative or Hold appear. Direct forged standby fails the independent check. |
| Meter missing or bad units/rating/mapping; weather stale | Input error or explicit forecast fallback. No on-site attribution from missing map. Invalid draw quarantined. Stale noncritical weather alone may degrade forecasts while policy decides eligibility. |
| Infeasible, timeout or efficient baseline | No invalid schedule enters review. Current valid policy retained or conflict escalated. No-work no-op included. |
| Conflicting booking, overlap and energy perturbation | Protect overlapping service windows. No double counting. Changing to 2,000 W yields the recalculated values above. |
| Duplicate/out-of-order events and stale approve/solve races | Idempotent result, no duplicate decision, older revisions cannot roll back scope. Exactly one durable outcome per retry key. A stale solve cannot overwrite Hold. |
| Reset, restart and environment | Two runs match scoped values and differ in IDs. Restart continuity on target disk. Endpoint/UI reflect actual persisted output. Invalid scope blocked. Browser focus, errors and no nonlocal dependency on the judge path. |

## G. Competition readiness

| PS09 criterion | Module and visible demo | Evidence and acceptance | State |
| --- | --- | --- | --- |
| Technical implementation 25% | Ingest, forecast, CP-SAT and independent validator | All five schemas, rerunnable held-out scores, constrained plan and direct invalid-plan rejection | Specified, needs build and proof |
| Innovation 20% | Revision-aware lifecycle and operator compare | Actual rebook → invalidate → stale approve 409 → Hold, with retained events | Specified, needs persistence and race test |
| Business/user impact 20% | Scoped kWh, comparable rules, pilot pathway | Computed canonical/perturbed examples, guard-matched policy comparison, evidence boundary and operator walkthrough | Illustrative proof only |
| Problem understanding 15% | Lab coordinator/facilities roles, booking/prep sources | Reviewer reads decision and protected requirement in first 30 seconds, operator goal and assumptions inspectable | Design verified against deck, user proof pending |
| Responsible AI/security/privacy 10% | Aggregate and scoped inputs, rights, safe actions | Hold on unknown occupancy, auth boundary, no unreviewed actuation, target tests pass | Planned safeguards |
| Demo/scalability 10% | Replay/reset, health and deployment, one-to-many room schema | Two clean resets, second-browser run, recorded native resource/runtime limits and separate scale target | Source materials ready, app and host pending |

### Demo cuts and skeptical questions

- **60 seconds.** 0–10 orient to lab, 10–30 cancel and compare the computed plans and readiness, 30–48 restore booking and show new Hold, 48–60 open audit and name the evidence lanes.
- **3 minutes.** Open with that same decision. Add the 24-hour forecast and source labels in the next 35 seconds, the solver and actual validator result in 30 seconds, the late-booking reversal and stale approval in 35 seconds, and end with genuine metrics, limitations and pilot.
- **5 minutes.** Run normal/cancel/rebook first, then reset and show one failure scenario, compare strong rule and forecast baselines, end with repeatability, operator authority and follow-up measurement.
- **Extended.** Inspect event versions and proof, deliberately change power draw, show validator rejection and explain data leakage prevention and site/pilot gates.

Use the existing [47-question judge Q&A](presentation/JUDGE_QA.md) and refresh each answer claiming a run, score, measured saving or deployment only after its gate. Highest-priority challenges are “why not sleep timers?”, “is the forecast genuinely trained?”, “what data is local?”, “what happens with an unsafe solver result?”, “what does approval authorize?”, “can an old plan still commit?”, and “how do we reproduce the result?”. Anchor answers in same-input comparator outcomes, model/fixture manifests, validator test, state version conflict and actual demo. Keep a null or negative result visible.

### Pre-build red team and decision deadlines

| Risk (likelihood/severity) | Detection and prevention | Fallback · owner · decision |
| --- | --- | --- |
| **1. Data source fails or too large (H/H)** | Fetch one small licensed file, inspect units, continuity and hashes before training. | Small verified real fallback, clearly narrower domain · A/B · M1 |
| **2. Native wheel/OpenMP fails (H/H)** | CP-SAT and LightGBM smoke on Python 3.12 and target Linux before feature work. | Verified CP-SAT, labeled Ridge or seasonal if necessary and disclose LightGBM gap · B/C · +20 min |
| **3. Integration or scope overruns (H/H)** | One fixture/API at M1, one end-to-end at M4, monitor burn. | Cut P1 and secondary pages, keep app plus benchmark · D · +110 rescue / +165 standard |
| **4. Unsafe approval or false validator confidence (M/critical)** | Forge invalid plan, race booking/approval/publication, log all outcomes. | Block affected approvals and disclose incomplete release until fixed · C/D · M6 |
| **5. Deadline or hosting instructions differ (H/critical)** | Lead checks invite/portal; verify access and cold start from second device. | Permitted local Meet screen share or approved existing host; prepare both lanes · D/lead · M1 and M7 |
| Forecast leakage or underperformance (M/H) | Feature timestamps, time-split, identical horizons, honest baselines. | Fix cutoff or serve strongest valid reference, show metrics · B · M6 |
| Invalid kWh or double-counting (M/H) | Hand oracle, changed-power test, shared boundary, startup and protected load checks. | Show only bounded eligible example and Hold uncertain claims · A/C · M4 |
| Solver no-op/timeouts (M/H) | Include no-benefit/timeout cases and record metadata. | Valid next-step Hold or escalate conflict, preserve data · C · M4 |
| Source claims, privacy or dissemination mismatch (M/critical) | Label observed/simulated/assumed and inspect organizer terms and sharing scope. | Keep work private, scrub demo assets, share through authorized path only · D/lead · M7 |
| Demo breaks or benchmark unreproducible (M/H) | Pin inputs/versions and two clean runs offline/online. Test recoverable error-state. | Verified local artifact and permitted genuine recording, label any missing proof · B/D · M7 |

**Submission packet on confirmation.** Private repo or approved artifact, setup/reproduce instructions, release hash and dependency manifest, actual result report and evidence boundaries, hosted URL only if required and verified, video only if requested/permitted, deck and concise known limitations. Check access from the judge perspective, correct problem/roster, actual portal receipt and time zone. A team member handles the applicable external filing after authorization.

## H. Immediate next action and definition of done

**First implementation milestone after approval, M1.** Set up one isolated locked Python 3.12 environment and one private application root, verify CP-SAT/ML/FastAPI/SQLite, create the shared schema and canonical synthetic fixture with all five inputs plus two revision branches, and freeze public forecast selection. The first gate is a successful validated snapshot and expected power/scope oracle with bad-input fixtures, paired with a second-device/host preflight record. Timebox to 20 minutes in rescue and 30 in standard. Do not proceed in parallel on incompatible schemas.

**Release only after** the five feeds validate, actual forecast and held-out metrics reproduce, CP-SAT and independent checker compute and reject unsafe plans, approval and rebooking are persisted with tested races, all prototype values are backend-driven, calculated savings are independently checked, all designated critical tests pass, and a reset/restart/live demo works under the permitted access path. Keep benchmark and service claims scoped. The [tracker](BUILD_TRACKER.md) holds the current gate outcomes.

**Team decisions.** Approval to begin M1 and the 5-hour plan. Role allocation and availability. Exact 12 December submission time and live instructions. Authorized private hosting/repository route, permissions and budget if applicable. Normalize any Round 2 requirements that differ from published PS09 before external release.
