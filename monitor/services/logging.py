from __future__ import annotations

from typing import Any

from monitor.models import LogEvent


def log_event(level: str, message: str, mirror_name: str = "", **context: Any) -> LogEvent:
    return LogEvent.objects.create(level=level, message=message, mirror_name=mirror_name, context=context)
