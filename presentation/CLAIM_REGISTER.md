# Claim and visual asset register

| Exact claim or intended wording | Class, source and evidence quality | Slide / qualification / judge objection |
| --- | --- | --- |
| “Unisys · Track 05 · PS09” | Official brief. High. [Official page](https://www.codered26.xyz/tracks/track-5/problems/ps-9) | S1. Team selected it. Organizer registration still needs confirmation. |
| “A planning tool for campus facilities managers” | Proposed product. [PRD](../docs/PRD.md) | S1. Avoid asserting validated user demand. |
| “A cancelled session creates a window to save energy” | Hypothetical scenario dependent on permission and verified vacancy. [Optimization cases](../docs/OPTIMIZATION_DESIGN.md) | S2. A cancellation alone is insufficient. |
| “LabShift Energy compares the current schedule with a feasible standby plan” | Proposed capability. [Architecture](../docs/ARCHITECTURE.md) | S2–S3. Future implementation and measured tests. |
| “CP-SAT schedules whitelisted loads” | Proposed design using documented solver. [Solver](https://developers.google.com/optimization/cp/cp_solver/) | S3. Evidence of formulation, no performance claim. |
| “Public load forecast plus separate labeled simulation” | Proposed evidence paths. [Data strategy](../docs/DATA_STRATEGY.md) | S3. External work is for forecast validation. Paired simulation is for planned intervention evaluation. |
| “3.6 → 1.6 kWh over 90 minutes” | Worked arithmetic, hypothetical. [Optimization examples](../docs/OPTIMIZATION_DESIGN.md) | S4. 2.4 kW × 1.5 h versus 0.4 × 1 h + 2.4 × 0.5 h; retained readiness. Show boundary and assume stable power. |
| “Join timetable changes, safe scheduling and a replayable explanation in one review” | Differentiation hypothesis. [Competitor analysis](../strategy/COMPETITOR_ANALYSIS.md) | S4. Verify against local workflow and available integrations. |
| “Fixed-scope pilot then per-building license” | Business hypothesis and rights-dependent possibility. [Product strategy](../strategy/PRODUCT_STRATEGY.md) | S4. No price, buyer commitment or post-event rights implied. |
| “A late booking puts the recommendation on hold” | Designed failure path. [Security](../docs/SECURITY.md) | S5. Requires concurrency and acceptance tests. |
| “Support next-session readiness” | Development objective. [Benchmark plan](../evaluation/BENCHMARK_PLAN.md) | S2/S5. Evaluate service constraints and field feedback separately. |

## Asset and design direction

| Asset | Purpose / required content | Status and production rule |
| --- | --- | --- |
| S2 parallel window timeline | Tell the cancellation story, keep preparation visible, include the hold branch. | Conceptual. One main figure and a label. |
| S3 three-stage schematic | Show data dependencies and computational flow without package clutter. | Proposed architecture. Editable PowerPoint nodes and lines. |
| S4 paired bars | Show 3.6 and 1.6 kWh on same zero-based axis. | Arithmetic example only. Use explicit unit and time boundary. |
| S5 constraint flow | Show plan gate, review, hold, confirmation and follow-up. | Conceptual process diagram. No application screenshot. |
| Demo-only decision card | Source age, approved window, service conditions, range and next action. | Conceptual in Round 1. [Wireframe](../design/USER_WORKFLOWS.md) |

Use the template’s background, institution assets, and section labels. Inside content frames, use white and warm gray, one muted aqua highlight for approved alternatives and amber for holds, with labels as redundant signals. Reserve space around logos and colored spheres. Use the template’s existing text family where practical, with native text. On the 20-inch canvas, aim for 34–44 pt decision headlines and 19–24 pt body, adjusted after actual rendering. Align to one left guide, reserve whitespace and keep a contrast-checked dark backing behind charts when needed. Use simple rectangular blocks, stable line width and axis labels. Avoid decorative green imagery and dense sources in primary view. Put citation checks in the eventual notes.
