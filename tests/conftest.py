from __future__ import annotations

import os

import django
import pytest
from django.core.management import call_command


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mirror_site.settings")
django.setup()


@pytest.fixture(scope="session", autouse=True)
def migrate_database():
    call_command("migrate", verbosity=0, interactive=False)


@pytest.fixture(autouse=True)
def clean_database():
    call_command("flush", verbosity=0, interactive=False)
