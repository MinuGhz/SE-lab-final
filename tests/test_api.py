from __future__ import annotations

import json

from django.test import Client

from monitor.models import MirrorEndpoint, ProbeResult, ProbeRun
from monitor.services.ranking import apply_score
from monitor.services.seed_data import seed_database


def create_latest_result(status="offline"):
    seed_database()
    endpoint = MirrorEndpoint.objects.select_related("service").filter(service__slug="ubuntu").first()
    run = ProbeRun.objects.create(service_filter="ubuntu", trigger="test")
    result = ProbeResult.objects.create(
        run=run,
        endpoint=endpoint,
        status=status,
        latency_ms=None if status == "offline" else 90,
        download_kbps=None if status == "offline" else 1024,
        upload_kbps=None,
        freshness_seconds=60,
        checked_url="https://example.test",
        error="connection failed" if status == "offline" else "",
    )
    return apply_score(result)


def test_dashboard_contains_persian_rtl_markers():
    create_latest_result("online")
    response = Client().get("/")
    content = response.content.decode("utf-8")
    assert response.status_code == 200
    assert 'dir="rtl"' in content
    assert "پایش میرورهای داخلی" in content
    assert "خروجی CSV" in content
    assert "گزارش Markdown" in content
    assert 'data-has-results="true"' in content


def test_dashboard_marks_missing_results_for_initial_gui_scan():
    seed_database()
    response = Client().get("/")
    content = response.content.decode("utf-8")
    assert response.status_code == 200
    assert 'data-has-results="false"' in content
    assert "scanProgress" in content


def test_mirror_api_filters_by_service_and_reports_status():
    create_latest_result("offline")
    response = Client().get("/api/mirrors/?service=ubuntu")
    payload = response.json()
    assert response.status_code == 200
    assert payload["mirrors"]
    assert {item["service"] for item in payload["mirrors"]} == {"ubuntu"}
    assert "offline" in {item["status"] for item in payload["mirrors"]}


def test_settings_api_updates_interval():
    response = Client().post("/api/settings/", data=json.dumps({"refresh_interval_seconds": 120}), content_type="application/json")
    assert response.status_code == 200
    assert response.json()["refresh_interval_seconds"] == 120


def test_latest_run_api_returns_ranked_results_and_logs():
    create_latest_result("online")
    response = Client().get("/api/runs/latest/?service=ubuntu")
    payload = response.json()
    assert response.status_code == 200
    assert payload["results"][0]["status"] == "online"
    assert payload["results"][0]["upload"] == "N/A"
    assert "logs" in payload
