from django.contrib import admin

from .models import AppSetting, LogEvent, MirrorEndpoint, MirrorProvider, ProbeResult, ProbeRun, Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("slug", "name", "enabled")


@admin.register(MirrorProvider)
class MirrorProviderAdmin(admin.ModelAdmin):
    list_display = ("name", "website")
    search_fields = ("name",)


@admin.register(MirrorEndpoint)
class MirrorEndpointAdmin(admin.ModelAdmin):
    list_display = ("provider", "service", "base_url", "enabled", "source_url")
    list_filter = ("service", "enabled")
    search_fields = ("provider__name", "base_url")


@admin.register(ProbeRun)
class ProbeRunAdmin(admin.ModelAdmin):
    list_display = ("id", "service_filter", "started_at", "finished_at", "trigger")


@admin.register(ProbeResult)
class ProbeResultAdmin(admin.ModelAdmin):
    list_display = ("endpoint", "run", "status", "latency_ms", "download_kbps", "score")
    list_filter = ("status", "endpoint__service")


@admin.register(AppSetting)
class AppSettingAdmin(admin.ModelAdmin):
    list_display = ("key", "value", "updated_at")


@admin.register(LogEvent)
class LogEventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "level", "mirror_name", "message")
    list_filter = ("level",)
