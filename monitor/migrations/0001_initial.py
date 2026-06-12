# Generated for the Iranian mirror monitor project.
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="AppSetting",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("key", models.CharField(max_length=80, unique=True)),
                ("value", models.CharField(max_length=240)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.CreateModel(
            name="LogEvent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("level", models.CharField(choices=[("debug", "Debug"), ("info", "Info"), ("warning", "Warning"), ("error", "Error")], max_length=16)),
                ("mirror_name", models.CharField(blank=True, max_length=160)),
                ("message", models.TextField()),
                ("context", models.JSONField(blank=True, default=dict)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="MirrorProvider",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120, unique=True)),
                ("persian_name", models.CharField(blank=True, max_length=120)),
                ("website", models.URLField(blank=True)),
                ("notes", models.TextField(blank=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="ProbeRun",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("service_filter", models.CharField(default="all", max_length=32)),
                ("trigger", models.CharField(default="cli", max_length=32)),
                ("started_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("finished_at", models.DateTimeField(blank=True, null=True)),
                ("notes", models.TextField(blank=True)),
            ],
            options={"ordering": ["-started_at"]},
        ),
        migrations.CreateModel(
            name="Service",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(max_length=32, unique=True)),
                ("name", models.CharField(max_length=80)),
                ("persian_name", models.CharField(max_length=80)),
                ("icon", models.CharField(blank=True, max_length=80)),
                ("enabled", models.BooleanField(default=True)),
            ],
            options={"ordering": ["slug"]},
        ),
        migrations.CreateModel(
            name="MirrorEndpoint",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("base_url", models.URLField()),
                ("health_path", models.CharField(blank=True, max_length=240)),
                ("source_url", models.URLField()),
                ("official", models.BooleanField(default=False)),
                ("enabled", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("provider", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="endpoints", to="monitor.mirrorprovider")),
                ("service", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="endpoints", to="monitor.service")),
            ],
            options={"ordering": ["service__slug", "provider__name", "base_url"], "unique_together": {("service", "base_url")}},
        ),
        migrations.CreateModel(
            name="ProbeResult",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("status", models.CharField(choices=[("online", "Online"), ("offline", "Offline")], max_length=16)),
                ("latency_ms", models.FloatField(blank=True, null=True)),
                ("download_kbps", models.FloatField(blank=True, null=True)),
                ("upload_kbps", models.FloatField(blank=True, null=True)),
                ("freshness_seconds", models.IntegerField(blank=True, null=True)),
                ("http_status", models.IntegerField(blank=True, null=True)),
                ("checked_url", models.URLField(max_length=500)),
                ("error", models.TextField(blank=True)),
                ("score", models.FloatField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("endpoint", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="results", to="monitor.mirrorendpoint")),
                ("run", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="results", to="monitor.proberun")),
            ],
            options={"ordering": ["-score", "latency_ms"]},
        ),
    ]
