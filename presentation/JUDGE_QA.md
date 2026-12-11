# Adversarial judge Q&A

Answers describe the design and its planned validation. Update claims with evidence as it becomes available.

1. **How do you know waste exists at BMSIT&M?** We have no local measurement. The brief and external audits establish the problem category. Validate with approved traces and facility interviews.
2. **Who actually takes action?** The facilities manager reviews an advisory. Lab staff resolve schedule and readiness ambiguity.
3. **Why start with labs?** They offer identifiable booked-service windows and meaningful controllable groups. Validate the meter boundary before attributing any savings.
4. **Is a cancellation evidence of vacancy?** It is one signal. Fresh approved occupancy and operational policy decide whether the window is eligible.
5. **How is this different from a BMS?** The proposed wedge is the timetable-to-approval workflow and per-decision audit for a lab cluster with partial data. Compare onboarding before asserting an advantage.
6. **Why not use an occupancy timer?** It is a benchmark. Revision, preparation, jobs and availability constraints may produce a better feasible plan.
7. **What is technically new?** The contribution is the product’s integration and evidence model. We make no claim of inventing forecasting or optimization methods.
8. **Why skip 3D?** Asset/time relationships and side-by-side plans answer the intended operating decision. 3D represents a separate scope.
9. **What is the prediction target?** Per-slot current-policy kWh with an empirical range, using issue-time context for the next day.
10. **Why LightGBM?** Nonlinear heterogeneous tabular features fit a small CPU workflow. It needs to beat fair seasonal and linear baselines.
11. **What if simple forecasting wins?** Use seasonal or median fallback, disclose the result and keep hard controls independent.
12. **What if you have only a monthly bill?** Use it for reconciliation and tariff. It cannot establish room-level interval truth.
13. **How will you validate without real campus data?** Validate forecasting on external meters and policy in separate labeled replay. Campus performance needs its own pilot.
14. **Could you join public meter data to a mock timetable?** Only as an explicitly hypothetical scenario, without an observed linkage or actual intervention claim.
15. **How prevent leakage?** Store timestamp and known-at versions, freeze chronological splits, purge target overlap and compare models at the same origin.
16. **How treat future weather?** Use issued weather forecasts or a disclosed surrogate. Actual future weather remains environment truth.
17. **What does your confidence band mean?** An empirical planning range from a calibration slice. Report coverage and withhold action on insufficient evidence.
18. **Can a forecast prove the waste?** An unexplained high load is an anomaly. Actionable waste also requires authorized mapping, supported service need and a feasible alternative.
19. **How does optimization work?** Binary group states and job-start choices minimize energy or approved tariff cost subject to protected resources and readiness.
20. **Why CP-SAT?** Discrete switching, timing and job constraints fit an integer model and can be checked independently.
21. **What if the solver times out?** Use a validated beneficial incumbent within the time budget or hold and show the reason.
22. **What if both plans are infeasible?** Escalate the conflict. The system does not override existing facility or emergency authority.
23. **How do you protect the lab session?** Protect occupancy, required services and preparation slots as hard constraints, including the horizon tail.
24. **What about ventilation and accessibility?** Keep required ventilation and lighting unchanged. Validate allowed groups with staff and test coverage and readiness.
25. **How do you know comfort is preserved?** Replay tests explicit service proxies. Thermal or perceived comfort needs site measurements and approved criteria.
26. **What if a teacher shows up after approval?** A changed booking or reliable occupancy event invalidates a conflicted advisory. Facility procedures retain control.
27. **Why no direct equipment control?** The goal is a credible low-integration decision and evidence loop. Actual actuation needs separate authorization and commissioning.
28. **Are students tracked?** Use aggregate data without identifiers. Restrict low-count histories and minimize retention.
29. **Could a false vacancy trigger shutdown?** Contradictory, stale or unknown signals protect the room. Validate advice and recheck versions at approval.
30. **What if the app loses internet?** The demo runs from versioned local input and artifacts. Live stale data triggers a hold.
31. **How is the 2 kWh example calculated?** The plan replaces 60 minutes at 2.4 kW with 0.4 kW standby. The 30-minute readiness section stays unchanged.
32. **Is 2 kWh measured?** No. It is hypothetical, using stated power and duration inputs.
33. **Do you claim the official example’s 12%?** No. The official example illustrates the task. Present the product’s separate planning calculation with its boundary.
34. **How do you avoid double counting?** Compute net over the joint plan and meter boundary, include restored load and startup energy, deduplicate asset/slot reductions.
35. **Does shifting a job save kWh?** Only if the physical work or operating conditions change. Otherwise check potential time-of-day or billed demand effects.
36. **What tariff applies?** Unverified. Use the authorized bill and regulator schedule. The example rate is illustrative.
37. **How will you calculate emissions?** Multiply eligible kWh by the chosen documented factor and report that it is an estimated grid-average equivalent.
38. **Who pays and why?** Facilities leadership could fund a fixed-scope pilot. Adoption depends on measured value, onboarding and support effort.
39. **What is payback?** There is no measured payback. The impact model shows assumptions, sensitivity and an effectively unviable conservative case.
40. **What would justify scale?** Evidence that room/meter mapping and operator review are repeatable, and that independent building evaluation remains quick and safe.
41. **What is the biggest dependency?** Consistent meter scope, policy and booking revisions. Unavailable site data limits field claims and triggers separate evidence lanes.
42. **Why would Unisys care?** Its published AI and workplace governance priorities suggest potential relevance to auditable operational decisions. The link is an inference.
43. **Would this automatically become a startup?** Any commercialization is subject to Track 05 rights and future buyer validation.
44. **What if judges ask for a live demo in Round 1?** The round’s prototype requirement is unconfirmed. This phase prepares the conceptual story and verifies portal instructions.
45. **How will judges rerun the result later?** A review-permitted run manifest records scenario, source, model, thresholds, policy, versions and seed. Keep restricted material private.
46. **Can a late override and an approval race?** The planned versioned, atomic commit rejects stale proposals and makes retries idempotent.
47. **What do you cut with three people?** Keep the single-lab end-to-end flow. Drop optional hardware, 2D twin, live connectors and portfolio features.

[Scoring and red team](../strategy/JUDGE_SCORECARD.md) · [Evaluation](../evaluation/BENCHMARK_PLAN.md)
