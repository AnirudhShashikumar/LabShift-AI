# Optimization and operating safeguards

## Formulation

Rolling 24-hour problem at native 15-minute grain, with a tail to honor required minimum-on/off and job deadlines. Use integer watt or Wh coefficients with documented rounding and revalidate displayed results in physical units. For authorized controllable asset group g and slot t, x(g,t) is binary enabled state and u(g,t) is a start indicator, with u ≥ x(g,t) − x(g,t−1). For movable job j use binary start y(j,t), exactly one eligible start, duration L(j), and prevent coincident jobs that exceed capacity. y can activate required x for all affected slots. Fixed/essential group power is a separate bounded exogenous load. Total slot Wh equals fixed Wh, enabled-group Wh, job Wh incremental to group base, and start Wh, avoiding meter/asset double counting. Peak is aggregate kW over the site billing window with native grouping. Add peak constraint only when a real limit or reviewed scenario defines it.

Reconcile the baseline forecast with the modeled whitelisted groups before scoring plans. For each coherent load scenario, derive fixed/unmodeled kW by subtracting the current-policy contribution of those groups and scheduled jobs from the baseline forecast. Reject inconsistent mappings or an implausible negative residual. In the alternative, add each modeled contribution back once using the solver’s choices. Use a conservative load scenario for a real peak limit and compare paired alternative and baseline under the same exogenous inputs. An uncertain occupancy window stays protected in every case.

Solve lexicographically after feasibility: minimize energy or a verified time-varying energy cost, with optional demand term tied to the billed peak and a specified comparable boundary. Second pass minimize manual interventions and start/stop churn among primary optima, with stable tie-breaking. The fallback profile keeps site schedule unchanged whenever valid. Show infeasibility if even the current schedule conflicts with confirmed requirements. Fixed service, protected occupancy, readiness and safety are hard constraints.

| Hard condition | Constraint / action |
| --- | --- |
| Booked class, exam, confirmed use, unexpected observed use | Scheduled and live occupancy protected. Keep required services enabled and lead-time readiness. |
| Uncertain use or stale/conflicting signals | Treat occupied or unknown as protected unless a separately verified safe workflow releases it. Suppress affected recommendations. |
| Protected asset and service floor | Exclude servers, UPS, safety, refrigeration, emergency lighting, ventilation and critical or unmapped equipment. Respect authorized lighting/accessibility, circulation and HVAC minimums. |
| Operating dynamics | Honor min on/off, previous states, maintenance locks, required tasks, safe cooldown and known lead time. Respect deterministic site-specific constraints. |
| Overrides and approval | Authorized manual/equipment safety policy outranks savings. Conflicting new events expire pending decisions. Approval uses a fresh version and independent validation. |

Prefer OR-Tools CP-SAT for discrete starts, multi-slot readiness, integer objectives and diagnostics. Simple rules are a strong baseline. LP is clean for continuous schedules but would need integrality to enforce switching, while MILP is a credible alternative with continuous thermal variables. MPC is a rolling decision structure and can re-solve the discrete model now. Calibrated thermal MPC is deferred. Reinforcement learning adds policy validation difficulty and acts slowly on sparse real intervention data. Run a 5-second demo timeout. A feasible incumbent may be used with disclosed gap, positive conservative kWh and a deterministic validator. Unsat, unknown, invalid or negative benefit returns **hold**, reason and required next action. Existing facility/emergency procedures retain authority.

### Worked cases

Illustrative only. Energy rates assume ₹8/kWh for arithmetic. Values exclude net demand/fixed charge changes and assume stated loads are additional to a protected base.

| Case | Original and alternative | Illustrative consequence | Protected conditions / uncertainty |
| --- | --- | --- | --- |
| Cancelled lab booking | Expected 2.4 kW active for 90 minutes, reduce to 0.4 kW standby for 60 minutes with the last 30 minutes retained for readiness | Baseline 3.6 kWh, alternative 1.6 kWh, delta 2.0 kWh or ₹16. If power draw delta is 1.5–2.5 kW, savings are 1.5–2.5 kWh. | Confirm cancellation and absence, no patch job, ventilation unaffected, schedule can be withdrawn. |
| After-hours classroom | Allowed lights/fans 0.8 kW plus 0.1 kW essential load for 1.5 hours. Release 60 minutes after cleaning confirmation, then maintain allowed off state only for that window | 1.35 versus 0.55 kWh, 0.8 kWh or ₹6.40. A 0.6–0.9 kW incremental range gives 0.6–0.9 kWh. | Emergency lights, access, next use and cleaning remain protected. Other zones unaffected. |
| Flexible lab maintenance task | 3 kW task for one hour during a 10 kW peak. Move it to a slot with 5 kW base. Same work and power for both runs. | Task 3 kWh both ways. Peak 13 kW → 10 kW for this two-slot example. Flat-rate energy savings ₹0. At assumed ₹9 vs ₹7 ToD, illustrative reduction ₹6. Actual billed peak effects unverified. | Job deadline and uninterrupted operation protected. Other peaks or tariff smoothing may nullify the billing benefit. |

No plan can intentionally sacrifice thermal comfort to save energy. Define verified service proxies separately: no booked/actual occupied room shutdown, readiness at T−lead, authorized light/ventilation/access remains available. If temperature, humidity, air-quality and lighting are measured, use locally approved bounds and report violation duration and coverage separately. A future supervised pilot adds operator and user feedback. [Comfort literature](../references/research/LITERATURE_SURVEY.md) · [CP-SAT documentation](https://developers.google.com/optimization/cp/cp_solver/)
