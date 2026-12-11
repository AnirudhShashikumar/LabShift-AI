# Energy, cost and carbon accounting

Define a physical measurement boundary and comparison interval before calculating value. Energy in kWh equals the sum of interval average power in kW times interval hours. Savings are paired baseline kWh minus alternative kWh. Percent reduction is relative to the named baseline boundary and horizon. Include startup costs, re-timed loads, and protected fixed loads in baseline and alternative. Compare aggregate demand on the tariff’s native peak interval, with kVA/power factor or billing floor rules only if applicable. A reduction in one peak interval may not lower the billed demand. A flat tariff assigns zero energy savings to pure load shifting.

Use invoice category, demand/contract minima, time-of-day tariff, applicable fuel adjustments and charges only after facility verification. A single flat rate is used below solely for arithmetic. Fixed fees remain part of the bill but should only appear in incremental savings if a documented mechanism changes them. [KERC tariff order dated 27 March 2025, archived copy](https://staging.opencity.in/dataset/bbafe98d-76ea-46dd-be4e-0eaff269e017/resource/1a486574-70b6-4734-a305-ab0f8b6aa2c4/download/3500f8d4-1d26-4ff8-a08f-8c2d8bac9fbd.pdf)

Use avoided kWh × applicable published kgCO₂/kWh as an estimated electricity emissions equivalent. For illustration, CEA v21 reports FY 2024–25 grid weighted average 0.710 tCO₂/MWh, numerically 0.710 kgCO₂/kWh. This average is distinct from an hour-specific marginal factor. Do not infer a carbon benefit for pure shifting from a flat factor. [CEA v21 report, Summary Table S](https://cea.nic.in/api/cdm-report-version/view-pdf/hi/78#page=1)

## Transparent worked values

All scenarios are hypothetical. “Year” means the stated number of eligible events, with no assumption about the actual number at any named campus.

| Boundary | Illustrative drivers | Annual avoided energy at expected case | Expected energy bill effect at ₹8/kWh | Grid-average equivalent |
| --- | --- | ---: | ---: | ---: |
| Classroom | 0.8 kW avoidable for one hour, 100 confirmed events | 80 kWh | ₹640 | 56.8 kgCO₂ |
| Computer lab | 2 kW incremental load for one hour, 100 confirmed events | 200 kWh | ₹1,600 | 142 kgCO₂ |
| Academic building | 10 classrooms × 80 plus 4 labs × 200, all independently eligible and within one boundary | 1,600 kWh | ₹12,800 | 1.136 tCO₂ |
| Representative three-building campus | Building A above plus separately assumed 900 and 2,200 kWh for other building mixes | 4,700 kWh | ₹37,600 | 3.337 tCO₂ |

| Scenario | kWh | Rate | Gross annual savings | One-time / annual cash cost | Simple payback if positive |
| --- | ---: | ---: | ---: | ---: | --- |
| One building, conservative | 900 | ₹6 | ₹5,400 | ₹40,000 / ₹5,000 | 100 years, effectively unviable |
| One building, expected | 1,600 | ₹8 | ₹12,800 | ₹40,000 / ₹5,000 | 5.13 years |
| One building, optimistic | 2,400 | ₹10 | ₹24,000 | ₹40,000 / ₹5,000 | 2.11 years |
| Campus, conservative | 2,600 | ₹6 | ₹15,600 | ₹1,20,000 / ₹15,000 | 200 years, effectively unviable |
| Campus, expected | 4,700 | ₹8 | ₹37,600 | ₹1,20,000 / ₹15,000 | 5.31 years |
| Campus, optimistic | 7,200 | ₹10 | ₹72,000 | ₹1,20,000 / ₹15,000 | 2.11 years |

These are assumed costs, eligibility and tariffs. Payback = upfront ÷ (gross energy savings minus incremental annual operating cost), excluding financing, replacements and labor savings. Expected one-building break-even on recurring energy cost at ₹8 is 625 kWh/year. Three-year recovery at the same assumed cost requires about 2,292 kWh/year. Record field observations before commitment, and include operational effort reduction only after measurement. Apply measured-minus-adjusted-baseline methodology with weather, schedule, occupancy, meter reliability and uncertainty documented. [FEMP M&V guidance](https://www.energy.gov/cmei/femp/articles/mv-guidelines-measurement-and-verification-performance-based-contracts-version-0) · [Three episode examples](../docs/OPTIMIZATION_DESIGN.md)
