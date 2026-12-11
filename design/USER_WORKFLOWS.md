# Product experience and conceptual wireframes

Manager workflow: review data health → choose imminent lab episode → compare protected baseline and alternative → inspect evidence and constraints → approve or decline → recheck on schedule change → review actual verification later.

| Screen / user goal | Display and primary action | States and acceptance |
| --- | --- | --- |
| Shift overview / facilities manager finds relevant decisions | Site/time scope, event priority, predicted load and data age. Select next actionable room. | Timestamp and source available. Pending, actionable, held and expired states have text labels. Empty state explains why. |
| Decision detail / manager resolves ambiguity | Current vs alternative parallel timeline, required-service blocks, optional load, kWh and uncertainty. Inspect evidence, confirm policy, approve or decline. | Keyboard navigation, focus, text alternate to chart. If late booking arrives, replace action with hold and a next step. |
| Verification / manager closes loop | Decision history, approved scope/window, baseline vs later measured load and comparison status. | Distinguish expected, observed and estimated savings. If no trustworthy meter boundary, mark not verified. |
| Source health / data owner fixes issues | Source freshness, slot loss, units and asset-to-meter provenance. Validate/import or leave held. | Error points to row/field and keeps original record. Avoid dumping restricted data. |

```text
SHIFT OVERVIEW         Building A · today · updated hh:mm
Data health            Meter current | Timetable revised | Occupancy aggregate
     Time       Room      Status      Decision                Expected value
     14:00      Lab A     Review      Cancelled block         2.0 kWh illustrative
     15:30      Lab B     Hold        Occupancy unknown       —
Open decision   |   Filter by room/status   |   Source health

LAB A · REVIEW         [Proposed — expires at hh:mm]
Time                       14:00           15:00           15:30
Current policy             active          active          ready
Alternative                standby         restore         ready
Protected service           lighting / ventilation / the next session
Evidence                   Booking revision · occupancy age · group power
Expected difference        2.0 kWh illustrative · assumptions and range
[Inspect source]           [Decline]          [Approve advisory]
```

Nightly signed-in product can use dark-ink labels on neutral backgrounds, with teal for feasible, amber for hold and red for invalid. Provide visual and text equivalents, high contrast, tabular kWh/kW, clear keyboard focus, readable units and no color-only labels. Wireframe values are placeholders. [MVP requirements](../docs/PRD.md)
