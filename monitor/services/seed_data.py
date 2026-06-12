from __future__ import annotations

from dataclasses import dataclass

from django.conf import settings

from monitor.models import AppSetting, MirrorEndpoint, MirrorProvider, Service


SERVICES = [
    {"slug": "pypi", "name": "PyPI / pip", "persian_name": "پایتون / pip", "icon": "python.svg"},
    {"slug": "npm", "name": "npm", "persian_name": "npm", "icon": "npm.svg"},
    {"slug": "debian", "name": "Debian", "persian_name": "دبیان", "icon": "debian.svg"},
    {"slug": "ubuntu", "name": "Ubuntu", "persian_name": "اوبونتو", "icon": "ubuntu.svg"},
    {"slug": "docker", "name": "Docker", "persian_name": "داکر", "icon": "docker.svg"},
]


@dataclass(frozen=True)
class EndpointSeed:
    provider: str
    persian_name: str
    website: str
    service: str
    base_url: str
    health_path: str
    source_url: str
    official: bool = False


MIRAVA_SOURCE = "https://raw.githubusercontent.com/miravaorg/mirava/main/mirrors_list.yaml"
UBUNTU_SOURCE = "https://launchpad.net/ubuntu/+archivemirrors"
DEBIAN_SOURCE = "https://www.debian.org/mirror/list"


