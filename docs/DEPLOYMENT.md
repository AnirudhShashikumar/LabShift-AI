# LabShift Energy deployment

## Mission 07 hosted architecture

Run one nonroot Python 3.12 service and SQLite WAL on persistent local disk. Serve the FastAPI frontend and API together through an HTTPS reverse proxy on the same host. Start with one worker and 1 GiB RAM for a low-traffic judge instance and measure peak usage during the destination smoke. The prior Linux guest used about 213 MiB process RSS after smoke, which excludes the OS and reverse proxy. Keep the service running during review and load a fresh synthetic run once after startup. The first forecast can build its cache from deterministic synthetic inputs. Public DOE benchmark results ship as JSON. An example recurring cost is US$6/month before tax, domain and extras for DigitalOcean's 1 GiB Basic VM, as listed on 12 December 2026. [Provider pricing](https://www.digitalocean.com/pricing/droplets)

### Native Linux setup

Use a dedicated service user called `labshift`, an authorized checkout at `/opt/labshift`, and the approved host name in place of `demo.example.org`. On Debian install `libgomp1` and an HTTPS proxy such as Caddy. Supply Python 3.12 and `uv` in the service user's environment. Run these dependency steps as that user.

```sh
cd /opt/labshift
uv venv --python 3.12 .venv
uv pip sync --python .venv/bin/python requirements-labshift.txt
uv pip check --python .venv/bin/python
```

Create `/var/lib/labshift` owned by the service user and `/etc/labshift/demo.env` readable only by the service manager. Store a freshly generated signing key in that file through a secret manager or secure editor. `openssl rand -hex 32` generates a suitable value. Keep it stable over restarts. Deployment remains limited to the authorized host.

```dotenv
LABSHIFT_ALLOWED_HOSTS=demo.example.org
LABSHIFT_DEMO_SESSION_KEY=REPLACE_WITH_GENERATED_SECRET
LABSHIFT_DB_PATH=/var/lib/labshift/state.sqlite3
LABSHIFT_MODEL_DIR=/var/lib/labshift/models
FORWARDED_ALLOW_IPS=127.0.0.1
```

```ini
[Unit]
Description=LabShift Energy judging demo
After=network.target

[Service]
User=labshift
Group=labshift
WorkingDirectory=/opt/labshift
EnvironmentFile=/etc/labshift/demo.env
ExecStart=/opt/labshift/run_labshift.sh
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Save this unit as `/etc/systemd/system/labshift.service`. Provision DNS and expose the proxy on 80 and 443. Bind the application to loopback. Set the authorized hostname in the Caddyfile, validate its configuration and reload the service. [Caddy reverse proxy and HTTPS](https://caddyserver.com/docs/quick-starts/reverse-proxy)

```caddyfile
demo.example.org {
    reverse_proxy 127.0.0.1:8788
}
```

```sh
sudo systemctl daemon-reload
sudo systemctl enable --now labshift
sudo caddy validate --config /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

### Isolated judging mode

- A signed HttpOnly, SameSite=Strict browser cookie owns each session's runs and audit histories. Remote cookies require HTTPS. Use separate private windows or browser profiles to represent independent judges. Tabs sharing a cookie share the active replay.
- Reset creates a new run for that session and preserves its previous history. Other sessions receive 404 for that history and for attempted commands against that run. Booking and approval still use transactional revision checks. Each session can create up to 20 runs.
- The hosted dataset is synthetic. Startup rejects a configured local camera clip in this mode. Raw input imports and manually supplied booking identifiers or operator-reported meter data are unavailable. An optional `LABSHIFT_OPERATOR_KEY` can gate writes for a restricted rehearsal. Omit it for independent judges who should run the replay without a key.
- Sessions share the host's worker, filesystem, and SQLite writer. Public deployment is a temporary evaluation service. Use the existing access boundary, cap request rates at the selected host if needed, and retire or back up its demo DB after the event. Changing the signing key starts new browser sessions. Keep the previous securely stored key with its retained deployment if access to prior sessions is needed.

### External acceptance after authorization

Use the actual HTTPS origin with hostname and certificate verification enabled. Open it in independent browser profiles and verify all nine views at desktop and mobile widths. Run the following from a fresh authorized tool session. The cookie file grants access to that disposable smoke run, so use a private directory.

```sh
demo_check=$(mktemp -d)
curl --fail --silent --show-error https://demo.example.org/healthz
curl --fail --silent --show-error https://demo.example.org/readyz
./run_labshift.sh -m labshift.deployment_check   --url https://demo.example.org --cookie-jar "$demo_check/session.cookies"
```

