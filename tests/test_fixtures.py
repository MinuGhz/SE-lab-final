from monitor.models import MirrorEndpoint, Service
from monitor.services.seed_data import seed_database


def test_seed_creates_five_services_and_source_urls():
    seed_database()
    assert set(Service.objects.values_list("slug", flat=True)) == {"pypi", "npm", "debian", "ubuntu", "docker"}
    assert MirrorEndpoint.objects.count() >= 20
    assert not MirrorEndpoint.objects.filter(source_url="").exists()


def test_seed_includes_each_required_service_endpoint():
    seed_database()
    for slug in ["pypi", "npm", "debian", "ubuntu", "docker"]:
        assert MirrorEndpoint.objects.filter(service__slug=slug).exists()
