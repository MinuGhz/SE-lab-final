from __future__ import annotations

import email.utils
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urljoin

import requests
from django.conf import settings
from django.utils import timezone as django_timezone

from monitor.models import LogEvent, MirrorEndpoint, ProbeResult, ProbeRun
from monitor.services.logging import log_event
from monitor.services.ranking import apply_score


@dataclass
class ProbeMeasurement:
    status: str
    latency_ms: float | None
    download_kbps: float | None
    freshness_seconds: int | None
    http_status: int | None
    checked_url: str
    error: str = ""
    timed_out: bool = False


ProgressCallback = Callable[[int, int, MirrorEndpoint, ProbeMeasurement, ProbeResult], None]
StartCallback = Callable[[int], None]


def endpoint_probe_url(endpoint: MirrorEndpoint) -> str:
    return urljoin(endpoint.base_url.rstrip("/") + "/", endpoint.health_path.lstrip("/"))


def parse_release_freshness(text: str) -> int | None:
    for line in text.splitlines():
        if line.lower().startswith("date:"):
            raw = line.split(":", 1)[1].strip()
            try:
                parsed = email.utils.parsedate_to_datetime(raw)
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)
                return max(0, int((datetime.now(timezone.utc) - parsed).total_seconds()))
            except (TypeError, ValueError):
                return None
    return None


def probe_endpoint(endpoint: MirrorEndpoint, session: requests.Session | None = None) -> ProbeMeasurement:
    http = session or requests.Session()
    checked_url = endpoint_probe_url(endpoint)
    started = time.perf_counter()
    try:
        response = http.get(checked_url, timeout=settings.MIRROR_REQUEST_TIMEOUT, stream=True)
        latency_ms = (time.perf_counter() - started) * 1000
        if hasattr(response, "iter_content"):
            chunks: list[bytes] = []
            total_bytes = 0
            for chunk in response.iter_content(chunk_size=16384):
                if not chunk:
                    continue
                chunks.append(chunk)
                total_bytes += len(chunk)
                if total_bytes >= 262144:
                    break
            content = b"".join(chunks)[:262144]
        else:
            content = response.content[:262144]
        elapsed = max(time.perf_counter() - started, 0.001)
        download_kbps = (len(content) / 1024) / elapsed
        if response.status_code >= 400:
            return ProbeMeasurement(ProbeResult.OFFLINE, latency_ms, None, None, response.status_code, checked_url, f"HTTP {response.status_code}")
        freshness = None
        if endpoint.service.slug in {"debian", "ubuntu"}:
            freshness = parse_release_freshness(content.decode("utf-8", errors="ignore"))
        return ProbeMeasurement(ProbeResult.ONLINE, round(latency_ms, 2), round(download_kbps, 2), freshness, response.status_code, checked_url)
    except requests.Timeout as exc:
        latency_ms = (time.perf_counter() - started) * 1000
        return ProbeMeasurement(
            ProbeResult.OFFLINE,
            round(latency_ms, 2),
            None,
            None,
            None,
            checked_url,
            f"standard timeout after {settings.MIRROR_REQUEST_TIMEOUT:g}s: {exc}",
            True,
        )
    except requests.RequestException as exc:
        latency_ms = (time.perf_counter() - started) * 1000
        return ProbeMeasurement(ProbeResult.OFFLINE, round(latency_ms, 2), None, None, None, checked_url, str(exc))


def run_probe(
    service_slug: str = "all",
    trigger: str = "cli",
    session: requests.Session | None = None,
    on_start: StartCallback | None = None,
    on_progress: ProgressCallback | None = None,
) -> ProbeRun:
    endpoints = list(MirrorEndpoint.objects.filter(enabled=True, service__enabled=True).select_related("service", "provider"))
    if service_slug != "all":
        endpoints = [endpoint for endpoint in endpoints if endpoint.service.slug == service_slug]
    run = ProbeRun.objects.create(service_filter=service_slug, trigger=trigger)
    total = len(endpoints)
    if on_start:
        on_start(total)
    log_event(LogEvent.INFO, f"شروع پایش {total} میرور", service=service_slug, run_id=run.id, total=total)

    for index, endpoint in enumerate(endpoints, start=1):
        log_event(
            LogEvent.DEBUG,
            f"در حال بررسی {endpoint.provider} برای {endpoint.service.name}",
            mirror_name=str(endpoint.provider),
            service=endpoint.service.slug,
            endpoint=endpoint.base_url,
            run_id=run.id,
            current=index,
            total=total,
        )
        measurement = probe_endpoint(endpoint, session=session)
        result = ProbeResult.objects.create(
            run=run,
            endpoint=endpoint,
            status=measurement.status,
            latency_ms=measurement.latency_ms,
            download_kbps=measurement.download_kbps,
            upload_kbps=None,
            freshness_seconds=measurement.freshness_seconds,
            http_status=measurement.http_status,
            checked_url=measurement.checked_url,
            error=measurement.error,
        )
        apply_score(result)
        level = LogEvent.WARNING if measurement.timed_out else (LogEvent.INFO if measurement.status == ProbeResult.ONLINE else LogEvent.ERROR)
        if measurement.status == ProbeResult.ONLINE:
            message = "میرور آنلاین است"
        elif measurement.timed_out:
            message = "میرور در زمان استاندارد پاسخ نداد"
        else:
            message = f"میرور آفلاین شد: {measurement.error}"
        log_event(
            level,
            message,
            mirror_name=str(endpoint.provider),
            service=endpoint.service.slug,
            endpoint=endpoint.base_url,
            run_id=run.id,
            current=index,
            total=total,
            latency_ms=measurement.latency_ms,
            http_status=measurement.http_status,
            timed_out=measurement.timed_out,
        )
        if on_progress:
            on_progress(total, index, endpoint, measurement, result)

    run.finished_at = django_timezone.now()
    run.save(update_fields=["finished_at"])
    log_event(LogEvent.INFO, "پایش پایان یافت", service=service_slug, run_id=run.id, total=total)
    return run
