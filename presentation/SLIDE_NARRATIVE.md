# BLACKSWAN Round 1 PowerPoint production master

**LabShift Energy** · Working product name  
**Unisys Track 05 · PS09** · Sustainable Smart Campus Operations  
**Deliverable** · Exact copy, exhibits, layouts, notes and quality checks for the supplied six-slide template

## Direction for the whole deck

Pitch the product as **a facilities manager’s decision about one lab at one moment**. A cancelled session creates a potential standby window. The system forecasts demand on the current schedule, checks which load is avoidable, finds a feasible alternative, and exposes the decision in a reviewable dashboard. A replacement booking arrives and the proposed standby window disappears. That second outcome is the proof of the design’s priorities: the same inputs, constraints and review process govern both decisions.

**Positioning sentence:** LabShift Energy helps campus facilities teams decide when eligible lab equipment can go to standby, with projected kWh, protected services and the reason for each recommendation in one review.

**Decisions used for this deck**

| From the two plans | How it appears in the deck |
| --- | --- |
| EcoCampus AI’s what-if studio | One concrete scenario reversal on slide 5. A replacement booking changes the protected window and triggers a fresh solve. |
| EcoCampus AI’s structured recommendation | Slide 2 uses a conceptual recommendation card with the action, evidence, approval status and precondition. Slide 5 shows the re-run and audit. |
| EcoCampus AI’s device adapter and broader campus cases | Slide 3 shows a shared schema for replay and eligible read-only inputs. Slide 4 shows the path from teaching labs to other buildings. Hardware depends on confirmed devices and access. |
| LabShift’s narrow buyer and lead use case | One teaching-lab cluster, a campus facilities manager and a decision that can be explained under 30 seconds. Retain LabShift Energy as the working name, pending team approval. |
| LabShift’s evaluation and decision controls | Use issue-time inputs, compare with a seasonal forecast and fixed/timetable rules, validate solver output independently, and expire stale recommendations. |
| Differences in stack and scope | Show one proposed stack and CP-SAT formulation. Keep the full simulator dashboard, physical devices, digital twin, HVAC control, additional modules and commercial tiers in future discussion. The attachment’s four-person assumption is a planning option. Use the registered roster on the slide. |

