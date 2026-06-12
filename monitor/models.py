from __future__ import annotations

from django.db import models
from django.utils import timezone


class Service(models.Model):
    slug = models.SlugField(max_length=32, unique=True)
    name = models.CharField(max_length=80)
    persian_name = models.CharField(max_length=80)
    icon = models.CharField(max_length=80, blank=True)
    enabled = models.BooleanField(default=True)

    class Meta:
        ordering = ["slug"]

    def __str__(self) -> str:
        return self.name


class MirrorProvider(models.Model):
    name = models.CharField(max_length=120, unique=True)
    persian_name = models.CharField(max_length=120, blank=True)
    website = models.URLField(blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.persian_name or self.name


class MirrorEndpoint(models.Model):
    provider = models.ForeignKey(MirrorProvider, on_delete=models.CASCADE, related_name="endpoints")
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="endpoints")
    base_url = models.URLField()
    health_path = models.CharField(max_length=240, blank=True)
    source_url = models.URLField()
    official = models.BooleanField(default=False)
    enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("service", "base_url")
        ordering = ["service__slug", "provider__name", "base_url"]

    @property
    def display_url(self) -> str:
        return self.base_url.rstrip("/")

    def __str__(self) -> str:
        return f"{self.provider} / {self.service.slug}"


class ProbeRun(models.Model):
    service_filter = models.CharField(max_length=32, default="all")
    trigger = models.CharField(max_length=32, default="cli")
    started_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-started_at"]

    def finish(self) -> None:
        self.finished_at = timezone.now()
        self.save(update_fields=["finished_at"])


class ProbeResult(models.Model):
    ONLINE = "online"
    OFFLINE = "offline"
    STATUS_CHOICES = [(ONLINE, "Online"), (OFFLINE, "Offline")]

    run = models.ForeignKey(ProbeRun, on_delete=models.CASCADE, related_name="results")
    endpoint = models.ForeignKey(MirrorEndpoint, on_delete=models.CASCADE, related_name="results")
    status = models.CharField(max_length=16, choices=STATUS_CHOICES)
    latency_ms = models.FloatField(null=True, blank=True)
    download_kbps = models.FloatField(null=True, blank=True)
    upload_kbps = models.FloatField(null=True, blank=True)
    freshness_seconds = models.IntegerField(null=True, blank=True)
    http_status = models.IntegerField(null=True, blank=True)
    checked_url = models.URLField(max_length=500)
    error = models.TextField(blank=True)
    score = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-score", "latency_ms"]

    @property
    def upload_label(self) -> str:
        return "N/A" if self.upload_kbps is None else f"{self.upload_kbps:.0f} KB/s"


class AppSetting(models.Model):
    key = models.CharField(max_length=80, unique=True)
    value = models.CharField(max_length=240)
    updated_at = models.DateTimeField(auto_now=True)

    @classmethod
    def get_int(cls, key: str, default: int) -> int:
        try:
            return int(cls.objects.get(key=key).value)
        except (cls.DoesNotExist, TypeError, ValueError):
            return default

    @classmethod
    def set_value(cls, key: str, value: object) -> "AppSetting":
        setting, _ = cls.objects.update_or_create(key=key, defaults={"value": str(value)})
        return setting

    def __str__(self) -> str:
        return f"{self.key}={self.value}"


class LogEvent(models.Model):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    LEVEL_CHOICES = [(DEBUG, "Debug"), (INFO, "Info"), (WARNING, "Warning"), (ERROR, "Error")]

    created_at = models.DateTimeField(auto_now_add=True)
    level = models.CharField(max_length=16, choices=LEVEL_CHOICES)
    mirror_name = models.CharField(max_length=160, blank=True)
    message = models.TextField()
    context = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.level}: {self.message[:60]}"