ENDPOINTS = [
    EndpointSeed("Runflare", "ران‌فلر", "https://runflare.com/mirrors", "pypi", "https://mirror-pypi.runflare.com", "/simple/pip/", "https://runflare.com/mirrors"),
    EndpointSeed("Runflare", "ران‌فلر", "https://runflare.com/mirrors", "npm", "https://mirror-npm.runflare.com", "/npm", "https://runflare.com/mirrors"),
    EndpointSeed("Runflare", "ران‌فلر", "https://runflare.com/mirrors", "debian", "https://mirror-linux.runflare.com/debian", "/dists/stable/Release", "https://runflare.com/mirrors"),
    EndpointSeed("Runflare", "ران‌فلر", "https://runflare.com/mirrors", "ubuntu", "https://mirror-linux.runflare.com/ubuntu", "/dists/noble/Release", "https://runflare.com/mirrors"),
    EndpointSeed("Runflare", "ران‌فلر", "https://runflare.com/mirrors", "docker", "https://mirror-docker.runflare.com", "/v2/", "https://runflare.com/mirrors"),
    EndpointSeed("IranServer", "ایران‌سرور", "https://mirror.iranserver.com", "pypi", "https://mirror.iranserver.com/pypi", "/simple/pip/", MIRAVA_SOURCE),
    EndpointSeed("IranServer", "ایران‌سرور", "https://mirror.iranserver.com", "npm", "https://mirror.iranserver.com/npm", "/-/ping", MIRAVA_SOURCE),
    EndpointSeed("IranServer", "ایران‌سرور", "https://mirror.iranserver.com", "debian", "https://mirror.iranserver.com/debian", "/dists/stable/Release", "https://mirror.iranserver.com"),
    EndpointSeed("IranServer", "ایران‌سرور", "https://mirror.iranserver.com", "ubuntu", "https://mirror.iranserver.com/ubuntu", "/dists/noble/Release", "https://mirror.iranserver.com"),
    EndpointSeed("IranServer", "ایران‌سرور", "https://mirror.iranserver.com", "docker", "https://docker.iranserver.com", "/v2/", MIRAVA_SOURCE),
    EndpointSeed("ArvanCloud", "ابر آروان", "https://www.arvancloud.ir/fa/dev", "debian", "https://mirror.arvancloud.ir/debian", "/dists/stable/Release", "https://www.arvancloud.ir/en/dev/linux-repository"),
    EndpointSeed("ArvanCloud", "ابر آروان", "https://www.arvancloud.ir/fa/dev", "ubuntu", "https://mirror.arvancloud.ir/ubuntu", "/dists/noble/Release", UBUNTU_SOURCE, True),
    EndpointSeed("ArvanCloud", "ابر آروان", "https://www.arvancloud.ir/fa/dev", "docker", "https://docker.arvancloud.ir", "/v2/", "https://www.arvancloud.ir/fa/dev/docker"),
    EndpointSeed("Chabokan", "چابکان", "https://iran.chabokan.net", "pypi", "https://mirror2.chabokan.net/pypi", "/simple/pip/", "https://iran.chabokan.net"),
    EndpointSeed("Chabokan", "چابکان", "https://iran.chabokan.net", "npm", "https://mirror2.chabokan.net/npm", "/-/ping", "https://iran.chabokan.net"),
    EndpointSeed("Chabokan", "چابکان", "https://iran.chabokan.net", "docker", "https://mirror2.chabokan.net", "/v2/", "https://iran.chabokan.net"),
    EndpointSeed("Liara", "لیارا", "https://liara.ir/mirrors", "pypi", "https://pypi.liara.ir", "/simple/pip/", "https://liara.ir/mirrors"),
    EndpointSeed("Liara", "لیارا", "https://liara.ir/mirrors", "npm", "https://npm.liara.ir", "/-/ping", "https://liara.ir/mirrors"),
    EndpointSeed("Liara", "لیارا", "https://liara.ir/mirrors", "debian", "https://mirror.liara.ir/debian", "/dists/stable/Release", "https://liara.ir/mirrors"),
    EndpointSeed("Liara", "لیارا", "https://liara.ir/mirrors", "ubuntu", "https://mirror.liara.ir/ubuntu", "/dists/noble/Release", "https://liara.ir/mirrors"),
    EndpointSeed("Liara", "لیارا", "https://liara.ir/mirrors", "docker", "https://docker.liara.ir", "/v2/", "https://liara.ir/mirrors"),
    EndpointSeed("Pardisco", "پردیسکو", "https://mirrors.pardisco.co", "pypi", "https://mirrors.pardisco.co/pypi", "/simple/pip/", "https://mirrors.pardisco.co"),
    EndpointSeed("Pardisco", "پردیسکو", "https://mirrors.pardisco.co", "npm", "https://mirrors.pardisco.co/npm", "/-/ping", "https://mirrors.pardisco.co"),
    EndpointSeed("Pardisco", "پردیسکو", "https://mirrors.pardisco.co", "debian", "https://mirrors.pardisco.co/debian", "/dists/stable/Release", "https://mirrors.pardisco.co"),
    EndpointSeed("Pardisco", "پردیسکو", "https://mirrors.pardisco.co", "ubuntu", "https://mirrors.pardisco.co/ubuntu", "/dists/noble/Release", "https://mirrors.pardisco.co"),
    EndpointSeed("Pardisco", "پردیسکو", "https://mirrors.pardisco.co", "docker", "https://mirrors.pardisco.co", "/v2/", "https://mirrors.pardisco.co"),
    EndpointSeed("IUT", "دانشگاه صنعتی اصفهان", "https://repo.iut.ac.ir", "debian", "https://repo.iut.ac.ir/repo/debian", "/dists/stable/Release", "https://repo.iut.ac.ir"),
    EndpointSeed("IUT", "دانشگاه صنعتی اصفهان", "https://repo.iut.ac.ir", "ubuntu", "https://repo.iut.ac.ir/repo/ubuntu", "/dists/noble/Release", "https://repo.iut.ac.ir"),
    EndpointSeed("Shatel", "شاتل", "https://mirror.shatel.ir", "debian", "https://mirror.shatel.ir/debian", "/dists/stable/Release", MIRAVA_SOURCE),
    EndpointSeed("Shatel", "شاتل", "https://mirror.shatel.ir", "ubuntu", "https://mirror.shatel.ir/ubuntu", "/dists/noble/Release", MIRAVA_SOURCE),
    EndpointSeed("MobinHost", "مبین‌هاست", "https://mirror.mobinhost.com", "debian", "https://mirror.mobinhost.com/debian", "/dists/stable/Release", "https://mirror.mobinhost.com"),
    EndpointSeed("MobinHost", "مبین‌هاست", "https://mirror.mobinhost.com", "ubuntu", "https://mirror.mobinhost.com/ubuntu", "/dists/noble/Release", "https://mirror.mobinhost.com"),
    EndpointSeed("MobinHost", "مبین‌هاست", "https://docker.mobinhost.com", "docker", "https://docker.mobinhost.com", "/v2/", "https://docker.mobinhost.com"),
    EndpointSeed("Ubuntu Iran alias", "نام مستعار ایران اوبونتو", "https://ir.archive.ubuntu.com/ubuntu", "ubuntu", "https://ir.archive.ubuntu.com/ubuntu", "/dists/noble/Release", UBUNTU_SOURCE, True),
    EndpointSeed("Hostinja", "هاستینجا", "https://mirrors.pol.hostinja.com/ubuntu", "ubuntu", "https://mirrors.pol.hostinja.com/ubuntu", "/dists/noble/Release", UBUNTU_SOURCE, True),
    EndpointSeed("Abrha", "ابرها", "https://repo.abrha.net", "debian", "https://repo.abrha.net/debian", "/dists/stable/Release", MIRAVA_SOURCE),
    EndpointSeed("Abrha", "ابرها", "https://repo.abrha.net", "ubuntu", "https://repo.abrha.net/ubuntu", "/dists/noble/Release", MIRAVA_SOURCE),
    EndpointSeed("HamDocker", "هم‌داکر", "https://hamdocker.ir", "docker", "https://hub.hamdocker.ir", "/v2/", "https://hamravesh.com/blog/container-registry-mirroring-and-caching/"),
    EndpointSeed("Kernel.ir", "کرنل ایران", "https://docker.kernel.ir", "docker", "https://docker.kernel.ir", "/v2/", MIRAVA_SOURCE),
]


def seed_database() -> dict[str, int]:
    created = {"services": 0, "providers": 0, "endpoints": 0}
    services: dict[str, Service] = {}
    for item in SERVICES:
        service, was_created = Service.objects.update_or_create(slug=item["slug"], defaults=item)
        services[item["slug"]] = service
        created["services"] += int(was_created)

    for item in ENDPOINTS:
        provider, provider_created = MirrorProvider.objects.update_or_create(
            name=item.provider,
            defaults={"persian_name": item.persian_name, "website": item.website},
        )
        created["providers"] += int(provider_created)
        _, endpoint_created = MirrorEndpoint.objects.update_or_create(
            service=services[item.service],
            base_url=item.base_url.rstrip("/"),
            defaults={
                "provider": provider,
                "health_path": item.health_path,
                "source_url": item.source_url,
                "official": item.official,
                "enabled": True,
            },
        )
        created["endpoints"] += int(endpoint_created)

    AppSetting.set_value("refresh_interval_seconds", settings.MIRROR_DEFAULT_INTERVAL_SECONDS)
    return created
