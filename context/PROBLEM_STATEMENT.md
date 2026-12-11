# Unisys Track 05 · PS09 · Sustainable Smart Campus Operations

BLACKSWAN selected PS09 on 2 December 2026. The supplied 13-page PDF is a print of the official webpage. The live “Read the brief” link opens the objective on the same page. The live page and PDF expose no separate Unisys document. Access to any private sponsor material is unconfirmed.

## Official objective excerpt

Transcribed from the supplied PDF, page 2.

> Design an intelligent Smart Campus Operations System that analyzes campus occupancy, timetable schedules, equipment utilization, weather conditions and simulated or actual electricity consumption. Identify energy wastage and recommend actions that reduce consumption without negatively affecting students or faculty.

The remaining objective emphasizes prediction, recommendations and optimization. Page 1 contains a conceptual data-flow visual. Pages 3–5 cover workflow and features, pages 5–7 cover deliverables and judging, pages 8–10 cover constraints and technology suggestions, and pages 11–13 contain navigation and event information. The 2.5-hour/12% example is illustrative. The export contains no campus measurements. [Supplied PS09 PDF](../references/official/PS09_WEB_EXPORT.pdf) · [Official page](https://www.codered26.xyz/tracks/track-5/problems/ps-9)

## Requirements traceability

Every product response is planned. Quotes in the table are from the supplied PDF.

| ID | Official wording or topic | Class and PDF page | Product response | Verification | Rubric / risk |
| --- | --- | --- | --- | --- | --- |
| PS09-01 | “Analyze occupancy, timetable schedules, equipment utilization, weather conditions and simulated or actual electricity consumption.” | Required, 4 | Five input streams aligned to issue time. Include source and quality per record. | Complete input fixture, missing-stream cases and provenance checks. | Technical / high |
| PS09-02 | “Identify and predict energy wastage” | Required, 2 and 4 | Detect candidate historical waste and predict future actionable windows. | Labeled cases, lead time, uncertainty and essential-load exclusion. | Problem, technical / high |
| PS09-03 | “Recommend and optimize actions” | Required, 2 and 4 | Compare feasible operating plans for permitted lab groups and flexible tasks. | Feasible before/after schedules, solver status and matched evaluation. | Technical, impact / high |
| PS09-04 | “without negatively affecting the student or faculty experience” | Required, 2–4 | Protect confirmed sessions, uncertain occupancy, prep, ventilation, critical loads and overrides. | Zero hard service violations in replay and field validation before claiming experience impact. | Impact, responsible AI / high |
| PS09-05 | Forecasting demonstration | Deliverable, 5 | Show a dated 24-hour load forecast and prediction range. | Rolling-origin comparison and demo timeline. | Technical, demo / high |
| PS09-06 | Optimization demonstration | Deliverable, 6 | Show the changed decision after a booking or late override. | Boundaries, savings accounting and an infeasible-case fallback. | Technical, demo / high |
| PS09-07 | Dashboard | Deliverable, 6 | Queue, forecast, evidence, plan and advisory approval log. | Operator completes review and finds the follow-up record. | Demo, impact / high |
| PS09-08 | Plain LLM wrapper warning | Scoring constraint, 9 | Deterministic constraints and calculations with actual tabular modeling. | Architecture and independent test artifacts. | Innovation, technical / high |
| PS09-09 | Digital twin | Optional, 4–5 | Asset representation in scope, interactive twin deferred. | Product works without twin presentation. | Demo / low |
| PS09-10 | AI/ML, agentic and generative AI, IoT and edge | Recommended, 9–10 | Tabular forecasts and replaceable data adapters. | Technology trade-off and ablation. | Innovation / low |
| PS09-11 | Lab 2.5 hours and 12% | Example, 2–3 | Keep separate from product calculations and measured results. | Claim review. | Impact / high |
| PS09-12 | Six weighted criteria | Rubric, 6–7 | Use 15/20/25/20/10/10. | Rubric reconciliation. | All / high |

## Decisions for organizer confirmation

Verify which PS is on the registration and whether the earlier selection requires written approval under §4. Confirm revised submission mechanics, track eligibility, NDA/IP and public disclosure terms, PS09 versus Round 1 scoring, required video, limits, and whether a prototype or a sponsor-only data pack is required. The brief leaves data granularity, sensor technology, target kWh, model and solver choices open. Inferred judge expectations are a credible decision path, an inspectable optimization, fair comparators and explicit service protection. [Track notice](https://www.codered26.xyz/tracks/track-5/problems) · [Rules §§4 and 9](../references/official/rules.pdf) · [Round readiness](../planning/ROUND_READINESS.md)
