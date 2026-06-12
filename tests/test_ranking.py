from monitor.models import ProbeResult
from monitor.services.ranking import score_metrics


def test_offline_score_is_zero():
    assert score_metrics(online=False, latency_ms=10, download_kbps=9999, freshness_seconds=0) == 0


def test_good_online_mirror_scores_above_slow_mirror():
    fast = score_metrics(online=True, latency_ms=80, download_kbps=4096, freshness_seconds=60)
    slow = score_metrics(online=True, latency_ms=3200, download_kbps=64, freshness_seconds=5 * 24 * 3600)
    assert fast > slow
    assert fast <= 100


def test_upload_label_is_na_when_upload_probe_is_not_used():
    result = ProbeResult(upload_kbps=None)
    assert result.upload_label == "N/A"
