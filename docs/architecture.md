# Architecture

This project is intentionally small, inspectable, and easy to run on a local machine. It has both a Django web GUI and a CLI. Both interfaces use Django, SQLite, static templates, plain `JsonResponse` APIs, and the same Python probe/ranking services. Docker, external queues, and external workers are deliberately avoided so the whole system can be understood from the source tree.

Creator: **MinooGhandriz** / **مینو قندریز**

## High-Level Flow

```mermaid
flowchart LR
    A["Seed mirror catalog"] --> B["MirrorEndpoint rows"]
    B --> C["GUI or CLI scan action"]
    C --> D["Service-specific HTTP probes"]
    D --> E["ProbeRun and ProbeResult rows"]
    E --> F["Ranking service"]
    F --> G["Persian RTL dashboard"]
    F --> H["JSON API"]
    E --> I["Structured LogEvent rows"]
    D --> J["CLI progress bar"]
```

## Main Components

- `mirror_site.settings`: Django settings, SQLite database, static files, locale, timeout defaults.
- `mirror_site.urls`: root URL routing.
- `monitor.models`: database models for services, providers, endpoints, runs, results, settings, and logs.
- `monitor.services.seed_data`: deterministic seed catalog with source URLs.
- `monitor.services.probes`: service-specific HTTP checks and error handling.
- `monitor.services.scan_jobs`: global in-process GUI scan job state for live progress polling.
- `monitor.services.ranking`: score calculation and latest-result ranking.
- `monitor.services.logging`: log persistence helper.
- `monitor.views`: dashboard rendering and JSON API endpoints.
- `monitor.management.commands.seed_mirrors`: seed command.
- `monitor.management.commands.scan_mirrors`: scan and rank command with CLI progress.
- `run.py`: cross-platform wrapper for common project tasks.

## Data Model Breakdown

`Service` represents PyPI, npm, Debian, Ubuntu, or Docker and stores English name, Persian label, icon filename, and enabled flag.

`MirrorProvider` represents the organization that hosts one or more mirrors and stores English name, Persian name, and website.

`MirrorEndpoint` represents a concrete mirror endpoint. It stores provider, service, base URL, health path, source URL, official flag, and enabled flag.

`ProbeRun` represents one scan request. It stores service filter, trigger type, start time, and finish time.

`ProbeResult` represents the result of probing one endpoint in one run. It stores online/offline status, latency, download throughput, upload throughput, freshness, HTTP status, checked URL, error, and score.

`AppSetting` stores mutable settings such as `refresh_interval_seconds`.

`LogEvent` stores structured scan logs for the GUI and later reporting.

## Probe Design

The probe service does not treat every mirror like a generic website. Each service has a lightweight endpoint that better represents whether the mirror is useful.

- PyPI / pip: `/simple/pip/`, because pip installs packages through the simple repository API.
- npm: `/-/ping` or a lightweight registry endpoint.
- Debian: `dists/stable/Release`, because apt repositories publish release metadata under `dists/<suite>/Release`.
- Ubuntu: `dists/noble/Release`, because Noble is the LTS target used by the seed catalog.
- Docker: `/v2/`, because Docker Registry HTTP API v2 uses this base capability check.

## Failure Handling

The probe returns `offline` for:

- DNS failures.
- TCP connection failures.
- TLS validation failures.
- Request timeouts.
- HTTP status codes `>= 400`.
- Other `requests.RequestException` failures.

Timeouts are marked specially with `timed_out=True`. The GUI turns those into popups telling the user that the mirror did not respond within the standard timeout and that increasing timeout may help determine whether it becomes online.

Failures are stored instead of hidden. A red row with a reason is more useful than silently dropping the endpoint.

## Freshness

Freshness is meaningful for Debian and Ubuntu because their `Release` files normally include a `Date` header. The app parses that date and stores age in seconds.

For PyPI, npm, and Docker, freshness is usually `N/A` because a single lightweight health endpoint does not prove repository sync age.

## Download And Upload

Download throughput is estimated from the response body read during the probe. The implementation reads at most a bounded sample rather than downloading large packages.

Upload throughput is intentionally `N/A` and has default score weight `0`. Public package mirrors are normally read-only for ordinary clients, and upload tests would be unsafe or misleading.

## Ranking Formula

Default weights:

- Availability: 40%
- Latency: 25%
- Download throughput: 25%
- Freshness: 10%
- Upload throughput: 0%

Offline endpoints receive score `0`.

Online endpoints are normalized so lower latency is better, higher download throughput is better, and lower freshness age is better. Ranking output is always sorted by highest score first, then by lower latency.

## API Design

The API uses plain Django `JsonResponse` rather than Django REST Framework. This keeps dependencies small and makes every response shape easy to inspect.

Routes:

- `GET /api/mirrors/?service=all`
- `POST /api/runs/`
- `GET /api/runs/status/?service=...`
- `GET /api/runs/latest/?service=...`
- `GET /api/latency/sample/?service=...`
- `GET /api/settings/`
- `POST /api/settings/`

## GUI Behavior

The GUI is not only a passive report page. When the page opens and there are no stored probe results, the JavaScript controller automatically starts a global rank-all scan through `POST /api/runs/`.

During the scan:

- the status label changes to `در حال اسکن...`,
- the rank button is disabled,
- a colorful progress bar is displayed,
- ranking rows update while endpoint results arrive,
- timeout results create visible GUI popups,
- structured logs refresh from scan status polling.

The backend scan is global and runs independently from the page tab through `monitor.services.scan_jobs`. `POST /api/runs/` starts or returns the current scan job, and `GET /api/runs/status/` returns current progress, partial results, timeout alerts, and recent logs. Changing dashboard tabs does not cancel the scan.

The latency graph is separate from ranking scans. It is disabled by default and starts only when the user clicks `تاخیر زنده`. The default live sample interval is 5 seconds and can be changed from the GUI.

## CLI Design

`run.py` wraps common commands so Windows, Linux, and macOS users do not need to remember Django management command details.

Command responsibilities:

- `setup`: migrate database and seed mirrors.
- `serve`: start the Django development server.
- `seed`: refresh known mirror endpoint rows.
- `scan`: run probes and store results.
- `rank`: print latest ranking.
- `test`: run pytest.

The scan command supports loop mode:

```powershell
python run.py scan --service all --loop --interval 3600
```

When Rich is installed, CLI scans render a colorful progress bar and print per-endpoint status lines with online/offline colors, service labels, and latency. If Rich is unavailable, the command falls back to plain text.

## Logging

Scan activity is written to `LogEvent` rows with level, message, mirror name, endpoint URL, service, run id, progress counters, and timestamp.

The CLI uses Rich for colorful ranking/progress output when available. The web UI uses colored severity chips and timeout popups.

## UI Architecture

The frontend is intentionally simple:

- Django template in `templates/monitor/index.html`.
- CSS in `static/monitor/css/app.css`.
- Vanilla JavaScript controller in `static/monitor/js/app.js`.
- Canvas-based live latency chart.
- Generated SVG icons under `static/monitor/icons/`.

There is no runtime React. React is used only by the optional icon generation script.

## Testing Strategy

Tests focus on behavior rather than implementation details:

- Ranking math and ordering.
- Probe success and failure paths using mocked sessions.
- API response behavior.
- CLI argument behavior.
- Seed fixture quality.
- RTL template markers.

This gives confidence that future changes do not quietly hide mirror failures, break score calculation, or remove source attribution.
