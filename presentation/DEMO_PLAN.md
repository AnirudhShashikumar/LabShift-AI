# LabShift Energy judging demo

## Choose a demonstration path

| Path | Start state |
| --- | --- |
| Hosted HTTPS | Use the organizer-authorized URL after destination acceptance. Open a private browser profile for the live replay. The public URL is pending. [External acceptance](../docs/DEPLOYMENT.md#external-acceptance-after-authorization) |
| Local screen-share | Use the same release with a new database at loopback. Keep the confirmed slide deck and benchmarks open separately. |
| Emergency recording | Play the 54-second captioned screen recording of the running local release. The recording is silent so a presenter can narrate. [Emergency demo MP4](../../LabShift_Energy_Mission08_Demo.mp4) |

## Before the call or recording

Launch the app from the release checkout. Use a temporary database for rehearsal. Open Command Center and click **Reset run**. Verify Teaching Lab A, the 14:00 class, a Hold at 13:15 IST and the 14:00–15:30 comparison. Keep the nine-view console open at desktop width. With the isolated judging host, a new private browser window starts its own replay. [Deployment](../docs/DEPLOYMENT.md)

```sh
demo_directory=$(mktemp -d)
LABSHIFT_DB_PATH="$demo_directory/state.sqlite3" ./run_labshift.sh
```

The local origin is [http://127.0.0.1:8788](http://127.0.0.1:8788/). The team uses the exact slot and video instructions from the organizer.

## 60-second demo

| Time | Action | Say |
| --- | --- | --- |
| 0:00–0:12 | Point to Command Center, class and preparation, then cancel the 14:00 session. | “LabShift connects the timetable to an energy decision. This class was using a 90-minute equipment comparison window.” |
| 0:12–0:27 | Show 3.6 versus 1.6 kWh and the 15:00 preparation slots. | “CP-SAT finds a two-kilowatt-hour modeled opportunity. The next class’s preparation stays protected.” |
| 0:27–0:43 | Confirm start-of-window vacancy. Approve. Use **Open lab requests**. | “Fresh vacancy and an independent service check are required for the operator to approve the advisory.” |
| 0:43–1:00 | Request Lab A at 14:00–15:00, approve that exact option, and open Decision Center. | “The replacement allocation invalidates the earlier decision. LabShift goes to Hold and preserves the decision history.” |

If the time slot is strict, stage the request after cancellation before presenting the approval sequence. If the team has already entered the final branch during rehearsal, reset and show the approval record on a fresh run.

## 3-minute demo

1. **0:00–0:35.** Show the protected baseline, simulated-input label and one room in Digital Twin. Explain what facilities and academics share.
2. **0:35–1:20.** Cancel Lab A’s 14:00 booking. In Optimization Studio show OPTIMAL, the independent service checks, 3.6 → 1.6 kWh and the next preparation block.
3. **1:20–2:10.** Confirm vacancy and approve from Command Center. Open Lab Requests, submit Lab A's 14:00–15:00 request and approve the same room and time. Show the reason for Hold and the invalidated entry in Decision Center.
4. **2:10–3:00.** Show the observed public meter benchmark and the synthetic guarded-rule comparison in Impact & Evidence. Close with a supervised two-to-four-lab pilot and matched meter intervals.

## 5-minute technical walkthrough

Use the three-minute core. Before approval, open Energy Intelligence and show the selected room model, 96 predictions, chronological validation and calibration. After the reversal, start **Coordinated demand** in Scenario Lab, cancel the 14:00 class and inspect both the shared startup rule and the peak profile. Explain that CP-SAT and the strongest guarded rule reach **9.365 kWh and 7.260 kW**, with both objective stages proved by CP-SAT. The primary forecast ablation ties. In a separate stress case, background demand changes start order and moves the modeled peak **9.05 to 8.85 kW** at **9.49 kWh** in both plans. For meter readback, use a separate fresh approval branch and click **Record simulated meter outcome**. [Reachable proof and limitations](../MISSION_07_RELEASE_REPORT.md)

## Video recording script

The following is a modular script. Match the confirmed organizer duration and format before recording. Record the browser against the local release, with the console labels and numeric units readable. Include voice-over or captions that describe each action.

| Shot | Screen | Voice-over |
| --- | --- | --- |
| Problem | Command Center and classroom preparation slots | “A class cancellation releases workstation load, but a fixed schedule can leave it running. LabShift uses campus operations to decide when standby is eligible.” |
| Calculation | Cancel Lab A's class, then show six interval slots and the validator | “In this simulated room the current equipment uses 3.6 kWh over 90 minutes. The proposed schedule uses 1.6 kWh and keeps the 15:00 preparation block active.” |
| Review | Confirm vacancy and approve | “The software checks that the proposed schedule satisfies service constraints. A human reviews the current version after vacancy is confirmed.” |
| Reversal | Approve the replacement academic allocation, then show Hold and history | “A real backend reservation changes the same timetable that drives the solver. The previous advisory is invalidated. The audit records why.” |
| Evidence | Impact & Evidence, public model results, guarded comparison | “We measured forecast error on observed public research data and checked electrical decisions in a separate synthetic replay. The strongest guarded rules tie CP-SAT in the main case.” |
| Pilot | Simulated meter panel, then scoped impact | “The next proof is a facilities-led pilot with calibrated occupancy, mapped equipment and matched meter intervals.” |

Use the local console for an authorized screen share if the host is unavailable. If live rendering fails, present a recording of the same working release and identify it as a recording. For a one-click replay fallback after approval, use **Add replacement booking** and explain that the full allocation workflow was demonstrated separately.

## Judge questions

- **Why CP-SAT when the heuristic ties?** Both produce the same result in the headline fixture. CP-SAT represents all deadlines and the startup cap together and can certify objective quality when it returns OPTIMAL.
- **Why do two forecasting methods win?** MAE measures typical absolute error. RMSE emphasizes larger misses. The public holdout favors a seasonal median on the first and a weekly–residual blend on the second. The console uses per-room validation and labeled calibration from simulated traces.
- **What happens on a stale approval?** The saved recommendation and epoch must still match. The booking change supersedes earlier evidence and an attempted old approval returns a conflict.
- **What comes from MARTIAN?** Campus and resource workflows, aggregate occupancy concepts and operational history. LabShift adds forecasts, scheduling, service checks, versioned energy advice and meter accounting. [Feature parity](../MARTIAN_FEATURE_PARITY.md)
- **What is measured?** Forecast error on observed public meters and local software behavior. Equipment savings, peak, financial impact, carbon and meter readback in the app come from simulation. Onsite operations need a monitored facilities pilot.
- **Can another judge reset my demo?** Separate browser cookies bind runs and audit to their own sessions. Tabs in the same browser profile share the active run. [Deployment runbook](../docs/DEPLOYMENT.md)
