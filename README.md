# Iranian Package Mirror Monitor

[![English README](https://img.shields.io/badge/README-English-2563eb)](README.md)
[![Persian README](https://img.shields.io/badge/README-%D9%81%D8%A7%D8%B1%D8%B3%DB%8C-0f8f9d)](README-Fa.md)
[![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/SQLite-default-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Tests](https://img.shields.io/badge/tests-pytest-green?logo=pytest&logoColor=white)](tests/)
[![No Docker](https://img.shields.io/badge/Docker-not_required-lightgrey)](#quick-start)

Iranian Package Mirror Monitor is a complete **Django web GUI + CLI monitoring system** for ranking Iranian package mirrors across `PyPI/pip`, `npm`, `Debian`, `Ubuntu`, and `Docker`.

Creator: **MinooGhandriz** / **مینو قندریز**

## Feature Showcase

| Area | What It Does | Why It Matters |
| --- | --- | --- |
| Persian RTL GUI | Desktop dashboard with service tabs, KPI cards, live logs, live scan progress, and mirror status dots. | Makes the project presentation-ready and easy to understand visually. |
| CLI Mode | `python run.py scan`, `rank`, `seed`, `serve`, `setup`, and `test`. | Shows the system is useful beyond the browser and can be automated. |
| Real Mirror Probes | Uses service-specific health checks like `/simple/pip/`, `/-/ping`, `dists/noble/Release`, and `/v2/`. | Measures the actual package service path, not just a homepage. |
| Live Global Scan | GUI scans run globally in the backend, survive tab changes, and update table rows while probes finish. | Avoids frozen UI behavior and proves real monitoring architecture. |
| Smart Ranking | Scores availability, latency, download throughput, and freshness; upload is correctly `N/A`. | Transparent engineering decision with documented weights. |
| Reports Tab | Generates summary cards, service breakdowns, professor-ready highlights, print view, CSV, JSON, and Markdown exports. | Turns raw monitoring data into a deliverable report. |
| Live Latency Graph | Disabled by default; `تاخیر زنده` starts 5-second interval sampling with an adjustable interval. | Demonstrates real-time observability. |
| Timeout Popups | Mirrors that exceed the standard timeout show visible GUI warnings. | Network failures are not hidden. |
| Structured Logs | Colorful GUI logs and Rich-powered CLI progress/status output. | Makes scans inspectable and auditable. |
| Tests | Pytest suite covers ranking, probes, API, CLI parsing, fixtures, and RTL template markers. | Shows correctness and regression awareness. |

## How It Works

```mermaid
flowchart LR
    A["Seed verified mirror endpoints"] --> B["Run GUI or CLI scan"]
    B --> C["Service-specific HTTP probe"]
    C --> D["Store ProbeRun and ProbeResult"]
    D --> E["Rank by score"]
    E --> F["Dashboard table and reports"]
    E --> G["CLI ranking output"]
    D --> H["Structured logs"]
```

The same backend powers both interfaces:

- GUI: Persian RTL dashboard at `http://127.0.0.1:8000`.
- CLI: terminal commands through `python run.py ...`.
- API: plain Django `JsonResponse` routes for scans, settings, mirrors, and live latency.

## Walkthrough

> **Network note:** A full scan probes 39+ endpoints and measures real download throughput.
> A connection of at least **300 Mbps** is recommended for accurate results — all Iranian
> mirror servers have this capacity. On a slower connection a full scan may take up to **1 minute**.

### Dashboard

![Dashboard](docs/screenshots/01-dashboard-debian.png)

The main dashboard ranks all monitored mirrors by composite score across PyPI/pip, npm, Debian, Ubuntu, and Docker. KPI cards show the fastest mirror, average latency, and accessibility percentage. Use the service tabs to filter results by package ecosystem.

### Live scan progress

![Scan in progress](docs/screenshots/02-dashboard-scan-progress.png)

Clicking "رتبه‌بندی همه" starts a global scan across all services and endpoints. A progress bar updates live as each probe finishes. The scan runs in the backend and survives tab navigation.

### Live latency trend

![Live latency chart](docs/screenshots/03-live-latency-chart.png)

Pressing "تاخیر زنده" starts 5-second interval sampling and plots each mirror's average latency over time. The interval is adjustable. Press "توقف تاخیر زنده" to stop.

### Service filter & timeout warnings

![Service filter with timeout toasts](docs/screenshots/04-dashboard-ubuntu-toasts.png)

Switch between service tabs to re-rank mirrors by service-specific probe results. Mirrors that exceed the standard response timeout show a visible popup warning — network failures are never hidden.

### Reports

![Reports](docs/screenshots/05-reports-all-services.png)

The Reports tab shows a management summary: best mirror, online percentage, average latency, per-service availability bars, and key highlights. Export as CSV, JSON, Markdown, or use the browser print layout.

### Mirror status cards

![Mirror status cards](docs/screenshots/06-mirrors-cards.png)

The Mirrors page shows each registered mirror as a card with its online/offline indicator, last error message, and an endpoint verification link that opens the mirror's website for manual spot-checking.

### Structured logs

![Structured logs](docs/screenshots/07-logs-structured.png)

The Logs page shows a color-coded audit trail of every probe step: info (green), warning (yellow), error (red), detail (blue). Each row shows timestamp, mirror name, level, and message.

### CSV export

![CSV export](docs/screenshots/08-csv-export.png)

The CSV export produces a clean spreadsheet with rank, provider, service, status, latency_ms, download_kbps, upload (N/A by design), freshness_seconds, score, and base_url columns.

### CLI — headless server mode

![CLI scan](docs/screenshots/09-cli-scan.png)

![CLI rank output](docs/screenshots/10-cli-rank.png)

![CLI progress](docs/screenshots/11-cli-progress.png)

No browser required. The full monitoring stack runs from the terminal — useful for servers, cron jobs, or scripted automation. When `rich` is installed, scans show a colorful progress bar with per-endpoint online/offline status lines and a ranked table at the end.

## Quick Start

```powershell
python -m pip install -r requirements.txt
python run.py setup
python run.py serve
```

Open:

```text
http://127.0.0.1:8000
```

No Docker is required. SQLite is used by default. A real `.env` file is optional.

## CLI Reference

```powershell
python run.py setup
python run.py serve
python run.py seed
python run.py scan --service all
python run.py scan --service ubuntu
python run.py scan --service all --loop --interval 3600
python run.py rank --service docker
python run.py test
```

When `rich` is installed, CLI scans show a colorful progress bar and per-endpoint online/offline status lines.

## GUI Highlights

- Auto-starts the first global scan when the GUI opens with no stored results.
- Keeps scanning even if the user switches between dashboard tabs.
- Updates ranking rows live while mirrors finish probing.
- Sorts ranking by highest score first.
- Shows timeout popups for mirrors that exceed the standard response timeout.
- Includes a disabled-by-default live latency chart controlled by `تاخیر زنده`.
- Provides a useful Reports tab with exports:
  - CSV ranking report
  - JSON data snapshot
  - Markdown report
  - browser print layout

## API Reference

```http
GET  /api/mirrors/?service=all
POST /api/runs/
GET  /api/runs/status/?service=all
GET  /api/runs/latest/?service=all
GET  /api/latency/sample/?service=all
GET  /api/settings/
POST /api/settings/
```

## Scoring

| Metric | Weight |
| --- | ---: |
| Availability | 40% |
| Latency | 25% |
| Download throughput | 25% |
| Freshness | 10% |
| Upload throughput | 0% |

Offline mirrors always receive score `0`. Upload speed is shown as `N/A` because public package mirrors normally do not accept client uploads. This is a deliberate best-practice decision, not missing functionality.

## Documentation

- [Persian README](README-Fa.md)
- [Architecture](docs/architecture.md)
- [Mirror source catalog](docs/mirrors.md)

## Tests

```powershell
python run.py test
```

Current coverage focuses on ranking score behavior, offline ordering, probe failures, timeout handling, API routes, CLI parsing, seeded fixture quality, and Persian RTL template markers.

## Why This Project Stands Out

This is not only a static dashboard. It is a working monitoring system with a real data model, repeatable seed catalog, live scan progress, failure transparency, CLI automation, exportable reports, and a Persian interface designed for presentation. It demonstrates backend design, frontend usability, networking realities, documentation quality, and test discipline in one compact Django project.
