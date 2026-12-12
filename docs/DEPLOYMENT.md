# LabShift Energy deployment

## Verified Linux runtime

The local Linux smoke used a Debian 13 ARM64 virtual machine on Apple silicon. The guest ran the same official Debian/Python 3.12.16 filesystem pinned in `Dockerfile.labshift`, native Linux wheels from the project lock, and Debian `libgomp1` 14.2.0-19. Package resolution and clean wheel installation also passed for Linux x86-64. Application execution was verified on ARM64.

The nonroot FastAPI service started, initialized SQLite WAL and served its liveness probe, readiness probe and console assets. The HTTP check exercised the 96-interval forecast, actual CP-SAT and independent validation, the 3.6 → 1.6 kWh canonical advisory, operator approval, replacement lab allocation, Hold, stale approval rejection, and reset. The invalidated advisory remained available after restarting the service against the same SQLite database. Docker daemon image execution and the external HTTPS destination remain pending.

`pip check` passed. The standard Linux suite passed 73 tests with one optional clip test skipped. With OpenCV 4.13.0.92, all 74 passed. A loopback proxy simulation rejected a missing operator key and a mismatched origin, then accepted the correctly forwarded HTTPS request. In this VM, three process starts took 1.046–1.150 seconds to readiness and the worker used about 213 MiB RSS after the canonical smoke. A destination host needs its own resource measurement.

## Build and smoke a disposable container

Run from the root of this repository with a Docker-compatible container runtime. The image uses a verified multi-architecture base digest, installs the pinned wheels and checks the native LightGBM and OR-Tools imports during the build. It runs as an unprivileged user.

```sh
docker build -f Dockerfile.labshift -t labshift:mission06 .
docker volume create labshift-m06-smoke-data
docker run -d --name labshift-m06-smoke -p 127.0.0.1:8788:8788 \
  --mount source=labshift-m06-smoke-data,target=/data labshift:mission06
curl -fsS http://127.0.0.1:8788/readyz
docker exec labshift-m06-smoke python -m labshift.deployment_check
docker restart labshift-m06-smoke
docker exec labshift-m06-smoke python -m labshift.deployment_check --verify-existing RUN_ID
```

Replace `RUN_ID` with the smoke command’s `saved_run_id`. Wait for `/readyz` after each start. The smoke phase creates and resets a synthetic run, so use a disposable instance. The restart phase only reads saved history. Stop the container with `docker stop labshift-m06-smoke` after the check.

## Controlled evaluation host

| Setting | Deployment value |
| --- | --- |
| Runtime | One Linux container or one Python 3.12 process with `libgomp1`. One Uvicorn worker and one durable local SQLite database per instance. |
| `PORT` | Container listen port, default `8788`. Align with the platform health and upstream routes. The local launcher uses `LABSHIFT_PORT`. |
| Storage | Mount a writable persistent volume at `/data` for `state.sqlite3`, its WAL and the optional model cache. Give the container user ownership when mounting an existing directory. |
| `LABSHIFT_ALLOWED_HOSTS` | Exact, comma-separated hostnames. Preserve the external `Host` at the proxy. Include the health checker hostname when it differs. |
| `LABSHIFT_OPERATOR_KEY` | At least 24 characters, supplied through the platform’s secret store. The operator enters it in the console for that tab. Reads need a private hosting access boundary to protect the session. |
| HTTPS proxy | Terminate HTTPS at the trusted proxy and forward `X-Forwarded-Proto`. Configure Uvicorn `FORWARDED_ALLOW_IPS` to the actual trusted proxy addresses if it is off-loopback. The app verifies the origin on writes. |
| `LABSHIFT_AUTHORIZED_OCCUPANCY_CLIP` | Leave unset for the deterministic evaluation. Optional local replay requires separately installed OpenCV 4 and a permitted local file. |

Use one instance and data volume per independent demo session. Browser tabs attached to a single instance share its current replay. Start with synthetic fixtures and keep the camera path unset. After destination readiness, check read-only access, authorized writes, reset and restart on a private smoke instance before sharing the evaluation link.

## Native local fallback

The existing launcher uses Python 3.12 from `.venv`. Open the loopback console for a screen-share, with all synthetic cases available offline. A separate database path keeps the rehearsal independent of the working database.

```sh
demo_directory=$(mktemp -d)
LABSHIFT_DB_PATH="$demo_directory/state.sqlite3" ./run_labshift.sh
```

[Local runtime configuration](../README.md#runtime-and-controlled-hosting) · [Deployment smoke command](../labshift/deployment_check.py)
