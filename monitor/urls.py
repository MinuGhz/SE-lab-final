from django.urls import path

from . import views


urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("api/mirrors/", views.api_mirrors, name="api_mirrors"),
    path("api/runs/", views.api_runs, name="api_runs"),
    path("api/runs/status/", views.api_run_status, name="api_run_status"),
    path("api/runs/latest/", views.api_latest_run, name="api_latest_run"),
    path("api/latency/sample/", views.api_latency_sample, name="api_latency_sample"),
    path("api/settings/", views.api_settings, name="api_settings"),
]
