# BlackSwan Code Red ’26 submission checklist

**Track 05 · Unisys PS09 · LabShift Energy**

## Confirm the team’s instructions

- [ ] Check the organizer message or portal for the team’s exact Google Meet slot and submission cutoff in IST. The organizer mirror lists an online Google Meet round on 13–14 December. Earlier materials and team timing differ. The public schedule cannot establish this team’s individual slot. [Organizer schedule](https://codered26.vercel.app/#schedule)
- [ ] Confirm the accepted artifact set, destination, access permissions and naming. The supplied PS09 brief calls for a forecast demonstration, optimization demonstration and dashboard. The supplied brochure specifies a solution video with the prescribed Round 1 presentation. The team's Round 2 video length, file format, upload method and public-link requirements are open. [PS09 brief, pp. 5–7](../references/official/PS09_WEB_EXPORT.pdf) · [Participant brochure, submission and schedule](../references/official/Brochure%20CR%2726.pdf)
- [ ] Retain the team’s organizer approval for the MARTIAN reuse scope with any required submission disclosure. Confirm that sharing the source or a live URL is permitted through the selected channel. [Reuse and attribution](../MARTIAN_FEATURE_PARITY.md)

## Release and rehearse

- [x] Freeze a local release checkpoint and record how to reinstall and run it. [Deployment checkpoint](../MISSION_08_DEPLOYMENT_REPORT.md) · [README](../README.md)
- [x] Verify the cancellation, 2.0 modeled kWh opportunity, fresh approval, approved replacement allocation, Hold, stale approval rejection and archived history.
- [x] Keep the existing deck export as the presentation reference. Use the matching startup, demo, recording and fallback instructions. [Demo plan](../presentation/DEMO_PLAN.md)
- [x] Prepare the actual forecast scores, strongest-rule tie, peak sensitivity and limitations. [Benchmark evidence](../evaluation/BENCHMARK_PLAN.md)
- [ ] If a public link is required and authorized, provision the target and verify TLS, mobile navigation, forecasts, CP-SAT, session isolation, reset and restart on the actual destination. If the authorized option is a Meet screen-share, stage a clean local run and the recording fallback. [External acceptance](../docs/DEPLOYMENT.md#external-acceptance-after-authorization)
- [x] Capture a 54-second emergency recording of the running release. [Emergency demo MP4](../../LabShift_Energy_Mission08_Demo.mp4)
- [ ] Confirm any mandatory video duration and format before deciding whether to trim the recording or use the narration script. Review numeric claims, capture legibility and avoid showing access keys, private messages or team identifiers during the recording.

## Submission inventory

| Item | File or status |
| --- | --- |
| Project description, architecture, stack and limitations | [Deployment report](../MISSION_08_DEPLOYMENT_REPORT.md) · [Architecture](../docs/ARCHITECTURE.md) |
| Source if the organizer requests it | Local branch `deploy/mission08`, tag `labshift-mission08-deploy`. Share source through the authorized access channel. |
| PPT reference | Six-slide BlackSwan export in the workspace. Organizer upload receipt remains unverified. |
| Team identification | BlackSwan. Registered member and contact details are handled in the team’s private submission channel. |
| MARTIAN reuse | Team confirms organizer approval for the selected scope. Retain any written evidence in the authorized team channel. [Attribution](../MARTIAN_FEATURE_PARITY.md) |
| Benchmarks | [Forecast error](../evidence/forecast_review.json) · [Optimization including rule tie](../evidence/optimization_mission06.json) |
| Live URL | Pending authorized host and external acceptance. |

## Before sending

- [ ] Open each requested file and test reviewer access to any private links in a fresh browser.
- [ ] Upload or send only through the organizer-authorized destination. Save the release commit, URL if applicable, submission timestamp and receipt.
