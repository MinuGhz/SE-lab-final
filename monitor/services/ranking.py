from __future__ import annotations

from dataclasses import dataclass

from monitor.models import ProbeResult


DEFAULT_WEIGHTS = {
    "availability": 0.40,
    "latency": 0.25,
    "download": 0.25,
    "freshness": 0.10,
    "upload": 0.0,
}


@dataclass(frozen=True)
class MetricBounds:
    max_latency_ms: float = 5000.0
    max_download_kbps: float = 2048.0
    max_freshness_seconds: float = 7 * 24 * 3600.0


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return min(high, max(low, value))


def score_metrics(
    *,
    online: bool,
    latency_ms: float | None,
    download_kbps: float | None,
    freshness_seconds: int | None,
    bounds: MetricBounds = MetricBounds(),
) -> float:
    if not online:
        return 0.0

    availability = 1.0
    latency = 1.0 - clamp((latency_ms or bounds.max_latency_ms) / bounds.max_latency_ms)
    download = clamp((download_kbps or 0.0) / bounds.max_download_kbps)
    freshness = 1.0 - clamp((freshness_seconds or 0) / bounds.max_freshness_seconds)

    score = (
        DEFAULT_WEIGHTS["availability"] * availability
        + DEFAULT_WEIGHTS["latency"] * latency
        + DEFAULT_WEIGHTS["download"] * download
        + DEFAULT_WEIGHTS["freshness"] * freshness
    )
    return round(score * 100, 2)


def apply_score(result: ProbeResult) -> ProbeResult:
    result.score = score_metrics(
        online=result.status == ProbeResult.ONLINE,
        latency_ms=result.latency_ms,
        download_kbps=result.download_kbps,
        freshness_seconds=result.freshness_seconds,
    )
    result.save(update_fields=["score"])
    return result


def latest_ranked_results(service_slug: str = "all") -> list[ProbeResult]:
    queryset = ProbeResult.objects.select_related("endpoint", "endpoint__provider", "endpoint__service", "run")
    if service_slug != "all":
        queryset = queryset.filter(endpoint__service__slug=service_slug)
    latest_by_endpoint: dict[int, ProbeResult] = {}
    for result in queryset.order_by("-created_at"):
        latest_by_endpoint.setdefault(result.endpoint_id, result)
    return sorted(latest_by_endpoint.values(), key=lambda item: (-item.score, item.latency_ms or 999999, item.endpoint.provider.name))
