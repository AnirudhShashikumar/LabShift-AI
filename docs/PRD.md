# LabShift Energy product requirements

**User:** campus facilities manager. **Pilot boundary:** one building, initially 2–4 teaching labs with an agreed meter boundary and whitelisted loads. The proposition is one decision every shift: which loads can be responsibly deferred or stopped and why?

| Priority / feature | Inputs and outcome | Acceptance and verification | Owner effort / risk |
| --- | --- | --- | --- |
| P0 F1 Ingest and align | Five streams, registry and quality records produce a versioned snapshot. | Unknown and measured zero remain distinct. No timestamp leakage. Rerun is idempotent. Review imports and failure fixture. | Data 1.5–2.5 days / high |
| P0 F2 Forecast | Issue-time 24 h current-policy kWh forecasts with calibrated ranges. | Compare with seasonal and regression baselines. Show fallback and missing data status. | Models 2–3 days / high |
| P0 F3 Identify waste | Label admissible episodes and separate anomalies. | Each eligible episode has mapped evidence, protected-service check, interval, uncertainty and actionable benefit. | Data/models 1–2 days / high |
| P0 F4 Optimize schedules | Jointly plan protected lab load states and explicit flexible jobs. | Feasible paired comparison, zero committed-plan hard violations and a no-solution hold. | Solver 2–3 days / high |
| P0 F5 Dashboard | Queue, time chart and before/after plan, decision record. | Operator finds, reviews, approves or declines one recommendation with keyboard and perceives the current evidence status. | Product 2–3 days / medium |
| P1 F6 Evidence and recheck | Provenance, assumption versions, expiry, rejection reasons, follow-up meter view. | Refresh during review invalidates the stale proposal. Audit has who/when/why and conserved decision state. | Solver/product 1–2 days / high |
| P1 F7 Benchmarks | External hourly forecasts and separately labeled paired intervention replay. | Compare fair baselines, publish all runs in a private reviewer-approved workspace, include error and zero-output cases. | All 2–3 days / high |
| P2 F8 Scenario explorer and authorized import | Multiple actions and a read-only connector if provided. | Only after P0/P1 pass and an approved source exists. | Data/product 1–2 days / medium |
| P3 F9 Deferred | Full autonomous control, image/identity sensing, 3D, predictive maintenance and enterprise multi-campus scheduling. | Future authorization, integration and evidence required. | Outside competition MVP |

Functional measures come from [benchmarking](../evaluation/BENCHMARK_PLAN.md). User experience and desktop baseline are documented in [workflows](../design/USER_WORKFLOWS.md). Timing is person-days after authorization. Owners are roles awaiting team mapping.
