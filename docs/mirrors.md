# Mirror Sources

This document explains how the seeded mirror catalog is organized, why each endpoint stores a source URL, and how to update the list responsibly.

Creator: **MinooGhandriz** / **مینو قندریز**

## Why Source URLs Matter

Each `MirrorEndpoint` stores:

- provider
- service
- base URL
- health path
- source URL
- official flag
- enabled flag

The `source_url` is not just documentation. It allows the UI, API, and reports to distinguish:

- a mirror that was listed by a provider,
- a mirror that appears in an official distribution index,
- a mirror found in a curated community index,
- a mirror that is currently reachable during a live scan.

Reachability can change minute by minute. Source attribution should be stable enough to explain why an endpoint exists in the catalog.

## Source Priority

When multiple sources exist, prefer them in this order:

1. Provider documentation or provider mirror page.
2. Official Ubuntu or Debian mirror index.
3. Curated Iranian mirror indexes.
4. Other public documentation from the provider.

This priority means a provider page is best for provider-specific services like Docker, npm, and PyPI, while official distribution indexes are best for Ubuntu/Debian official mirror status.

## Primary Indexes

- Mirava Iranian mirror index: <https://raw.githubusercontent.com/miravaorg/mirava/main/mirrors_list.yaml>
- Ubuntu official archive mirror list: <https://launchpad.net/ubuntu/+archivemirrors>
- Debian mirror list and mirror guidance: <https://www.debian.org/mirror/list>

## Provider Sources

- Runflare mirrors: <https://runflare.com/mirrors>
- ArvanCloud Linux repository: <https://www.arvancloud.ir/en/dev/linux-repository>
- ArvanCloud Docker mirror: <https://www.arvancloud.ir/fa/dev/docker>
- IranServer mirror portal: <https://mirror.iranserver.com>
- Chabokan mirror portal: <https://iran.chabokan.net>
- Liara mirrors: <https://liara.ir/mirrors>
- Pardisco mirrors: <https://mirrors.pardisco.co>
- IUT repository: <https://repo.iut.ac.ir>
- MobinHost mirror: <https://mirror.mobinhost.com>
- Hamravesh/HamDocker registry article: <https://hamravesh.com/blog/container-registry-mirroring-and-caching/>

## Seeded Services

The project seeds five services:

- `pypi`: Python package index access for pip.
- `npm`: JavaScript package registry access.
- `debian`: apt repository mirrors for Debian.
- `ubuntu`: apt repository mirrors for Ubuntu.
- `docker`: Docker Registry HTTP API v2 compatible mirrors.

## Endpoint Health Paths

PyPI:

- `base_url`: provider-specific PyPI mirror root.
- `health_path`: `/simple/pip/`.
- Purpose: verify that pip simple-index access works.

npm:

- `base_url`: provider-specific npm registry root.
- `health_path`: usually `/-/ping`.
- Purpose: verify registry-level access with a lightweight request.

Debian:

- `base_url`: provider-specific Debian repository root.
- `health_path`: `/dists/stable/Release`.
- Purpose: verify apt release metadata and allow freshness parsing.

Ubuntu:

- `base_url`: provider-specific Ubuntu repository root.
- `health_path`: `/dists/noble/Release`.
- Purpose: verify apt release metadata for the current LTS target used by this catalog.

Docker:

- `base_url`: provider-specific Docker registry mirror root.
- `health_path`: `/v2/`.
- Purpose: verify Docker Registry HTTP API v2 availability.

## Official Status Notes

Ubuntu:

- Ubuntu official mirror records are managed through Launchpad.
- Some Iranian endpoints, such as ArvanCloud and Hostinja entries, can be marked official when sourced from Launchpad.
- The `official` boolean should only be true when the endpoint is backed by an official source.

Debian:

- Debian's public mirror pages and country aliases should be treated carefully.
- If a Debian endpoint is provider-hosted but not listed as an official Debian mirror, keep `official=False`.
- This app can still monitor those endpoints as useful public mirrors or proxies.

Docker, PyPI, npm:

- Official distribution mirror status is less centralized for these provider mirrors.
- Treat provider documentation as source attribution, not as a global official endorsement.

## Current Seed Catalog

The current seed catalog includes endpoints from:

- Runflare
- IranServer
- ArvanCloud
- Chabokan
- Liara
- Pardisco
- IUT
- Shatel
- MobinHost
- Ubuntu Iran alias
- Hostinja
- Abrha
- HamDocker
- Kernel.ir

The exact endpoint list lives in `monitor/services/seed_data.py` so tests and runtime seeding share one source of truth.

## Updating Mirrors

When adding or changing a mirror:

1. Confirm the endpoint URL from provider documentation, official distro index, or curated mirror index.
2. Add or update one `EndpointSeed` row in `monitor/services/seed_data.py`.
3. Include a `source_url`.
4. Set `official=True` only if the official index supports that claim.
5. Choose a health path that checks real package-service behavior.
6. Run tests.
7. Run a live scan if network access is available.

Recommended validation:

```powershell
python run.py test
python run.py seed
python run.py scan --service all
```

## What A Source URL Does Not Prove

A source URL does not prove the mirror is online right now. It only explains why the endpoint belongs in the catalog. Live availability comes from probe results.

This distinction is important:

- Source URL: "This endpoint is documented or indexed."
- Probe result: "This endpoint was reachable or failed at this specific time."
- Ranking score: "This endpoint compared well or poorly against the latest measured peers."