Restart the service, wait for readiness and repeat with `--verify-existing RUN_ID` and the same cookie file. Use the first command's `saved_run_id`. Verify cold first load, forecast and CP-SAT, golden cancellation and rebooking, independent reset, preserved history, mobile usability and browser console. Share the URL after those checks pass. The minimum handoff is an authorized hostname, an ARM64 or AMD64 Linux target and access via the team's credential channel. The separate localhost screen-share remains ready when the host is unavailable.

## Verified Linux runtime

The local Linux smoke used a Debian 13 ARM64 virtual machine on Apple silicon. The guest ran the same official Debian/Python 3.12.16 filesystem pinned in `Dockerfile.labshift`, native Linux wheels from the project lock, and Debian `libgomp1` 14.2.0-19. Package resolution and clean wheel installation also passed for Linux x86-64. Application execution was verified on ARM64.

The nonroot FastAPI service started, initialized SQLite WAL and served its liveness probe, readiness probe and console assets. The HTTP check exercised the 96-interval forecast, actual CP-SAT and independent validation, the 3.6 → 1.6 kWh canonical advisory, operator approval, replacement lab allocation, Hold, stale approval rejection, and reset. The invalidated advisory remained available after restarting the service against the same SQLite database. Docker daemon image execution and the external HTTPS destination remain pending.

`pip check` passed. The standard Linux suite passed 73 tests with one optional clip test skipped. With OpenCV 4.13.0.92, all 74 passed. A loopback proxy simulation rejected a missing operator key and a mismatched origin, then accepted the correctly forwarded HTTPS request. In this VM, three process starts took 1.046–1.150 seconds to readiness and the worker used about 213 MiB RSS after the canonical smoke. A destination host needs its own resource measurement.

## Build and smoke a disposable container

Run from the root of this repository with a Docker-compatible container runtime. The image uses a verified multi-architecture base digest, installs the pinned wheels and checks the native LightGBM and OR-Tools imports during the build. It runs as an unprivileged user.

```sh
docker build -f Dockerfile.labshift -t labshift:mission07 .
docker volume create labshift-m07-smoke-data
docker run -d --name labshift-m07-smoke -p 127.0.0.1:8788:8788 \
  --mount source=labshift-m07-smoke-data,target=/data labshift:mission07
curl -fsS http://127.0.0.1:8788/readyz
docker exec labshift-m07-smoke python -m labshift.deployment_check
docker restart labshift-m07-smoke
docker exec labshift-m07-smoke python -m labshift.deployment_check --verify-existing RUN_ID
```

Replace `RUN_ID` with the smoke command’s `saved_run_id`. Wait for `/readyz` after each start. The smoke phase creates and resets a synthetic run, so use a disposable instance. The restart phase only reads saved history. Stop the container with `docker stop labshift-m07-smoke` after the check.

## Shared operator mode and runtime reference

| Setting | Deployment value |
| --- | --- |
| Runtime | One Linux container or one Python 3.12 process with `libgomp1`. One Uvicorn worker and one durable local SQLite database per instance. |
| `PORT` | Container listen port, default `8788`. Align with the platform health and upstream routes. The local launcher uses `LABSHIFT_PORT`. |
| Storage | Mount a writable persistent volume at `/data` for `state.sqlite3`, its WAL and the optional model cache. Give the container user ownership when mounting an existing directory. |
| `LABSHIFT_ALLOWED_HOSTS` | Exact, comma-separated hostnames. Preserve the external `Host` at the proxy. Include the health checker hostname when it differs. |
| `LABSHIFT_OPERATOR_KEY` | At least 24 characters, supplied through the platform’s secret store. The operator enters it in the console for that tab. Reads need a private hosting access boundary to protect the session. |
| HTTPS proxy | Terminate HTTPS at the trusted proxy and forward `X-Forwarded-Proto`. Configure Uvicorn `FORWARDED_ALLOW_IPS` to the actual trusted proxy addresses if it is off-loopback. The app verifies the origin on writes. |
| `LABSHIFT_AUTHORIZED_OCCUPANCY_CLIP` | Leave unset for the deterministic evaluation. Optional local replay requires separately installed OpenCV 4 and a permitted local file. |

These shared-mode defaults preserve local and controlled operator workflows. Use the isolated configuration above for independent browser sessions on a judging host.

## Native local fallback

The existing launcher uses Python 3.12 from `.venv`. Open the loopback console for a screen-share, with all synthetic cases available offline. A separate database path keeps the rehearsal independent of the working database.

```sh
demo_directory=$(mktemp -d)
LABSHIFT_DB_PATH="$demo_directory/state.sqlite3" ./run_labshift.sh
```

[Local runtime configuration](../README.md#runtime-and-controlled-hosting) · [Deployment smoke command](../labshift/deployment_check.py)
