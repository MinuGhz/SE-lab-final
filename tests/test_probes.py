from __future__ import annotations

import requests

from monitor.models import MirrorEndpoint, MirrorProvider, Service
from monitor.services.probes import parse_release_freshness, probe_endpoint


class FakeResponse:
    def __init__(self, status_code=200, content=b"ok"):
        self.status_code = status_code
        self.content = content


class FakeSession:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.urls = []

    def get(self, url, **kwargs):
        self.urls.append(url)
        if self.error:
            raise self.error
        return self.response


def make_endpoint(service_slug="pypi", base_url="https://example.test", path="/simple/pip/"):
    service = Service.objects.create(slug=service_slug, name=service_slug, persian_name=service_slug)
    provider = MirrorProvider.objects.create(name="Example")
    return MirrorEndpoint.objects.create(provider=provider, service=service, base_url=base_url, health_path=path, source_url="https://source.test")


def test_success_probe_marks_online():
    endpoint = make_endpoint()
    result = probe_endpoint(endpoint, session=FakeSession(FakeResponse(200, b"hello" * 200)))
    assert result.status == "online"
    assert result.download_kbps is not None
    assert result.checked_url == "https://example.test/simple/pip/"


def test_http_error_marks_offline():
    endpoint = make_endpoint()
    result = probe_endpoint(endpoint, session=FakeSession(FakeResponse(503, b"down")))
    assert result.status == "offline"
    assert "HTTP 503" in result.error


def test_timeout_marks_offline():
    endpoint = make_endpoint()
    result = probe_endpoint(endpoint, session=FakeSession(error=requests.Timeout("slow network")))
    assert result.status == "offline"
    assert "slow network" in result.error


def test_docker_v2_path_is_used():
    endpoint = make_endpoint("docker", "https://docker.example.test", "/v2/")
    session = FakeSession(FakeResponse(200, b"{}"))
    result = probe_endpoint(endpoint, session=session)
    assert result.status == "online"
    assert session.urls[0] == "https://docker.example.test/v2/"


def test_release_freshness_parser_handles_date_header():
    seconds = parse_release_freshness("Origin: Ubuntu\nDate: Fri, 01 Jan 2021 00:00:00 UTC\n")
    assert seconds is not None
    assert seconds > 0
