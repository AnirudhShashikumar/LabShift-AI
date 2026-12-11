# MARTIAN reuse audit

**12 December 2026 update** · BlackSwan confirmed organizer permission for the selected Mission 05 reuse scope. The [current feature parity matrix](MARTIAN_FEATURE_PARITY.md) supersedes the exclusion and clearance notes below. The earlier tables describe the Mission 03 baseline.

11 December 2026, IST. Source snapshot is the sibling MARTIAN Git project's main at e31431d. The source tree was clean before development. Origin is retained in the source repository. LabShift runs independently from this directory and does not call the source application.

| Source component | Evidence from inspection and tests | Reuse decision |
| --- | --- | --- |
| prototype/app.py, prototype/resource_api.py | FastAPI/static separation, local host and origin checks, SQLite BEGIN IMMEDIATE, idempotent command receipts, transaction readback. These exercised real SQLite writes during source tests. | Adapted as LabShift app and store with per-run history, epoch compare-and-publish and fresh approval checks. |
| prototype/scenario.py, prototype/resources.py | Scenario fixture, clock, room state, local conflicts, transitions, audit and re-verification. Original simulator handles parking, classroom and general resource requests. | Adapted fixture/events and role-reviewed evidence. Academic revisions, time slots and energy contracts are new. |
| prototype/static/app.js, static/styles.css, static/resource-workspace.css | Same-origin JSON, navigation, panel UI, timelines and incident history. | Adapted interaction and information architecture with an independently branded LabShift console. |
| prototype/cctv_stream.py, detect_humans.py, fleet_vision.py and parking static media | Original test harness uses fakes for physical actions, camera and external endpoints. | Excluded. LabShift uses simulated aggregate occupancy and advisory-only operation. |
| prototype/hosted_store.py, server.py, vercel.json | Original Vercel/PostgreSQL path needs external setup. | Excluded. New container recipe includes native ML/solver dependencies and durable SQLite path. |
| Energy prediction, discrete optimization and independent validator | Source uses simulation and rule-driven decisions. No matching forecast model, energy CP-SAT planner or independent PS09 validator found. | New modules and tests. |

**Baseline verification.** In the original project, run `.venv/bin/python -B -m unittest discover -s prototype -t . -v` with external configuration unset. The verified run executed 37 test cases, 33 passed and four PostgreSQL integration checks were skipped without CAMPUSFLOW_TEST_DATABASE_URL. Unittests exercise controlled inputs and do not establish live hardware or hosted availability.

**Scope and attribution.** MARTIAN is a pre-existing project. Preserve its source, metadata and authorship. The original media, CCTV, recognition weights, actuator commands, secrets, deployments and dependency directories are outside the derivative. A standalone permissive license file was not found in the inspected source. The organizer's public FAQ disallows pre-existing projects, and the applicable treatment of these adaptations has not been cleared. Keep this derivative private and seek written organizer guidance on its eligibility before submitting a repo, URL or demo. [Code Red public FAQ](https://codered26.vercel.app/#faq)

[Feature mapping](MARTIAN_TO_LABSHIFT_MAPPING.md) · [Build tracker](BUILD_TRACKER.md)
