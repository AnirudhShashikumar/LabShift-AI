# BLACKSWAN · Code Red ’26

BLACKSWAN selected **Unisys Track 05, PS09 · Sustainable Smart Campus Operations**. The team’s Mission 02 plan recommends **LabShift Energy** as the working concept and includes six-slide content for the supplied template.

| Area | Start here |
| --- | --- |
| Mission 02 | [Winning blueprint](BLACKSWAN_WINNING_BLUEPRINT.md), [project status](context/PROJECT_STATUS.md) |
| Competition | [Official PS09 and traceability](context/PROBLEM_STATEMENT.md), [judging](context/OFFICIAL_JUDGING_CRITERIA.md), [event context](context/COMPETITION_CONTEXT.md) |
| Research | [Source index](references/SOURCE_INDEX.md), [literature](references/research/LITERATURE_SURVEY.md), [competitor analysis](strategy/COMPETITOR_ANALYSIS.md) |
| Product | [Concept ranking](strategy/CONCEPT_EXPLORATION.md), [PRD](docs/PRD.md), [architecture](docs/ARCHITECTURE.md) |
| Qualification | [Six-slide master](presentation/SLIDE_NARRATIVE.md), [claim register](presentation/CLAIM_REGISTER.md), [readiness](planning/ROUND_READINESS.md) |
| Delivery | [Benchmark](evaluation/BENCHMARK_PLAN.md), [development roadmap](docs/DEVELOPMENT_ROADMAP.md), [task list](planning/TASKS.md) |

## LabShift Energy release candidate

One console connects the campus timetable, lab allocation, library seats, sports inventory, parking, room observations and equipment state. Changes to scheduled use, occupancy or equipment can replan or invalidate a scoped energy advisory. BlackSwan confirmed organizer approval for the selected MARTIAN reuse scope. [Feature parity and attribution](MARTIAN_FEATURE_PARITY.md) · [Mission 08 deployment status](MISSION_08_DEPLOYMENT_REPORT.md) · [Judge demo scripts](presentation/DEMO_PLAN.md) · [Submission checklist](planning/COMPETITION_SUBMISSION_CHECKLIST.md)

### Start the demo

Use Python 3.12. This workspace already has its virtual environment. For a fresh checkout, install the pinned dependencies first.

```sh
uv venv --python 3.12 .venv
uv pip sync --python .venv/bin/python requirements-labshift-dev.txt
./run_labshift.sh
```

