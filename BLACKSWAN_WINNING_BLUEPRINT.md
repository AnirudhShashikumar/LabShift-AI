# BLACKSWAN winning blueprint

**Competition:** Code Red ’26, Unisys Track 05, PS09. **Product:** LabShift Energy, working name pending team approval. **Phase:** Research, planning and Round 1 slide content. **As of:** 2 December 2026.

## Recommendation

**Cut idle lab load. Keep every session ready.** LabShift Energy helps facilities managers forecast avoidable load, select a feasible equipment schedule and approve a recommendation with evidence and service constraints attached. The initial customer is campus facilities leadership and the operating boundary is one teaching-lab cluster. Start with a cancellation and late rebooking. The same scenario explains the problem, how the solver operates, and why the manager can trust a hold.

One decision per shift, forecast energy in kWh plus uncertainty, versioned proof of eligibility and human approval deliver a clearer proposition than a general campus dashboard. Eight concepts were compared. The integrated lab workflow scored 85.75/100 for concept alignment and stayed first in the scenario table. Exact-name search found an existing campus recruitment product with the initial working name Campuswindow. LabShift Energy is the replacement candidate and requires team approval. [Concept scoring](strategy/CONCEPT_EXPLORATION.md) · [Product strategy](strategy/PRODUCT_STRATEGY.md) · [Existing Campuswindow product](https://campuswindow.io/)

## Evidence and technical plan

1. Align occupancy, timetable, equipment use, weather and interval electricity. Record measured, rated, estimated and simulated inputs visibly. Validate meter boundaries before attributing outcomes.
2. Forecast current-policy consumption with quantile LightGBM subject to beating honest seasonal and linear baselines. Keep fallback independent of external service availability. Use public real-meter forecasting and a separate paired simulation for intervention logic while local files are unconfirmed.
3. Compare the current plan and CP-SAT alternatives using hard protections for bookings, essential loads, readiness, uncertain occupancy and overrides. Recheck independent feasibility at approval. Provide local advisory output and audit. Model room and asset relationships. Defer 3D and a physics twin.
4. Evaluate accuracy, alert lead time, paired kWh, service state, usability and runtime. The lab example 3.6 → 1.6 kWh uses assumed loads and duration. Nothing in the plan establishes field performance, realized savings, live readiness or regulatory compliance.

[Architecture](docs/ARCHITECTURE.md) · [Data](docs/DATA_STRATEGY.md) · [Forecasting and wastage](docs/FORECASTING_DESIGN.md) · [Optimization and worked cases](docs/OPTIMIZATION_DESIGN.md) · [Benchmark](evaluation/BENCHMARK_PLAN.md) · [Impact model](evaluation/IMPACT_MODEL.md)

## Strategic findings and judging

Buildings research supports baseline comparison, partial occupancy signals, and normalized metadata. It also warns against converting unexplained residuals into causal savings. Modern building products already provide energy analytics and predictive control. The product hypothesis is efficient onboarding and clear approvals for academic lab schedules in mixed infrastructure. Unisys’s documented enterprise AI, workplace experience and responsible AI themes align with the operating model. The fit is an inference, with no sponsor endorsement.

The internal three-perspective review averages **84.25/100** after design revisions and identifies real data and market validation as limiting evidence. Round 1 planning readiness is **83/100**. The published six criteria are 15% problem understanding, 20% innovation, 25% implementation, 20% impact, 10% responsible AI/security/privacy and 10% demo/scalability. Round 1 weighting is unconfirmed. [Judging](strategy/JUDGE_SCORECARD.md) · [Literature](references/research/LITERATURE_SURVEY.md) · [Competitors](strategy/COMPETITOR_ANALYSIS.md) · [Unisys and competition evidence](references/research/PROBLEM_RESEARCH.md)

## Qualification and implementation gates

The supplied template has six slides. Open with a 2 p.m. lab cancellation, show the protected plan and dependency, illustrate an episode-level comparison, show a late-booking hold, and finish with verified team details. Public Unstop cutoff is **4 December at 11:59 p.m. IST**. Verify the recorded PS09 entry, switch/revision instructions where applicable, eligibility, NDA/IP, team fields, upload rules, video and any sponsor-only conditions. Organizer approval or clarification is required where the team’s registered selection differs or the portal requires it. The phase ends at the blueprint and exact slide copy. [Slide master](presentation/SLIDE_NARRATIVE.md) · [Claims](presentation/CLAIM_REGISTER.md) · [47 judge questions](presentation/JUDGE_QA.md) · [Entry gates](planning/ROUND_READINESS.md)

After approval and advancement, establish data rights, develop a small end-to-end offline reference case, benchmark it ahead of the 12–13 December online evaluation, then validate and rehearse for 28–29 December. Three-member planning keeps data/forecast, solver/safety and product/UI tracks. A fourth member separates product communications from frontend/evaluation integration. Main risks are the entry switch, data gaps, invalid savings attribution, service violations and indistinct presentation. [Roadmap](docs/DEVELOPMENT_ROADMAP.md) · [Risks](strategy/RISK_REGISTER.md)

## Source and artifact map

- [Official brief and requirement traceability](context/PROBLEM_STATEMENT.md), [source index](references/SOURCE_INDEX.md) and [registered status](context/PROJECT_STATUS.md).
- [Product scope](docs/PRD.md), [security](docs/SECURITY.md), [conceptual dashboard](design/USER_WORKFLOWS.md) and [testing](docs/TESTING_STRATEGY.md).
- [Round 1 strategy](presentation/PRESENTATION_STRATEGY.md), [pitch script](presentation/PITCH_SCRIPT.md), [demo plan](presentation/DEMO_PLAN.md) and [readiness](planning/ROUND_READINESS.md).
