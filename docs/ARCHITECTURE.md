# LabShift Energy architecture and interface specification

## Mission 07 demo ownership

In isolated hosting, the same-origin configuration response issues a signed session cookie. Every run has an immutable owner field. Current-run queries filter by owner and direct run reads, history and mutations check ownership before reaching the existing transaction and validation logic. Reset is append-only. Existing rows migrate as unowned and remain accessible from the shared local mode. The model cache and native Python worker remain shared. [Runtime and acceptance](DEPLOYMENT.md#isolated-judging-mode)

## Mission 06 decision pipeline

The replay forecast selects a method using chronological simulated validation per room, then estimates an error range from a subsequent calibration window. Reconciliation replaces the model reference equipment energy once per room with the known current plan. Reconciled room demand prioritizes reviewable opportunities. In Coordinated demand, the same unreconciled room forecasts provide background for the solver by subtracting reference equipment from each room's predicted load.

CP-SAT first minimizes controllable-group kWh while honoring service and the startup cap. Given an energy optimum and time remaining, it fixes that energy and minimizes the highest all-modeled-lab 15-minute average demand. Mode changes break remaining ties. The UI makes proof status and interval scope explicit. With incomplete aligned forecasts, the coordinated objective uses equipment demand only. The independent validator reconstructs service, observations, approved operating modes and the circuit limit from the original snapshot. Approval and invalidation continue to use the same scoped revision checks. [Scheduler](../labshift/engine.py) · [Demand tally](../labshift/demand.py) · [Comparison](../evidence/optimization_mission06.json)

## Mission 05 implementation

FastAPI serves the nine-view console and the JSON API from the same origin. The modular monolith runs locally with SQLite WAL and pinned Python 3.12 dependencies. The design below this section records the original proposal.

| Layer | Runtime contract |
| --- | --- |
| Campus intake | Versioned booking commands, guarded resource workflows, aggregate observations, equipment state and interval meter reports enter through the FastAPI run API. The backend applies the commands. Replay buttons use the same pipeline. |
| Authoritative state | SQLite stores the run snapshot, campus state, event records, command receipts, advisory history and verification linkage. A write transaction checks revisions and commits changes. Booking and occupancy feed the timetable, twin and solver from the same run. |
| Change scope | A relevant change advances the energy epoch and queues recomputation. Context-only updates advance `change_id` so the console can refresh without invalidating a plan. A solver result can publish only for the active epoch. Context writes that occur during a solve survive publication. |
| Intelligence | Room forecast produces 96 quarter-hour predictions. Issue-time source checks select the forecast or seasonal fallback. Candidate rules feed constrained CP-SAT. The independent validator checks both the service requirements and shared startup circuit. |
| Advisory | Review requires the current recommendation ID and epoch and fresh start-of-window vacancy. New bookings, positive presence, stale data or protected equipment can invalidate the advisory or produce Hold. Decisions and invalidations stay in history. |
| Meter evidence | An approved snapshot fixes the comparison baseline. Simulated meter evidence requires matching scope and completed interval coverage before computing a readback difference. An approval and a readback are separate events. |
| Hardware boundary | Synthetic and replay modes are labeled. Optional OpenCV reads a preselected authorized local clip and emits aggregate counts. The application stores no frames, offers no live camera route and issues no hardware commands. |
| Runtime | Default loopback, persistent local DB, liveness and storage readiness endpoints. Controlled hosting adds exact Host checks, same-origin writes and a shared operator key. It requires an HTTPS access boundary and durable storage. |

[Architecture entry points](../labshift/app.py) · [Operations](../labshift/operations.py) · [Store](../labshift/store.py) · [Deployment](../README.md#runtime-and-controlled-hosting)

Proposed local-first modular monolith. The app is a read-only decision layer plus a workflow audit log. The operator may export an approved advisory for manual handling in authorized facility processes. The architecture has no device command path.

## Context and component flow

```mermaid
flowchart LR
  A[Timetable and aggregate room signal] --> B[Versioned CSV adapters]
  C[Equipment map and native electricity intervals] --> B
  D[Weather forecasts and policy registry] --> B
  B --> E[Validate, align and snapshot]
  E --> F[(Local data and provenance)]
  F --> G[As-of features and load forecast]
  F --> H[Service rules and equipment state]
  G --> I[Waste candidate and scenario evidence]
  H --> I
  I --> J[Discrete scheduler]
  H --> J
  J --> K[Independent feasibility validator]
  K --> L[Operator review dashboard]
  M[Facilities manager / lab coordinator] --> L
  L --> N[(Decision and verification audit)]
```

Data flow is source → staging → reject or immutable snapshot → as-of features → model run → candidate episode → baseline/alternative → validator → recommendation. Raw and derived stores are tenant-scoped. The deployment is operator browser → local HTTPS or loopback app → single worker plus local file-backed storage. Later installs may split a worker and managed SQL behind campus identity and network policy. There is a single site-level job lock, a time budget and deterministic fallback. Model/replay artifacts are portable with no provider keys.

```mermaid
sequenceDiagram
  participant R as Registry and event store
  participant F as Forecast worker
  participant S as Scheduler and validator
  participant UI as Operator dashboard
  R->>F: Immutable snapshot, source cutoffs
  F->>S: Current-policy forecast and model metadata
  R->>S: Protected services and latest schedule state
  S->>S: Compare plans; independently check constraints
  S->>UI: Proposal or hold, evidence and expiry
  UI->>R: Approve or decline with proposal version
  R->>S: Recheck current epoch and safety
  S-->>UI: Persist decision or return stale conflict
```

## Future repository layout and persistence

Use `app/` for views, `services/ingest`, `services/forecast`, `services/decision`, and `services/audit` for policies. Use `schemas/` for interface contracts, `bench/` for harness definitions, `tests/` for suites, `config/` for controlled site definitions and a private artifact folder for caches/models. Planning files stay in their current locations. Use table keys containing site scope, stable identifiers and version or time. `Site` has `Building` → `Room` → `AssetGroup`; `Meter` + `MeterAssetMapping` hold boundaries. `ScheduleEvent`, `OccupancyInterval`, `MeterInterval`, `EquipmentState`, `WeatherForecast`, `PolicyVersion` and `TariffVersion` share an interval/event provenance model. `InputSnapshot` references as-of source versions, `ForecastRun` references model and features, and `Plan` references snapshot and baseline. `Recommendation` identifies the plan and protected/affected assets. Append `DecisionEvent` and `MeasurementWindow`; preserve the original prediction and estimate when comparing actuals.

| Module | Interface and behavior | Failure/acceptance |
| --- | --- | --- |
| Ingest | Batch receives native schema version, source, site, time semantics and idempotency key. Responds with accepted/rejected counts and quality issues. | Reject cross-site joins, invalid intervals and incompatible meter grains. Retry has same accepted set. |
| Forecast | Input immutable snapshot and prediction origin. Outputs per-slot q10/q50/q90 kWh, fallback type, model version and freshness. | Missing target differs from zero. No future features. Low support triggers fallback/no forecast. |
| Waste evidence | Input verified mapping, service rules and forecasts. Output candidate, anomaly, protected or unknown with checked reason codes. | No claim from unexplained residual alone. |
| Optimize | Inputs model snapshot, horizon, site policy and current schedule. Output feasible plan, gap/status, impact bounds, validator and scope. | Return hold on timeout with no eligible incumbent, infeasible or contradictory facts. |
| Review | Read with site access. Write approvals/declines with version, role, reason, expiry and idempotency token. | Atomic compare-and-swap. Version or service change rejects stale approval. Retries never create duplicate actions. |
| Verify | Accept authorized readings and operator context after implementation. Output estimated delta and confidence separately from reported metered usage. | Missing measurement yields no verified savings. |

## Planned interface surface

Internal service contracts can back REST later. Version routes under `/v1`. `POST /imports` validates a dry-run or committed batch. `GET /sites/{site}/quality` returns source age and rejects. `POST /sites/{site}/runs` queues a reproducible forecast and plan. `GET /runs/{id}` returns status/intervals/versions. `GET /sites/{site}/recommendations` filters date, status and building. `GET /recommendations/{id}` returns baseline, alternative, uncertainty, protected service, evidence IDs, reason codes and expires_at. `POST /recommendations/{id}/decision` takes version, approve/decline, reason and idempotency key. `GET /recommendations/{id}/verification` reads metered baseline comparison status. Errors: 400 schema, 401 identity, 403 scope, 404 unknown resource, 409 conflict/expired, 422 unsafe inputs, 429 budget, 503 transient. Return typed reason and next safe action. Operator cannot change policy or act for another site.

## Stack and scope choices

| Layer | Recommended | Alternative and decision |
| --- | --- | --- |
| Data transformation | Python + Polars or pandas, columnar Parquet | SQL-only cleaner at scale, but source QC needs more flexible tests. Prefer pandas if team familiarity dominates. |
| State | SQLite WAL for decision records and local metadata | Postgres when concurrent multi-site pilots need mature identity and ops. DuckDB can profile Parquet without owning audit writes. |
| Forecast / solve | LightGBM and scikit-learn baselines, OR-Tools CP-SAT | Seasonal median fallback. MILP if later thermal physics needs continuous constraints. |
| App | FastAPI, Jinja/HTMX, accessible chart library with tabular alternative | Streamlit for a single-laptop fallback. React raises UI/API integration time. |
| Infrastructure | One local process plus bounded worker, reproducible environment manifest and local backups | Container later for operator repeatability. No cloud dependency for judged demo. |
| Authentication | Demo local workstation. Pilot existing OIDC, scoped roles and HTTPS | Implement after approval based on venue and campus policy. No shared pilot credentials. |
| Tests | pytest, deterministic scenario manifests, browser smoke and accessibility checks | Add load/replay tests before proposing scale. Avoid unnecessary live service dependencies. |

Validate runtime, package versions and dependency licenses before later development. OR-Tools solves integer models, so a unit conversion and validator are required. [CP-SAT docs](https://developers.google.com/optimization/cp/cp_solver/)

**Twin decision.** Level 1 asset and state representation is P0 with source timestamps and versioning. Level 2 interactive 2D scenario view is P2 after core measurements, with on-event or slot refresh and explicit stale states. Level 3 calibrated thermal simulation requires zone geometry, envelope, thermal response and sensors. Evaluate with external simulation only. No 3D rendering is needed for this lab decision.

**AI and IoT.** Use ML for prediction. Use typed reason codes, evidence and numeric calculations for explanations. An optional future grounded summary could consume only approved structured fields and pass number checking before display. No credentials, private notes or action tools belong in a text model. Use a software-only replay for the MVP. A certified read-only plug meter may add an authorized isolated bench comparison later. A full sensor rollout and live controls require approvals, integration, commissioning and a separate safety review. [Security](SECURITY.md) · [Data](DATA_STRATEGY.md)