Open [the local operations console](http://127.0.0.1:8788/), [liveness](http://127.0.0.1:8788/healthz) and [SQLite readiness](http://127.0.0.1:8788/readyz). The service initializes its database and creates the first scenario on demand. **Reset run** creates a new replay and keeps previous history. On macOS the runner looks for OpenMP in the pinned scikit-learn wheel. Energy Intelligence reports unavailable LightGBM and serves the valid seasonal fallback if the native library is missing. The local demo requires no service credentials, class recordings or prebuilt model artifacts.

1. In **Campus Operations → Timetable**, cancel Teaching Lab A’s 14:00 class. The live solver produces **3.6 → 1.6 kWh** over the 90-minute window. The **2.0 kWh** difference (55.6%) applies to the eligible group. Preparation remains active.
2. In **Command Center**, click **Confirm start-of-window vacancy** and approve the fresh advisory. Use **Open lab requests** on the approved advisory. Request Lab A at 14:00–15:00 and approve that allocation. See **Hold**. Review the invalidated advisory under **Decision Center**.
3. In a fresh run, cancel, confirm vacancy and approve again. Use **Scenario Lab → Record simulated meter outcome** to exercise the readback branch. **Live Monitoring** supports individual interval reports and reports coverage. **Impact & Evidence** shows the executed benchmarks.
4. Select **Coordinated demand** in **Scenario Lab**, start a new run and cancel the 14:00 class. In **Optimization Studio**, compare 16.500 and 9.365 modeled kWh across four controllable groups and inspect the shared circuit limit. **Impact & Evidence** includes the guarded block search tie and forecast ablation. Use **Live Monitoring** to send an aggregate count or review a permitted local recording.

### Reproduce the evidence

```sh
./run_labshift.sh -m pytest -q
./run_labshift.sh -m labshift.bench --out /tmp/labshift-policy-reproduction.json
./run_labshift.sh -m labshift.mission06_bench
./run_labshift.sh -m labshift.forecast_review --csv /path/to/Bear_clean_2016.csv --output /tmp/labshift-forecast-review.json
./run_labshift.sh -m labshift.mission05_bench --repeat 5
./run_labshift.sh -m labshift.forecast_bench --csv /path/to/Bear_clean_2016.csv --output /tmp/labshift-original-forecast.json
```

[Public forecast metrics](evidence/forecast_benchmark.json) · [Simulated policy comparisons](evidence/policy_benchmark.json) · [Executed cross-module timings](evidence/operational_benchmark.json). The DOE CSV URL and SHA-256 are in the forecast artifact. Campus inputs and meter readback use a separate synthetic fixture. Install OpenCV 4 in the same environment to include the optional clip integration test.

### Runtime and controlled hosting

Set `LABSHIFT_DEMO_SESSION_KEY` to a stable random secret of at least 32 bytes to enable independent browser replays. Supply exact allowed hostnames and an HTTPS reverse proxy for remote access. Keep `LABSHIFT_AUTHORIZED_OCCUPANCY_CLIP` unset in isolated mode. For a normal local screen-share, the default launcher needs no secret. [Deployment and acceptance](docs/DEPLOYMENT.md)

The release was exercised on a local Debian 13 ARM64 guest with pinned Python 3.12 dependencies and through a locally trusted Caddy HTTPS proxy. A destination host approval is still required. Use the versioned Caddyfile and systemd unit to deploy the complete application. The deployment runbook gives the verified digest, HTTP smoke test and isolated instance configuration. [Deployment runbook](docs/DEPLOYMENT.md)

| Setting | Value or purpose |
| --- | --- |
| `LABSHIFT_PORT` / `LABSHIFT_BIND_HOST` | Local runner defaults to port 8788 and loopback. The container accepts `PORT`. |
| `LABSHIFT_DB_PATH` | Defaults to `.labshift/state.sqlite3`. Run history and command receipts persist here. Use a separate writable path for testing. |
| `LABSHIFT_MODEL_DIR` | Optional model cache path. The container uses `/data/models`. |
| `LABSHIFT_ALLOWED_HOSTS` | Comma-separated exact hostnames for a controlled deployment. Localhost and test hosts are the default. Include the health probe’s host if it differs. |
| `LABSHIFT_OPERATOR_KEY` | Required for a nonlocal allowed host. Store a random secret of at least 24 characters in the host’s secret manager. Enter it in the console to enable writes during that page session. Restrict site access at the hosting boundary for a private demo. |
| `LABSHIFT_AUTHORIZED_OCCUPANCY_CLIP` | Optional absolute path to an authorized local recording. Use a separately installed OpenCV 4 runtime. The browser receives aggregate observations. Leave this setting unset for the standard synthetic demo. |

From the repo root, build and run the same-origin app with one worker:

```sh
docker build -f Dockerfile.labshift -t labshift:mission08 .
docker volume create labshift-data
docker run --rm -p 127.0.0.1:8788:8788 \
  --mount source=labshift-data,target=/data labshift:mission08
```

For a controlled host, mount durable storage at `/data`, ensure the container user can write there, provide the exact public hostname and secret through the platform, and terminate HTTPS through its trusted proxy. Forward the public Host and scheme. Check `/healthz`, `/readyz`, read-only loading, operator review, reset, and persistence through one restart on the destination before sharing. Use the local replay as the screen-share fallback. Native Linux and macOS loopback runs have been verified. Docker-engine execution and verification on an authorized public HTTPS destination are pending.

If port 8788 is in use, set `LABSHIFT_PORT=8789` and open that port. A 403 on a hosted write calls for checking the operator key and forwarded HTTPS origin. An unwritable runtime path produces a startup or readiness error. Fix that path or mount ownership before opening the console.
