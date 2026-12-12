# LabShift Energy deployment

## Mission 08 deployment target

Run the whole FastAPI service on a single always-on Linux host with one Uvicorn worker and a persistent local SQLite WAL database. Caddy terminates HTTPS and proxies the frontend and API to loopback. The [service unit](../deploy/labshift.service), [Caddyfile](../deploy/Caddyfile) and [environment example](../deploy/demo.env.example) are versioned. Caddy 2.11.9 was tested on loopback with a temporary trusted certificate. The proxy caps request bodies at 64 KiB, emits HSTS and removes the operator key from access logs.

| Option | Resources, storage and costs checked 12 Dec 2026 | Competition fit |
| --- | --- | --- |
| Existing approved Linux VM or DigitalOcean Basic Regular | Recommended capacity is 1 vCPU and 2 GiB. DigitalOcean lists that at US$12/month with 50 GiB SSD. The 1 GiB / 1 vCPU / 25 GiB option is US$6/month before domain, taxes or extras. Use the existing local disk and a stable hostname. | Best control over native libraries, logs, SQLite and uptime. Provider purchase, DNS and SSH permissions require authorization. ARM64 execution is verified. Perform the venue smoke on AMD64 before sharing an AMD64 host. [Pricing](https://www.digitalocean.com/pricing/droplets) · [VM creation](https://docs.digitalocean.com/products/droplets/how-to/create/) |
| Render paid Docker web service | 0.5 CPU / 512 MB for US$7/month, or 1 CPU / 2 GB for US$25/month. Paid disks are US$0.25 per GB-month. The service has a managed HTTPS hostname. | Faster when DNS or VPS access is unavailable. Use one Docker service, the tagged source, and a writable disk at `/data`. Verify architecture, volume ownership, HTTPS forwarding and warm/cold memory at the destination. Prefer 2 GB until 512 MB headroom is demonstrated. [Docker pricing](https://render.com/hosting/docker) · [Disk billing](https://render.com/pricing?sid=fd383399-34c2-4faf-9a0e-f6893ade3d1a) · [Disks](https://render.com/docs/disks) · [Web services](https://render.com/docs/web-services) |
| Render free web service | Provider describes 15 minutes of idle time before suspension and about one minute to wake, with an ephemeral filesystem and no persistent disk. | Suitable for experiments. The intended judging release uses persistent local history. [Free-instance behavior](https://render.com/docs/free) |
| Local screen-share or recorded replay | Existing machine, no cloud fee. Independent state can use a disposable SQLite database. | Verified fallback. [Demo plan](../presentation/DEMO_PLAN.md) |

## Primary deployment on an authorized host

1. Provision the approved ARM64 or AMD64 Debian host, create the `labshift` service account, and place a clean checkout of tag `labshift-mission08-deploy` in `/opt/labshift`. Grant the service account read access to the source and the maintainer write access while installing dependencies. Keep the server running across the evaluation period. Point the approved DNS name to the reverse proxy and allow the proxy on ports 80 and 443.
2. Install Debian `libgomp1` and Caddy 2.10 or later, using 2.11.9 to match the tested proxy. Install Python 3.12 outside the service user's home so the systemd sandbox can read the interpreter. Use the following as the account authorized to build the release.

   ```sh
   cd /opt/labshift
   export UV_PYTHON_INSTALL_DIR=/opt/labshift/python
   uv python install 3.12
   uv venv --python 3.12 .venv
   uv pip sync --python .venv/bin/python requirements-labshift.txt
   uv pip check --python .venv/bin/python
   ```

3. Install the [service unit](../deploy/labshift.service) and create the environment file from the [example](../deploy/demo.env.example). Set the exact public hostname and a stable random session secret of at least 32 bytes. Use the host’s secret channel. The service manager creates the writable state directory. Keep clip and authenticated local operator settings absent on an anonymous judging deployment. Store optional restricted-rehearsal credentials in the same secret channel.

   ```sh
   sudo install -d -m 0700 /etc/labshift
   sudo install -m 0600 deploy/demo.env.example /etc/labshift/demo.env
   sudoedit /etc/labshift/demo.env
   sudo install -m 0644 deploy/labshift.service /etc/systemd/system/labshift.service
   sudo systemctl daemon-reload
   sudo systemctl enable --now labshift
   ```

4. Install the [Caddyfile](../deploy/Caddyfile) and replace its first-line environment placeholder with the approved hostname for a standard Caddy service install. Check the existing proxy configuration before adding this site block. Validate and reload the proxy. Caddy passes the public host and scheme to the loopback server. Use `journalctl -u labshift` and `journalctl -u caddy` to inspect failures. [Caddy HTTPS reverse proxy](https://caddyserver.com/docs/quick-starts/reverse-proxy)

   ```sh
   sudo caddy validate --config /etc/caddy/Caddyfile
   sudo systemctl reload caddy
   ```

## Managed alternative configuration

Use Docker runtime, select the authorized repository/branch, set Dockerfile path to `Dockerfile.labshift`, set one instance and set the health check path to `/readyz`. Attach a writable persistent disk at `/data` and set `LABSHIFT_DB_PATH=/data/state.sqlite3`, `LABSHIFT_MODEL_DIR=/data/models`, the exact allowed host, and `LABSHIFT_DEMO_SESSION_KEY`. Use the platform-provided port. The app must receive a trusted forwarded HTTPS scheme on write requests. Establish the provider's actual proxy trust boundary before setting `FORWARDED_ALLOW_IPS`. The VPS path has a tested 64 KiB proxy cap. Apply an equivalent ingress cap and verify it on a managed target. [Render Docker runtime](https://render.com/docs/docker) · [Render web services](https://render.com/docs/web-services)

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
./run_labshift.sh -m labshift.deployment_check   --url https://demo.example.org --cookie-jar "$demo_check/session.cookies" --timings
```

Restart the service, wait for readiness and repeat with `--verify-existing RUN_ID` and the same cookie file. Use the first command's `saved_run_id`. Repeat from a second independent browser profile and cookie jar. Verify the nine routes, core campus forms, 96 forecast points, native CP-SAT, the 3.6 to 1.6 kWh path, independent validation, rebooking Hold, old approval rejection, reset, saved history, mobile usability, browser console and failed requests. Record cold load, warm operations and RSS on that host. Share the URL after those checks pass. The minimum handoff is an authorized hostname, an ARM64 or AMD64 Linux target and access via the team's credential channel. The separate localhost screen-share remains ready when the host is unavailable.

## Verified native runtime

The local Linux smoke used a Debian 13 ARM64 virtual machine on Apple silicon. The Mission 08 loopback proxy and regression evidence is recorded in the release report. [Mission 08 report](../MISSION_08_DEPLOYMENT_REPORT.md) The guest ran the same official Debian/Python 3.12.16 filesystem pinned in `Dockerfile.labshift`, native Linux wheels from the project lock, and Debian `libgomp1` 14.2.0-19. Package resolution and clean wheel installation also passed for Linux x86-64. Application execution was verified on ARM64.

The nonroot FastAPI service started, initialized SQLite WAL and served its liveness probe, readiness probe and console assets. The HTTP check exercised the 96-interval forecast, actual CP-SAT and independent validation, the 3.6 → 1.6 kWh canonical advisory, operator approval, replacement lab allocation, Hold, stale approval rejection, and reset. The invalidated advisory remained available after restarting the service against the same SQLite database. Docker daemon image execution and the external HTTPS destination remain pending.

`pip check` passed. The Mission 08 standard Linux suite passed 76 tests with one optional clip test skipped. With OpenCV installed, all 77 passed. A loopback proxy simulation rejected a missing operator key and a mismatched origin, then accepted the correctly forwarded HTTPS request. In the Mission 08 VM, five starts took 1.035–1.633 seconds to readiness and one worker sample used about 213 MiB RSS after the canonical smoke. A destination host needs its own resource measurement.

## Build and smoke a disposable container

Run from the root of this repository with a Docker-compatible container runtime. The image uses a verified multi-architecture base digest, installs the pinned wheels and checks the native LightGBM and OR-Tools imports during the build. It runs as an unprivileged user.

```sh
docker build -f Dockerfile.labshift -t labshift:mission08 .
docker volume create labshift-m08-smoke-data
docker run -d --name labshift-m08-smoke -p 127.0.0.1:8788:8788 \
  --mount source=labshift-m08-smoke-data,target=/data labshift:mission08
curl -fsS http://127.0.0.1:8788/readyz
docker exec labshift-m08-smoke python -m labshift.deployment_check
docker restart labshift-m08-smoke
docker exec labshift-m08-smoke python -m labshift.deployment_check --verify-existing RUN_ID
```

Replace `RUN_ID` with the smoke command’s `saved_run_id`. Wait for `/readyz` after each start. The smoke phase creates and resets a synthetic run, so use a disposable instance. The restart phase only reads saved history. Stop the container with `docker stop labshift-m08-smoke` after the check.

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
