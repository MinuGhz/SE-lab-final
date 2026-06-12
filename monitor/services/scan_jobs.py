from __future__ import annotations

import threading
import uuid
from dataclasses import dataclass, field
from typing import Any

from django.db import close_old_connections

from monitor.models import LogEvent, MirrorEndpoint, ProbeResult
from monitor.services.probes import ProbeMeasurement, run_probe


@dataclass
class ScanJob:
    id: str
    service: str = "all"
    active: bool = True
    current: int = 0
    total: int = 0
    run_id: int | None = None
    error: str = ""
    results: list[dict[str, Any]] = field(default_factory=list)
    timeout_alerts: list[dict[str, Any]] = field(default_factory=list)

    @property
    def percent(self) -> int:
        if self.total <= 0:
            return 0 if self.active else 100
        return min(100, round((self.current / self.total) * 100))


_lock = threading.Lock()
_active_job: ScanJob | None = None
_latest_job: ScanJob | None = None


def _serialize_progress_result(endpoint: MirrorEndpoint, result: ProbeResult, measurement: ProbeMeasurement) -> dict[str, Any]:
    return {
        "provider": endpoint.provider.name,
        "provider_persian": endpoint.provider.persian_name,
        "service": endpoint.service.slug,
        "service_name": endpoint.service.name,
        "service_persian": endpoint.service.persian_name,
        "icon": endpoint.service.icon,
        "base_url": endpoint.base_url,
        "source_url": endpoint.source_url,
        "status": result.status,
        "latency_ms": result.latency_ms,
        "download_kbps": result.download_kbps,
        "upload": result.upload_label,
        "freshness_seconds": result.freshness_seconds,
        "score": result.score,
        "error": result.error,
        "checked_url": result.checked_url,
        "created_at": result.created_at.isoformat(),
        "timed_out": measurement.timed_out,
    }


def start_global_scan(service: str = "all") -> ScanJob:
    global _active_job, _latest_job
    with _lock:
        if _active_job and _active_job.active:
            return _active_job
        job = ScanJob(id=uuid.uuid4().hex, service=service)
        _active_job = job
        _latest_job = job

    thread = threading.Thread(target=_run_job, args=(job,), daemon=True)
    thread.start()
    return job


def get_scan_job() -> ScanJob | None:
    with _lock:
        return _active_job or _latest_job


def _run_job(job: ScanJob) -> None:
    global _active_job

    def on_start(total):
        with _lock:
            job.total = total

    def on_progress(total, current, endpoint, measurement, result):
        item = _serialize_progress_result(endpoint, result, measurement)
        alert = None
        if measurement.timed_out:
            alert = {
                "provider": endpoint.provider.persian_name or endpoint.provider.name,
                "service": endpoint.service.name,
                "base_url": endpoint.base_url,
                "message": "این میرور در زمان استاندارد پاسخ نداد. برای بررسی آنلاین شدن احتمالی، مقدار timeout را افزایش دهید.",
            }
        with _lock:
            job.total = total
            job.current = current
            job.results.append(item)
            if alert:
                job.timeout_alerts.append(alert)

    try:
        close_old_connections()
        run = run_probe(service_slug=job.service, trigger="web", on_start=on_start, on_progress=on_progress)
        with _lock:
            job.run_id = run.id
            job.active = False
            job.current = job.total
    except Exception as exc:  # pragma: no cover - defensive background guard
        LogEvent.objects.create(level=LogEvent.ERROR, message=f"خطا در اجرای اسکن: {exc}")
        with _lock:
            job.active = False
            job.error = str(exc)
    finally:
        close_old_connections()
        with _lock:
            if _active_job is job:
                _active_job = None
