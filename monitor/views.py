from __future__ import annotations

import json

from django.conf import settings
from django.http import HttpRequest, HttpResponseBadRequest, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from monitor.models import AppSetting, LogEvent, MirrorEndpoint, ProbeResult, Service
from monitor.services.probes import probe_endpoint
from monitor.services.ranking import latest_ranked_results
from monitor.services.scan_jobs import get_scan_job, start_global_scan
from monitor.services.seed_data import seed_database


def serialize_result(result: ProbeResult, rank: int) -> dict[str, object]:
    endpoint = result.endpoint
    return {
        "rank": rank,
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
    }


def serialize_endpoint(endpoint: MirrorEndpoint) -> dict[str, object]:
    latest = endpoint.results.order_by("-created_at").first()
    return {
        "id": endpoint.id,
        "provider": endpoint.provider.name,
        "provider_persian": endpoint.provider.persian_name,
        "service": endpoint.service.slug,
        "service_persian": endpoint.service.persian_name,
        "icon": endpoint.service.icon,
        "base_url": endpoint.base_url,
        "source_url": endpoint.source_url,
        "official": endpoint.official,
        "status": latest.status if latest else "unknown",
        "last_error": latest.error if latest else "",
        "score": latest.score if latest else None,
    }


def serialize_log(log: LogEvent) -> dict[str, object]:
    return {
        "created_at": log.created_at.isoformat(),
        "time": log.created_at.strftime("%H:%M:%S"),
        "level": log.level,
        "mirror_name": log.mirror_name,
        "message": log.message,
        "context": log.context,
    }


def rank_payload_items(items: list[dict[str, object]], service: str = "all") -> list[dict[str, object]]:
    filtered = [item for item in items if service == "all" or item["service"] == service]
    ranked = sorted(filtered, key=lambda item: (-(float(item.get("score") or 0)), item.get("latency_ms") or 999999, str(item.get("provider"))))
    for index, item in enumerate(ranked, start=1):
        item["rank"] = index
    return ranked


def serialize_scan_job(service: str = "all") -> dict[str, object]:
    job = get_scan_job()
    logs = LogEvent.objects.all()[:50]
    if not job:
        return {
            "active": False,
            "percent": 100,
            "current": 0,
            "total": 0,
            "results": [serialize_result(item, i) for i, item in enumerate(latest_ranked_results(service), start=1)],
            "logs": [serialize_log(log) for log in logs],
            "timeout_alerts": [],
        }
    return {
        "job_id": job.id,
        "run_id": job.run_id,
        "service": job.service,
        "active": job.active,
        "percent": job.percent,
        "current": job.current,
        "total": job.total,
        "error": job.error,
        "results": rank_payload_items(list(job.results), service),
        "logs": [serialize_log(log) for log in logs],
        "timeout_alerts": list(job.timeout_alerts),
    }


def dashboard(request: HttpRequest):
    if not Service.objects.exists():
        seed_database()
    service_filter = request.GET.get("service", "all")
    services = list(Service.objects.filter(enabled=True).order_by("slug"))
    results = latest_ranked_results(service_filter)
    logs = LogEvent.objects.all()[:30]
    total = len(results)
    online = sum(1 for item in results if item.status == ProbeResult.ONLINE)
    fastest = next((item for item in results if item.status == ProbeResult.ONLINE), None)
    avg_latency_values = [item.latency_ms for item in results if item.latency_ms is not None and item.status == ProbeResult.ONLINE]
    context = {
        "services": services,
        "service_filter": service_filter,
        "results": results,
        "logs": logs,
        "refresh_interval": AppSetting.get_int("refresh_interval_seconds", settings.MIRROR_DEFAULT_INTERVAL_SECONDS),
        "online_ratio": round((online / total) * 100, 1) if total else 0,
        "avg_latency": round(sum(avg_latency_values) / len(avg_latency_values), 1) if avg_latency_values else None,
        "fastest": fastest,
        "last_scan": results[0].created_at if results else None,
        "has_results": bool(results),
    }
    return render(request, "monitor/index.html", context)


def api_mirrors(request: HttpRequest):
    service = request.GET.get("service", "all")
    endpoints = MirrorEndpoint.objects.select_related("provider", "service").filter(enabled=True)
    if service != "all":
        endpoints = endpoints.filter(service__slug=service)
    return JsonResponse({"mirrors": [serialize_endpoint(endpoint) for endpoint in endpoints]})


@csrf_exempt
def api_runs(request: HttpRequest):
    if request.method != "POST":
        return HttpResponseBadRequest("POST required")
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        payload = {}
    service = payload.get("service", "all")
    if payload.get("rank_all"):
        service = "all"
    start_global_scan(service="all")
    return JsonResponse(serialize_scan_job(service))


def api_run_status(request: HttpRequest):
    service = request.GET.get("service", "all")
    return JsonResponse(serialize_scan_job(service))


def api_latest_run(request: HttpRequest):
    service = request.GET.get("service", "all")
    results = latest_ranked_results(service)
    logs = LogEvent.objects.all()[:50]
    return JsonResponse(
        {
            "service": service,
            "results": [serialize_result(item, i) for i, item in enumerate(results, start=1)],
            "logs": [serialize_log(log) for log in logs],
        }
    )


@csrf_exempt
def api_latency_sample(request: HttpRequest):
    service = request.GET.get("service", "all")
    endpoints = MirrorEndpoint.objects.select_related("provider", "service").filter(enabled=True, service__enabled=True)
    if service != "all":
        endpoints = endpoints.filter(service__slug=service)
    latest = latest_ranked_results(service)
    top_endpoint_ids = [item.endpoint_id for item in latest if item.status == ProbeResult.ONLINE][:5]
    if top_endpoint_ids:
        endpoints = [endpoint for endpoint in endpoints if endpoint.id in top_endpoint_ids]
    else:
        endpoints = list(endpoints[:5])

    samples = []
    alerts = []
    for endpoint in endpoints:
        measurement = probe_endpoint(endpoint)
        samples.append(
            {
                "provider": endpoint.provider.persian_name or endpoint.provider.name,
                "service": endpoint.service.slug,
                "label": f"{endpoint.provider.name} {endpoint.service.slug}",
                "latency_ms": measurement.latency_ms if measurement.status == ProbeResult.ONLINE else None,
                "status": measurement.status,
                "timed_out": measurement.timed_out,
            }
        )
        if measurement.timed_out:
            alerts.append(
                {
                    "provider": endpoint.provider.persian_name or endpoint.provider.name,
                    "service": endpoint.service.name,
                    "base_url": endpoint.base_url,
                    "message": "این میرور در زمان استاندارد پاسخ نداد. برای بررسی آنلاین شدن احتمالی، مقدار timeout را افزایش دهید.",
                }
            )
    return JsonResponse({"samples": samples, "timeout_alerts": alerts})


@csrf_exempt
def api_settings(request: HttpRequest):
    if request.method == "GET":
        return JsonResponse({"refresh_interval_seconds": AppSetting.get_int("refresh_interval_seconds", settings.MIRROR_DEFAULT_INTERVAL_SECONDS)})
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
        interval = int(payload["refresh_interval_seconds"])
    except (KeyError, TypeError, ValueError, json.JSONDecodeError):
        return HttpResponseBadRequest("refresh_interval_seconds must be an integer")
    if interval < 30:
        return HttpResponseBadRequest("refresh interval must be at least 30 seconds")
    AppSetting.set_value("refresh_interval_seconds", interval)
    return JsonResponse({"refresh_interval_seconds": interval})
