# LabShift Energy deployment report

**BlackSwan · Code Red ’26 · Unisys PS09**

**Status.** The complete release passed local production-path acceptance. External deployment is pending an approved Linux host, public hostname and publication authorization. There is no verified public URL.

| Item | Release record |
| --- | --- |
| Frozen baseline | `f67834d8a5dba620022870182b925df988f5b515`, tag `labshift-mission07` |
| Deployment checkpoint | Local branch `deploy/mission08`, tag `labshift-mission08-deploy`. `git rev-parse labshift-mission08-deploy^{commit}` resolves the exact tagged revision. |
| Hosting provider | Pending selection and authorization. Preferred route is an approved Linux VM with persistent disk. A 2 GiB DigitalOcean Basic VM is the priced reference, and a 1 GiB VM is the lower-cost option. A paid Render Docker service with a persistent disk is the managed alternative. [Provider comparison](docs/DEPLOYMENT.md#mission-08-deployment-target) |
| Production shape | Caddy 2.10+ terminates TLS and serves the same origin for the complete FastAPI frontend and backend. One nonroot Python 3.12 Uvicorn worker uses SQLite WAL on persistent local storage. Python packages are pinned, LightGBM uses Linux OpenMP, and OR-Tools runs in-process. |
| Docker status | The pinned Dockerfile and base image recipe are available. The workstation has no Docker-compatible engine. No engine build or container restart was performed. The Debian ARM64 VM verified the native alternative with the pinned image filesystem and Linux wheels. AMD64 application execution remains a destination check. |
| Public HTTPS and external acceptance | Pending a named destination and permission to publish there. Local HTTPS, Chrome and native Linux were verified separately. |

## Production-path evidence

- **TLS and request boundary.** Caddy 2.11.9 passed certificate chain and hostname verification using a temporary local trust anchor. It sent HSTS, forwarded HTTPS to loopback, rejected a 65,537-byte request with HTTP 413, and kept the browser’s session cookie value out of access logs. Application requests for isolated setup over direct plaintext were denied.
- **Signature replay.** From fresh sessions, the actual forecast and CP-SAT produced a **3.6 → 1.6 kWh** modeled schedule with preparation preserved. After fresh vacancy and approval, the replacement laboratory allocation invalidated the old advisory, returned **Hold**, and made stale approval return HTTP 409. The old history survived Uvicorn restart. Cross-session history reads and writes returned 404, and a reset left the other session’s active run intact.
- **Browser.** Chrome 158 verified all nine views at 390 and 1366 px. Timetable, laboratory allocation, library, sports, parking, monitoring, demand optimization, forecast controls and audit were exercised on loopback. No uncaught browser exceptions or unexpected failed network requests were recorded. External browser acceptance is pending.
- **Regression.** macOS ARM64 and Debian ARM64 each passed all **77** tests with OpenCV. Linux also passed **76** with the one optional clip test skipped. Pytest emitted dependency deprecation warnings. Linux verified nonroot startup, readiness, forecast, CP-SAT and persisted audit in both shared and isolated modes. [Executed local evidence](evidence/deployment_mission08.json)

## Local performance measurements

| Measurement | Result and boundary |
| --- | --- |
| Chrome console document | 2.2 ms to first response and 38.5 ms DOM ready in one local HTTP trace. Cold intelligence initialization happens after the document request. |
| Local Caddy HTTPS | Readiness in approximately 0.294 seconds. First new replay with an empty model cache took 712.61 ms. Warm replay initialization median 13.31 ms over two requests. Warm campus operation median 15.59 ms over three requests. |
| Forecast and solver | Local instrumented first pair of room forecasts took 638.66 ms total. Warm forecast median was 2.29 ms per room across 18 calls. Warm CP-SAT median was 0.73 ms over nine canonical solves. |
| Linux guest | Readiness 1.035–1.633 seconds across five starts. One post-replay nonroot process sample used about 213 MiB RSS. |

All measurements are from local drivers. They do not establish internet latency, a hosting SLA or campus-wide capacity. The deployed smoke has a `--timings` option for collecting the same HTTP route metrics at the approved destination. [Timing details](evidence/deployment_mission08.json)

## Release decisions and limitations

The deployment uses Caddy and systemd on a single VM so the frontend, forecast, optimization, validator and decision history run together. Synthetic isolation is enabled through a stable host secret. SQLite and the browser session survive application restart, and the proxy path caps request bodies. The online demo uses no cameras, physical controls, raw imports or real campus data.

The model cache is optional and is rebuilt from deterministic synthetic input. The observed public-meter benchmark stays separate from energy, carbon, cost and meter outcomes in the campus replay. All such campus figures are modeled or simulated. The deployment branch adds only release tooling, configuration and documentation.

## Competition package

- **Primary.** Authorized HTTPS application after full destination acceptance. To advance, authorize publication and provide the approved hostname with an existing Linux target and access through the team’s secure channel, or authorize provisioning the chosen provider plan and hostname. [Exact deployment and external smoke](docs/DEPLOYMENT.md)
- **Secondary.** Verified local screen-share against a fresh SQLite database. [Local setup and run](README.md)
- **Emergency.** A 54-second captioned MP4 captured directly from the working console. It shows the solver, independent check, approval, replacement and Hold. The recording is silent for live narration and is delivered separately from Git. [Emergency recording](../LabShift_Energy_Mission08_Demo.mp4)
- **Submission.** The six-slide BlackSwan PDF remains the presentation reference. BlackSwan is the display name, and registered individuals are handled in the team’s submission channel. The supplied PS09 brief requests forecast, optimization and dashboard demonstrations. The team's deadline, slot and recording or upload format remain subject to the organizer's instructions. MARTIAN approval is recorded as team-confirmed for the selected scope. [Demo and narration scripts](presentation/DEMO_PLAN.md) · [Submission checklist](planning/COMPETITION_SUBMISSION_CHECKLIST.md) · [MARTIAN attribution](MARTIAN_FEATURE_PARITY.md)
