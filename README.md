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

## LabShift Energy prototype

The local LabShift derivative is independent of the MARTIAN checkout. It includes the five-input simulation, a 24-hour forecast, CP-SAT, the independent service check, scoped advisory review, rebooking-driven invalidation, simulated meter readback and evidence views. See the [reuse audit](MARTIAN_REUSE_AUDIT.md) and [feature mapping](MARTIAN_TO_LABSHIFT_MAPPING.md).

### Start the demo

On this workspace the Python 3.12 environment is installed. From this directory:

```sh
./run_labshift.sh
```

Open [the local operations console](http://127.0.0.1:8788/). A fresh clone can create an isolated Python 3.12 environment with `uv venv --python 3.12 .venv` and install with `uv pip sync --python .venv/bin/python requirements-labshift-dev.txt`. On macOS the runner checks for the OpenMP runtime bundled in the pinned scikit-learn wheel. Without that runtime LightGBM is reported unavailable and the valid seasonal fallback is served. This condition is visible in Energy Intelligence.

1. Start with the scheduled class and **Cancel class**. The live optimizer yields **3.6 → 1.6 kWh**, **2.0 kWh modeled difference** and **55.6%** for the eligible group. Preparation remains active.
2. **Add replacement booking**. The run switches to **Hold** and the previous advice appears as invalidated in **Evidence & audit**.
3. For the approval branch, reset, cancel, then **Confirm start-of-window vacancy** at 14:00. Approve the resulting new advisory. Open **Scenario lab** to record the simulated meter outcome.
4. Use Scenario Lab to test stale, occupied, protected workload, missing meter and missing weather cases, or start a new run with 2.0 kW active draw.

### Reproduce the evidence

```sh
./run_labshift.sh -m pytest -q
./run_labshift.sh -m labshift.bench
./run_labshift.sh -m labshift.forecast_bench --csv /path/to/Bear_clean_2016.csv --output evidence/forecast_benchmark.json
```

The dashboard reads [executed public forecast results](evidence/forecast_benchmark.json) and [simulated policy results](evidence/policy_benchmark.json). The DOE CSV URL and SHA-256 are recorded in the forecast results. The package ships aggregate benchmark results alongside locally generated simulation. Scoped website outputs are synthetic. The setup does not require a cloud key or a live weather feed.

State lives at `.labshift/state.sqlite3` by default. `LABSHIFT_DB_PATH` and `LABSHIFT_PORT` override runtime paths and port. The container recipe, `Dockerfile.labshift`, needs a persistent volume at `/data`. A controlled hostname requires an allowed host and an operator key for mutation requests. The loopback browser path is the verified demo configuration. Organizer clearance for competition reuse and hosted deployment are open.
