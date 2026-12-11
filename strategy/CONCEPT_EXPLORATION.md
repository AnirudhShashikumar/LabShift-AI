# Concept exploration and weighted selection

Ratings are internal design judgments from 0–10. A 5 has major gaps, an 8 is well specified with material validation pending, and a 10 requires exceptional evidence. Multiply each rating by the rubric weight and divide the sum by ten. These ratings describe proposed alignment.

| Concept, user and workflow | Inputs, validation, protection and deployment risk | Problem 15 | Innovation 20 | Technical 25 | Impact 20 | Safety 10 | Demo 10 | /100 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A. Day-ahead load forecast. Energy manager uses predicted weather and demand to shift flexible jobs through an LP. | Public load/weather forecast and facility job windows. Easy software demo and repeatable baseline. Preserve booked work. Limited room actionability. | 8 | 6 | 7 | 6 | 8 | 8 | 69.5 |
| B. Timetable reconciliation. Facilities catches cancellations and proposes schedule changes through rules and occupancy risk. | Timetable, overrides and room state. Easy replay and high clarity. Late use makes schedule-only actions risky. Low integration effort. | 9 | 6 | 7 | 8 | 8 | 9 | 76 |
| C. Counterfactual idle-load audit. Energy manager uses calendar-conditioned residuals and reviews one defensible observation per meter window. | Meter history and approved event labels. Abstain on ambiguous causes. Moderate build. Weak as a joint optimization and difficult to establish ground truth. | 8 | 8 | 8 | 7 | 8 | 7 | 77 |
| D. Peak-aware scheduler. Facilities moves explicitly flexible jobs with discrete optimization and deadline and peak constraints. | Equipment windows, interval meters, authorized tariff. Strong replay. Moderate build. Impact depends on actual flexible loads and demand charges. | 7 | 8 | 9 | 8 | 8 | 7 | 80 |
| E. HVAC twin. Building engineer applies weather forecast and calibrated thermal MPC to approved HVAC setpoints. | Needs zone thermal data, reviewed bounds and commissioning. High integration and calibration effort. Strong visuals, weak near-term evidence. | 7 | 9 | 6 | 8 | 6 | 8 | 73.5 |
| F. Privacy-preserving occupancy forecast. Operations fuses aggregate counts with timetable and applies protected scheduling. | Aggregate sensors and room labels, no identities. Reliable occupancy benchmark possible. Energy attribution weak without meters. | 8 | 8 | 7 | 7 | 8 | 7 | 74.5 |
| G. Smart-plug retrofit. Maintenance pairs low-risk meter forecasts with a whitelist planner. | Approved devices, electrical supervision and inventory. Physical demo advantage. Higher hardware cost, narrow footprint, and vendor dependency. | 7 | 6 | 7 | 7 | 6 | 8 | 68 |
| H. LabShift Energy. Facilities reviews a forecast of avoidable lab load and chooses an auditable minimum-service schedule. | Hybrid public forecast and labeled simulation. Software-only, medium effort. Protect scheduled and uncertain use. Paired demo. Transfer to a real campus remains unverified. | 9 | 8.5 | 8.5 | 8 | 9 | 9 | 85.75 |

| Independent stress scenario | H | D | C | Consequence |
| --- | ---: | ---: | ---: | --- |
| No campus data | 82.75 | 75 | 70 | H retains independent forecast evidence and paired synthetic policy validation. |
| No hardware | 85.75 | 80 | 77 | All three run in software. |
| Build time halves | 76.75 | 75 | 70 | Keep one lab, baseline forecast, protected solver and one decision view. |
| No cloud | 85.75 | 80 | 77 | Local solver, storage and issue-time weather cache. |
| Three members | 81.75 | 77 | 74 | H drops stretch work and combines UX and communications roles. |

## Shortlist review

- **H. The simulator could make any policy look good.** Freeze physical assumptions, use blind paired scenarios, evaluate real load forecasting separately and require a late occupancy case that produces a hold.
- **D. How many jobs can shift, and does the tariff reward this?** Validate these with a facility operator. A peak-only objective depends too heavily on these unknowns.
- **C. Is a high residual proof of waste?** Require independently evidenced equipment, a feasible alternative and bounded estimates. Incorporate this accounting into H.

Select H. LabShift Energy is a working name. Alternatives are ClassShift Energy and RoomReserve. A web search identified an existing campus-recruitment product named Campuswindow, so the initial working name was superseded. Formal branding clearance and team approval remain open. [Existing Campuswindow product](https://campuswindow.io/) · [Product strategy](PRODUCT_STRATEGY.md) · [Architecture](../docs/ARCHITECTURE.md)