**Evidence status.** The official brief and template were reviewed. Product screens and system behavior in this deck are proposals. The visual scenario and numbers come from disclosed assumptions. Local data, hardware, field results and team registration details are unconfirmed. **Forecasting, optimization and dashboard** are the three artifacts to make clear even in a silent skim. [PS09 brief](https://www.codered26.xyz/tracks/track-5/problems/ps-9) · [Requirement mapping](../context/PROBLEM_STATEMENT.md) · [Engineering plan](../docs/ARCHITECTURE.md)

## Template and build system

Start from the [supplied PowerPoint file](templates/CODERED%2726%20PPT%20Template.pptx) and work in a copy when production is approved. It is a **20 × 11.25 in, 16:9** file. Preserve source order, backgrounds, logo strip and red event wordmarks. Keep the original section headers on slides 2–5 and the Team Details header on slide 6. Replace the instructional prose boxes. Slide 1 retains the Solution Outline / Objective role and all three identity fields. Inspect the output in PowerPoint at full-screen size and a PDF preview if the final submission uses PDF.

All coordinates below are **x, y, width, height in inches** from the top-left corner. They specify the new content envelopes, excluding original artwork. On slides 2–5 use a content line at x 0.95, 0.35 in or greater between columns, and an active width of about 18.1 in. Leave the existing top-left header and red footer unobstructed. Keep body exhibits above y 9.35, except show-specific labels the coordinate tables already account for. Layout keys, placement instructions and source IDs stay in the master or notes.

| Element | Production specification |
| --- | --- |
| Typeface | Preserve the template’s Spectral cover branding and Arial body hierarchy. New copy uses Arial. Use Bold for the message, key labels and values. Keep cover masthead styling unchanged. |
| Size | Cover product name 76–88 pt. Body action headlines 42–48 pt, card titles 27–31 pt, body 24–28 pt, essential data and labels 21–24 pt, explanatory qualifiers 18–20 pt. Numeric callout 44–52 pt. Use these sizes on the source’s 20-inch canvas. Reduce copy before shrinking type. |
| Colour | Main text #F4F7FB, secondary #B5C0CF, panel fill #101722, panel border #344356. Baseline #8594A8, proposed alternative #67E2C1, hold #FFD18C. Use the template red for event branding. Pair colour with labels, pattern or icon shape. |
| Shapes and lines | Near-opaque panels with roughly 0.12 in corner radius, 1–1.5 pt strokes, and 0.23–0.30 in inner padding. Use a dark matte under content if a sphere reduces legibility. Keep arrows at least 2 pt. Build diagrams, comparisons and captions with native editable PowerPoint elements. |
| Alignment | Left align headings and prose. Use one text baseline per paired view and consistent vertical rhythm. Use tabular placement for times, kW and kWh. Use text alternatives or captions for each essential diagram. |
| Motion | Static views carry the full argument. For narration only, one optional appear on slide 5 may emphasize the replacement booking and Hold state. Preserve both states in the PDF/static view. |
| Speaker notes | Paste the supplied spoken text under **Notes**. Add the listed citations under **Sources** with PDF page, section or direct source. Keep caveats near the corresponding number or claim. |

## Canonical scenario shared by slides 1–5

Use **Teaching Lab A**, a hypothetical room label. All times are local (IST), shown in 24-hour format.

| Point | Scenario fact |
| --- | --- |
| 13:20 | The 14:00–15:00 class is cancelled. The general equipment schedule is unchanged, so eligible workstations would stay active. |
| 13:25 | Facilities sees a conditional proposal. The booking is revised, equipment is marked eligible, and current room state is reviewed. The room must be confirmed clear at the start of the action window. A cancellation or absence of motion alone does not establish vacancy. |
| 14:00–15:00 | Standby is proposed only for the eligible workstations and only if occupancy, background work and service checks still pass. Draw equal-length time bands at 14:00 and 15:00 in the same scale. |
| 15:00–15:30 | Keep the 30-minute readiness period in both plans. The next session begins at 15:30. Essential network, lighting and ventilation remain outside the eligible-load calculation and stay protected. |
| What-if at 13:28, before approval | A replacement booking restores the 14:00 class. Its preparation starts at 13:30. Refresh the snapshot, invalidate the earlier advisory and rerun the constraints. Display **HOLD**, no standby window and zero eligible savings for this scenario. |
| 90-minute comparison | Baseline 2.4 kW × 1.5 h = **3.6 kWh**. Alternative 0.4 kW × 1 h + 2.4 kW × 0.5 h = **1.6 kWh**. Difference **2.0 kWh** for this eligible equipment group only. Label **Illustrative scenario**. |

If a reviewer asks about 15-minute arithmetic, the group is 0.60 kWh per active slot and 0.10 kWh per standby slot. Six active slots give 3.60 kWh. Four standby slots and two active slots give 1.60 kWh. The example excludes transient start loads and any change to other systems. A real pilot would measure eligible power states, transition energy, and whether the planned release actually occurred. [Worked case and assumptions](../docs/OPTIMIZATION_DESIGN.md)

---

## Slide 1 · Solution Outline / Objective

**Job.** In a five-second scan, identify the team, challenge, product and operating outcome. Establish the lab setting before showing technical detail.

### Paste into PowerPoint

~~~
Solution Outline / Objective

LabShift Energy
Cut idle lab load while protecting class readiness

Forecast avoidable load and recommend a standby window
for eligible lab equipment.

Track Name & Idea Number: Unisys Track 05 · PS09
Team Name: BLACKSWAN
Team Leader Name: [registered team leader]
~~~

The supplied masthead and **CODERED’26** wordmark are template objects. Keep them in place. Set the objective as two intentional lines only if needed.

### Layout and build

| Element | Bounds | Treatment |
| --- | --- | --- |
| Solution role | 1.54, 3.83, 12.0, 0.43 | Arial 24 pt bold, secondary. |
| Product name | 1.54, 4.35, 14.8, 1.28 | Arial 82 pt bold, white, left aligned. |
| Outcome | 1.54, 5.78, 15.9, 0.80 | Arial 43 pt bold, white. |
| Objective | 1.54, 6.70, 13.25, 0.96 | Arial 28 pt, secondary, two lines maximum. |
| Identity lines | 1.54, 8.13, 12.7, 1.52 | Keep the source’s three left-aligned rows. Use 26–28 pt, line step ~0.47 in. |

Leave most of the right side to the original artwork. The product name is the largest new element. Give the identity block a subtle dark backing only where the source’s purple shapes make text hard to read. Keep the production placeholder out of the release copy.

**Say, 0:00–0:12.** “The two p.m. lab is cancelled. Which equipment can safely go to standby before the next class? LabShift Energy helps facilities managers make that decision.”

**Judge check.** The first ten seconds should establish the operator and decision without needing to read the objective paragraph. If space is tight, cut the objective to “Forecast idle load and recommend an eligible standby window.”

**Sources for notes.** PS09 objective and audience, supplied PS09 export pp. 2–3. Standby concept is proposed. [Published challenge](https://www.codered26.xyz/tracks/track-5/problems/ps-9#problem)

---

## Slide 2 · Idea, solution and use cases

**Job.** Show one real operating problem in a hypothetical replay, then make the human-facing solution tangible. This is the only slide where the recommendation card is presented as the main interface.

### Paste into PowerPoint

~~~
A cancelled lab session creates a standby window

Teaching Lab A | Illustrative scenario

Time                      14:00              15:00       15:30
Current equipment plan    Active             Prepare
Proposed equipment plan   Standby            Prepare
Next class starts 15:30

RECOMMENDATION PREVIEW
Standby eligible workstations
14:00–15:00 | Pending review
Evidence: booking cancelled, equipment eligible
Condition: confirm vacancy before standby
Protected: next class, network and ventilation

Next use case: after-hours lights and fans in confirmed vacant classrooms
~~~

Render “Next class starts 15:30” once, right-aligned above the shared axis at the 15:30 boundary. The two “Prepare” labels occupy the same 30-minute segment. “Protected” is a design condition for the hypothetical episode.

### Layout and build

| Element | Bounds | Treatment |
| --- | --- | --- |
| Headline and context | 0.95, 2.26, 18.1, 1.37 | 46 pt headline. Context at y 3.19, 23 pt. |
| Timeline panel | 0.95, 3.90, 11.65, 4.48 | Labels in 2.7 in left column. Shared axis begins x 4.00. Plot width 7.60. Show 14:00 at x 4.00, 15:00 at x 9.07, 15:30 at x 11.60. |
| Recommendation preview | 12.94, 3.90, 6.10, 4.48 | 22 pt section label, 29 pt action, 24 pt time/status, 21–22 pt evidence rows. Wrap the evidence and protection lines once if needed. |
| Adjacent use case line | 0.95, 8.70, 16.0, 0.50 | 21 pt, secondary. |

In the timeline panel, put the axis at y 4.82, baseline row at y 5.30 and proposal row at y 6.53. Use 0.72 in lane heights, neutral gray for active and a teal-outline fill for standby. Shade the readiness block identically in both rows and draw a single slim vertical line at 15:30. Keep the time labels wholly inside the plot. Place a visible small “Conceptual preview” caption at the bottom of the recommendation card if the polished card could be mistaken for an application screenshot. Use two small horizontal divider rules at most.

**Say, 0:12–0:27.** “A cancelled booking creates a possible window. Facilities can review the equipment eligibility and the next class’s preparation time. Standby goes ahead only if staff confirm that the lab is clear.”

**Judge check.** A silent reviewer should be able to point to the one-hour change and the half-hour of preserved prep. If space is tight, keep the second use case in notes. Preserve the occupancy precondition on the slide.

**Sources for notes.** PS09 data and workflow, supplied export pp. 3–5. Room, timetable and states are hypothetical. [Product workflow](../design/USER_WORKFLOWS.md) · [Occupancy research](../references/research/LITERATURE_SURVEY.md)

---

## Slide 3 · Technology stack, dependencies and showstopper

**Job.** Show a substantive chain from five feeds to a computed schedule. Make both the forecast target and the optimizer’s choice legible. Tie the implementation risk to a specific fallback.

### Paste into PowerPoint

~~~
Forecast the load. Solve for a safe schedule

INPUTS
Aggregate occupancy and timetable
Equipment states and interval electricity
Weather forecast
Align timestamps and label data sources

FORECAST AND DETECT
24-hour current-plan load forecast
LightGBM with a seasonal baseline
Flag eligible load during expected idle windows

OPTIMIZE
CP-SAT selects active or standby per interval
Minimize kWh within approved service rules
Protect bookings, prep and critical equipment

Proposed stack: Python / FastAPI | LightGBM | OR-Tools CP-SAT | SQLite
Showstopper: inconsistent meter-to-equipment mapping
Fallback: benchmark forecasts on public meters and test plans in separate simulated replay
~~~

### Layout and build

| Element | Bounds | Treatment |
| --- | --- | --- |
| Headline | 0.95, 2.26, 18.1, 0.88 | 46 pt, white, one line if it fits. |
| Inputs | 0.95, 3.38, 5.79, 3.88 | 26–29 pt header, 23–24 pt four aligned lines. |
| Forecast and detect | 7.09, 3.38, 5.79, 3.88 | Same baseline. Highlight “24-hour” with weight, not colour alone. |
| Optimize | 13.23, 3.38, 5.79, 3.88 | Same header. Use teal for the active/standby outcome. |
| Stack and risk strip | 0.95, 7.58, 18.07, 1.57 | 21–23 pt. Stack on first line. Label showstopper and fallback as separate lines. |

Put inset arrowheads in the two gutters between card midpoints. The strip spans the same width as the cards. Use bold for “Showstopper” and “Fallback” and white body text. Keep LightGBM and CP-SAT visible. Device input is a supported adapter design and belongs in notes unless a device is verified and the slide remains readable. The replay must use the same normalized schema, with simulated origin shown in the UI.

**Say, 0:27–0:47.** “We forecast the next day’s load on the current plan and flag likely idle periods. CP-SAT can move eligible workstations to standby while keeping preparation and essential loads protected. Public meter data tests forecasting. A separate simulation tests the operating decision.”

**Technical backup.** Use 15-minute slots where source resolution allows. Let \(x_{g,t}=1\) denote active and 0 denote allowed standby for eligible group \(g\) in slot \(t\). The energy term is \(Δt[P_{standby,g}+x_{g,t}(P_{active,g}−P_{standby,g})]\), with protected load and transition costs accounted for at the appropriate boundary. Force active state for protected intervals, apply minimum on/off and any workload restrictions, and independently validate the solution. Seasonal naive is a forecast reference and a fallback if the learned model underperforms. A fixed schedule and a timetable rule are planned policy comparisons. Run time, forecast MAE and constraint checks are future evaluation results.

**Judge check.** “What exactly is optimized?” The mode of an eligible load group at each time slot under hard constraints. If space is tight, move all stack names except LightGBM and CP-SAT to notes, and preserve the showstopper.

**Sources for notes.** [Official required inputs](https://www.codered26.xyz/tracks/track-5/problems/ps-9#focus) · [LightGBM objective documentation](https://lightgbm.readthedocs.io/en/latest/Parameters.html) · [OR-Tools CP-SAT](https://developers.google.com/optimization/cp/cp_solver/) · [Data strategy](../docs/DATA_STRATEGY.md)

---

## Slide 4 · Novelty, market analysis and revenue model

**Job.** Quantify one operating decision, explain who would buy a pilot, and show how the team would earn expansion. Keep impact arithmetic and commercial feasibility in the same slide without implying realized savings.

### Paste into PowerPoint

~~~
Prove the value in one teaching-lab cluster

Eligible workstations | 90-minute comparison
Current plan             3.6 kWh
Proposed plan            1.6 kWh
2.0 kWh modeled difference
Illustrative scenario | Same preparation window

DIFFERENTIATION
Timetable changes, equipment eligibility and a reviewable decision in one workflow.

FIRST CUSTOMER
Campus facilities leadership at engineering colleges.

COMMERCIAL PATH
Fixed-scope pilot → verify savings and service → per-building license
~~~

### Layout and build

| Element | Bounds | Treatment |
| --- | --- | --- |
| Headline | 0.95, 2.26, 18.1, 0.88 | 46 pt, white. |
| Comparison card | 0.95, 3.42, 9.83, 5.55 | 25–27 pt card title, 23 pt row labels, 46–50 pt headline number. |
| Business card | 11.15, 3.42, 7.87, 5.55 | Three stacked text bands with 22 pt bold labels and 24–26 pt text. |

Use horizontal bars from one zero. Set the plot at x 4.20 with a width of 4.80 in for **0–4 kWh**. Widths are **4.32 in** for the baseline and **1.92 in** for the proposal. Use bar centers y 5.03 and 5.95, each 0.49 in tall. Place values just outside each bar in 23–24 pt text. Any labels on the axis should have equal intervals. Add the large 2.0 kWh callout under the bars, then the hypothetical qualifier in 20 pt text on the same card. On the right, use thin rules between differentiation, buyer and commercial path. Break the commercial path into two lines or three short steps if needed, keeping “verify savings and service” visible.

**Say, 0:47–1:05.** “In this hypothetical case, one hour at standby cuts the estimate from 3.6 to 1.6 kilowatt-hours, including the same preparation period. We would start with a fixed-scope pilot and test the savings and service impact before expanding.”

**Commercial backup.** The economic buyer is campus estates or facilities leadership. Start with an agreed meter boundary and 2–4 teaching labs. Measure baseline and alternative under comparable conditions, review outcomes with staff, and track operator effort and service adherence. Existing building platforms already deliver advanced analytics and control. The hypothesis is lower-friction timetable-to-approval onboarding for partial-data sites. A per-building license is contingent on pilot value and applicable track rights. Hardware, integration, validation and support matter to cost. Use the institution’s approved tariff for any future rupee calculation.

**Judge check.** Can the reviewer state the buyer and describe how a pilot reaches a purchasing decision? Keep the hypothetical label next to the chart in any crop. If space is tight, shorten the business copy ahead of shrinking the bar labels.

**Sources for notes.** [Episode calculation](../docs/OPTIMIZATION_DESIGN.md) · [Impact model and caveats](../evaluation/IMPACT_MODEL.md) · [Enterprise competitor evidence](../strategy/COMPETITOR_ANALYSIS.md) · [Pilot and revenue hypothesis](../strategy/PRODUCT_STRATEGY.md)

---

## Slide 5 · Process flow and what-if demonstration

**Job.** Make the adaptive decision the most memorable visual in the deck. Combine the friend’s what-if studio and the existing independent service check. The judge should see the normal path, the changed input and the resulting hold in one view.

### Paste into PowerPoint

~~~
A replacement booking puts standby on hold

Validate inputs → Forecast load → Flag avoidable load → Optimize schedule → Check service constraints

DECISION PREVIEW
Cancellation confirmed
Standby 14:00–15:00, subject to vacancy recheck
Keep 15:00–15:30 for the next class
2.0 kWh modeled difference
Review advisory

WHAT-IF: REPLACEMENT BOOKING
14:00 class restored
HOLD | Standby window withdrawn
Protect the class and preparation
0.0 kWh eligible savings in this replay

Record approval, decline or hold in the decision log
Conceptual workflow | Illustrative scenario
~~~

Use individual editable nodes for the flow row. “Cancellation confirmed” describes the schedule status. “Subject to vacancy recheck” remains visible even when a speaker runs the optional animation.

### Layout and build

| Element | Bounds | Treatment |
| --- | --- | --- |
| Headline | 0.95, 2.26, 18.1, 0.88 | 46 pt, white. |
| Five-node spine | 0.95, 3.37, 18.15, 1.02 | Node x positions 0.95, 4.65, 8.35, 12.05, 15.75. Width 3.35 in. Labels 22–24 pt, two lines maximum. |
| Left result | 0.95, 5.30, 8.82, 3.21 | Reviewed cancellation, protected prep, potential impact and advisory status. Use teal accent and “Review” label. |
| Right result | 10.17, 5.30, 8.85, 3.21 | Replacement booking, blocked standby, protected class and zero eligible savings. Use amber accent and text “HOLD”. |
| Footer inside content | 0.95, 8.68, 14.70, 0.59 | 18–20 pt. Place the decision-log line above the qualifier if needed. |

Route an elbow connector from the last node to a neutral horizontal branch at y 4.82, then to both cards. Use 2 pt arrows and align both cards exactly. In each card, place the state label first, the decision second and evidence or estimate third. The right card demonstrates the same protected decision process after a new input. If animation is approved, bring in the right card on the word “replacement.” Keep both outcomes visible in the exported static slide. For a successful demo later, inject the booking into the scenario and invoke the actual solver and validator. A drop in eligible savings should be the result of recalculation.

**Say, 1:05–1:23.** “Now a replacement booking restores the two p.m. class. We refresh the schedule and re-run the constraints. The standby proposal is withdrawn, and the dashboard shows Hold. The manager sees why, and the decision stays in the audit record.”

**Technical backup.** On schedule update, mark the old advisory stale before any new decision can commit. Re-run from the new timetable and protected service. Independent validation checks policy, source age, eligible group status and readiness again on approval. If data are stale, a solver times out without a validated plan, or a required constraint fails, retain service and record the hold reason. A read-only sensor can later feed the same adapter if confirmed. Treat an observed presence signal as safety evidence, and a stale or absent signal as uncertainty. Do not interpret a motion sensor’s silence as an exact vacancy count.

**Judge check.** The reviewer should see a decision change even without narration. If space is tight, retain the processing nodes, both decisions and their numerical outcomes. Move the sensor and other failure cases to notes.

**Sources for notes.** [Architecture and approval sequence](../docs/ARCHITECTURE.md) · [Responsible AI](../docs/SECURITY.md) · [Proposed demo and test cases](DEMO_PLAN.md)

---

## Slide 6 · Team details and close

**Job.** Satisfy the original template’s identification fields. Close the spoken story without adding another slide.

### Paste into PowerPoint

~~~
TEAM DETAILS

Team Leader Name: [registered team leader]
Member 1 Name: [registered member]
Member 2 Name: [registered member]
Member 3 Name: [registered member, if applicable]

Phone Number: [approved team leader phone]
Email ID: [approved team leader email]
~~~

### Layout and build

| Element | Bounds | Treatment |
| --- | --- | --- |
| Existing title | 1.98, 1.03, 10.50, 3.59 | Retain the template’s title treatment and two-line break if present. |
| Team roster | 2.44, 5.10, 13.00, 2.12 | Four label/value lines, 27–30 pt with even line spacing. Use plain copy, no avatars. |
| Contact information | 2.44, 8.34, 12.80, 1.01 | Two lines, 24–27 pt. Keep values from the registered submission team. |
| Original event mark | 16.09, 9.60, 2.78, 0.48 | Preserve position, colour and size. |

The source spells the email placeholder “Email D”; use “Email ID” for the filled field. Use the registered count, including the lead. Remove the unused line for a three-person team. Keep this slide focused on required identification. Named responsibility assignments and any optional thank-you language belong in notes.

**Say, 1:23–1:30.** “We’re Team BLACKSWAN. Our test is simple: show the energy we can avoid and the class service we can protect.”

**Judge check.** Name, capitalization and contact details match the organizer record. Team roles in discussion can use four workstreams from the friend’s plan: data and forecasting, optimization and validation, interface and narrative, integration and reliability. Assign people only once confirmed.

**Sources for notes.** Supplied template, slide 6. Registered roster and approved contact details to be entered during production.

---

## Rehearsal and evidence review

The timing above is a **90-second rehearsal target**. Confirm any official video length before recording. Read the final script aloud at a natural pace with pauses. In a shorter cut, remove the second-use-case mention and detailed stack narration. Keep the cancellation, real optimization variable, honest kWh example and rebooking hold. In a longer cut, add why the meter mapping matters and how the pilot would verify service and savings.

| Judge needs to see | Slide and evidence check |
| --- | --- |
| Problem understanding · 15% | Slides 1–2. Realistic schedule-to-equipment mismatch, specific user, actual decision and a conservative occupancy precondition. |
| Innovation · 20% | Slides 2, 4–5. What-if recalculation, explanation at decision level and one lab-specific workflow. Innovation claim is a product hypothesis. |
| Technical implementation · 25% | Slides 3 and 5. All five inputs, time-aligned forecast, discrete decision variable, operating constraints, independent validation and fallback. |
| Business/user impact · 20% | Slides 2 and 4. One-buyer pilot and transparent energy arithmetic. Chart is illustrative. |
| Responsible AI, security and privacy · 10% | Slides 2–3 and 5. Aggregate occupancy, consent-based access, protected services, no automatic actuation in the demo, scoped human approval and audit. |
| Demo and scalability · 10% | Slides 4–5. Readable static flow, one recalculated outcome and a path from a lab pilot to other buildings through the same data contract. |

These are published PS09 weights. The basis for Round 1 screening is unconfirmed. [Official judging criteria](../context/OFFICIAL_JUDGING_CRITERIA.md)

### Claim lock

| Verified or proposed item | Required wording or evidence status |
| --- | --- |
| Challenge identity and deliverables | Unisys Track 05, PS09. Forecasting, optimization and a dashboard are required challenge outputs. A digital twin is optional. |
| Team identity | BLACKSWAN and confirmed participants from the organizer record. The shared research assumes four people. |
| 3.6, 1.6 and 2.0 kWh | “Illustrative scenario” stays adjacent. 90 minutes and eligible workstation boundary stay explicit. Use the formula and assumptions in notes. |
| 0.0 kWh in the alternate replay | A hypothetical decision under restored booking with no other eligible changes. |
| Forecast, solver, dashboard and audit | Use “proposed,” “planned” or “conceptual” where a static asset could look implemented. Add measured figures only after benchmark checks and cited results. |
| Market and revenue | Use purchaser and pilot hypothesis. Keep the friend’s proposed pricing ranges out of the deck until supported. |
| Hardware and privacy | Read-only hardware path is optional and conditional. Use aggregate occupancy. Live, simulated and predicted data get separate source labels. |
| 12% in the official example | Keep out of visible deck numbers. It is the organizer’s illustration. |

### Likely follow-up questions

- **What does the system actually know?** Bookings, aggregate occupancy evidence, approved equipment policy and timed readings. Protect critical or unverified loads.
- **Why not a fixed timer?** Replay a fixed timer against the same schedule changes and service minimums. For the proposed design, bookings and eligibility can change the optimum.
- **Where are your results?** The example is transparent arithmetic. Forecast evaluation and schedule replay are planned, with any future field savings reported only after metering and baseline adjustments.
- **How does the app scale?** Validate the same meter, room and asset schema per building. Establish runtime and mapping effort before proposing a portfolio rollout.
- **What if the data or solver fails?** Expire the affected advice, preserve service, and show the cause to facilities. Forecasting can fall back to the seasonal baseline where inputs allow.
- **Does the student experience improve?** The planned acceptance criteria check access, readiness and protected service in replay. Real impact needs operator and user evidence.

[Full judge Q&A](JUDGE_QA.md) · [Evaluation plan](../evaluation/BENCHMARK_PLAN.md)

## Final production and release checklist

- [ ] Use the unchanged original file as the copy source. Verify six slides, correct order, 16:9 geometry, original artwork, event marks and team fields.
- [ ] Inspect the default PowerPoint and PDF/static views. Ensure no text wrap changes the order, labels are legible, and no artwork collides with content or footer. Read all slides as thumbnails and then at 100%.
- [ ] Step through all diagrams in reading order. Verify stage names, card hierarchy, time scale and branches match the notes. Select every chart and diagram to confirm editability.
- [ ] Check the narrative arithmetic and provenance. Confirm that all simulated and conceptual artifacts are labeled and all release placeholders are replaced.
- [ ] Verify the team’s selected PS, any required switch or revision approval, NDA/IP and disclosure terms, upload limits, video instructions and approved team details before release. The public Unstop cutoff checked on 2 December is **4 December 2026 at 11:59 p.m. IST**. Team-specific instructions govern the actual filing.
- [ ] If recording is approved, capture the finished deck and track all cuts against the script. Check captions, audio, on-screen timing and whether shared links are accessible to the organizer under the agreed terms.
- [ ] Get team confirmation of the working name and submit only after approval.

### Source map

The shared **EcoCampus AI master context** contributed the what-if studio, data adapter, structured recommendation, operational controls, market entry and four-role plan, especially §§21–24 and §§27–36. The existing **LabShift Energy blueprint** contributes the lab-first story, constrained optimization, evidence lanes, conservative holds and tested-claims policy. For official wording, use the supplied PS09 PDF and the public organizer sources.

[Supplied PowerPoint template](templates/CODERED%2726%20PPT%20Template.pptx) · [Archived PS09 export](../references/official/PS09_WEB_EXPORT.pdf) · [LabShift blueprint](../BLACKSWAN_WINNING_BLUEPRINT.md) · [Entry readiness](../planning/ROUND_READINESS.md) · [Unstop listing](https://unstop.com/hackathons/codered26-bms-insitute-of-technology-and-management-1810268/amp)
