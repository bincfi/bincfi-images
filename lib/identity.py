# SPDX-License-Identifier: BSD-2-Clause
"""Name binCFI, not the upstream project, as the source of each image."""

MAINTAINER = "binCFI project"
DISCLAIMER = (
    "Unofficial modified build by the binCFI project. Not affiliated with, "
    "endorsed or supported by the upstream project."
)
TITLES = {
    "nginx": "NGINX",
    "redis": "Redis",
    "valkey": "Valkey",
    "memcached": "Memcached",
    "haproxy": "HAProxy",
    "apache": "Apache HTTP Server",
    "postgresql": "PostgreSQL",
    "mysql": "MySQL",
    "mariadb": "MariaDB",
    "wordpress": "WordPress",
    "node": "Node.js",
    "bind9": "BIND 9",
    "unbound": "Unbound",
    "squid": "Squid",
    "imagemagick": "ImageMagick",
    "ssh": "OpenSSH",
    "pyapp": "FastAPI example",
}
OCI = "org.opencontainers.image."
# Labels that carry build provenance. lib.publish compares their values.
PROVENANCE = {
    OCI + "revision",
    OCI + "source",
    OCI + "version",
    OCI + "base.digest",
    "dev.bincfi.version",
    "dev.bincfi.wheel",
    "dev.bincfi.build",
}
# The upstream license statement stays true for the original component.
INHERITED = {OCI + "licenses"}


def identity(name, version, upstream, revision):
    """Labels that replace any identity inherited from the upstream image."""
    repo = upstream if "/" in upstream else "library/" + upstream
    title = TITLES[name]
    return {
        "maintainer": MAINTAINER,
        OCI + "authors": MAINTAINER,
        OCI + "vendor": MAINTAINER,
        OCI + "title": f"Unofficial binCFI build of {title}",
        OCI + "description": f"{title} {version}. {DISCLAIMER} Research build.",
        OCI + "url": "https://bincfi.dev/deploy/catalog/",
        OCI + "documentation": "https://github.com/bincfi/bincfi-images/blob/"
        f"{revision}/images/{name}/README.md",
        OCI + "base.name": "docker.io/" + repo,
    }


def check_identity(labels, expected):
    for key, value in expected.items():
        if labels.get(key) != value:
            raise ValueError("mismatched identity label " + key)
    if extra := set(labels) - set(expected) - PROVENANCE - INHERITED:
        raise ValueError("unreviewed upstream labels " + ", ".join(sorted(extra)))
