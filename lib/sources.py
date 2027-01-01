# SPDX-License-Identifier: BSD-2-Clause
"""Create the corresponding source archive from reviewed release inputs."""

import json
import re
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from lib.candidate import sha

TOOLS = {
    "binCFI.tar.gz": (
        "3b47479418010cdb1d55c31e66205d38e99314ddbfb07b079836875c0a6dd961",
        "https://codeload.github.com/bincfi/binCFI/tar.gz/961f5147c72a94ba83c7a69b3c4b6d18b0837a82",
    ),
}
EXTRA = {
    "redis": {
        "redis.tar.gz": (
            "c4a315a3ab32d864624605a7faf70df906f05a186054bfb84997c78440660748",
            "https://codeload.github.com/redis/redis/tar.gz/refs/tags/7.2.17",
        ),
        "docker-redis.tar.gz": (
            "c5e134fcdb939d0fca2fd9d98e53a47209003b6c4c77c542f028a0e8e9d07ee0",
            "https://codeload.github.com/redis/docker-library-redis/tar.gz/f40d1b25dbd4ab13868e764644d5e7298b3440c8",
        ),
    },
    "nginx": {
        "docker-nginx.tar.gz": (
            "10f5d1307afc8645caa52c1913f12864b0cc9013da4c97cc4b0f6c0974bc0020",
            "https://codeload.github.com/nginx/docker-nginx/tar.gz/0f97ccfcfb9b2c1947583e741d33ee2535953ffa",
        ),
    },
    "valkey": {
        "valkey.tar.gz": (
            "5cf90c3d46a482aaa9e4b73fdd56ed08efde5a84f79ade9ce6f40f019fc8b66b",
            "https://codeload.github.com/valkey-io/valkey/tar.gz/refs/tags/9.1.5",
        ),
        "docker-valkey.tar.gz": (
            "8f59a70ff184e87602c96f58830c72ad94f75b997f24dadd809fef8ec3b6189f",
            "https://codeload.github.com/valkey-io/valkey-container/tar.gz/bd47948f8fece91c8675f416493f570dab8a73da",
        ),
    },
    "memcached": {
        "memcached.tar.gz": (
            "1a8ecf423b528147f8fb7a1ef36228e09e705ca58f8f8aa2efc09e7d43b5b13e",
            "https://memcached.org/files/memcached-1.6.47.tar.gz",
        ),
        "docker-memcached.tar.gz": (
            "5677f89c192cde4b8f5ec97b8dd3df5db27e163e29974605d77cbc3788b51437",
            "https://codeload.github.com/docker-library/memcached/tar.gz/f9769c6cc111e289fc5d504c308749a883f58866",
        ),
    },
}


def rpm_sources(root):
    expected = {
        row.split()[2]
        for row in (root / "packages").read_text().splitlines()
        if not row.startswith("gpg-pubkey ")
    }
    files = {}
    for row in (root / "sources.tsv").read_text().splitlines():
        name, digest, size, url = row.split("\t")
        if (
            not name.endswith(".src.rpm")
            or Path(name).name != name
            or not url.startswith(
                ("https://yum.oracle.com/", "https://repo.mysql.com/")
            )
            or not url.endswith("/" + name)
            or name not in expected
        ):
            raise ValueError(row)
        expected.remove(name)
        files[Path("rpm", name)] = (digest, url)
    if expected:
        raise ValueError("missing source RPMs")
    return files


def deb_sources(root):
    expected = {
        tuple(row.split()[2:]) for row in (root / "packages").read_text().splitlines()
    }
    files = {}
    descriptors = set()
    for row in (root / "sources.tsv").read_text().splitlines():
        package, version, digest, size, url = row.split("\t")
        name = url.split("/")[-1]
        path = Path("packages", package, name)
        if (
            (package, version) not in expected
            or path in files
            or ".." in path.parts
            or not url.startswith(
                (
                    "https://deb.debian.org/",
                    "https://nginx.org/packages/",
                    "https://apt.postgresql.org/pub/repos/apt/",
                    "https://archive.ubuntu.com/ubuntu/",
                    "https://snapshot.ubuntu.com/ubuntu/",
                    "https://archive.mariadb.org/",
                )
            )
        ):
            raise ValueError(row)
        if name.endswith(".dsc"):
            descriptors.add((package, version))
        files[path] = (digest, url)
    if root.parent.name == "mariadb":
        # MariaDB provides a separate Galera release tarball with packaging.
        expected.remove(("galera-4", "26.4.29-ubu2404"))
    if expected != descriptors:
        raise ValueError("incomplete source inventory")
    return files


def inputs(service):
    root = Path("images", service, "distribution")
    files = rpm_sources(root) if service == "mysql" else deb_sources(root)
    extra = root / "extras.json"
    archives = (
        json.loads(extra.read_text()) if extra.exists() else EXTRA.get(service, {})
    )
    if service == "mariadb" and "galera.tar.gz" not in archives:
        raise ValueError("missing Galera source")
    for name, (digest, url) in (archives | TOOLS).items():
        if not re.fullmatch(
            r"[A-Za-z0-9._-]+\.tar\.(gz|xz)", name
        ) or not url.startswith("https://"):
            raise ValueError(name)
        files[Path(name)] = (digest, url)
    return files


def check_descriptors(files):
    covered = set()
    for path in files:
        if path.suffix != ".dsc":
            continue
        section = path.read_text().split("Checksums-Sha256:\n")[1].split("\nFiles:")[0]
        for digest, size, name in re.findall(
            r"^ ([0-9a-f]{64}) +(\d+) +(\S+)$", section, re.M
        ):
            part = path.parent / name
            if files[part] != digest or part.stat().st_size != int(size):
                raise ValueError(name)
            covered.add(part)
    if covered != {p for p in files if p.suffix != ".dsc"}:
        raise ValueError("archive files do not match source descriptors")


def bundle(service, cache, output):
    root = Path("images", service, "distribution")

    def fetch(entry):
        path, (digest, url) = entry
        # Different distributions can ship different bytes under the same
        # source filename. Give Ubuntu its own namespace in the download cache.
        file = (
            cache / "ubuntu"
            if service == "mariadb" and path.parts[0] == "packages"
            else cache
        ) / path
        if not file.exists():
            file.parent.mkdir(exist_ok=True, parents=True)
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--retry",
                    "3",
                    "--max-time",
                    "300",
                    url,
                    "-o",
                    str(file),
                ],
                check=True,
            )
        if sha(file) != digest:
            raise ValueError("source checksum mismatch " + str(file))
        return path, file

    with ThreadPoolExecutor(6) as pool:
        files = dict(pool.map(fetch, inputs(service).items()))
    check_descriptors(
        {file: sha(file) for path, file in files.items() if path.parts[0] == "packages"}
    )
    if (root / "extras.json").exists():
        files[Path("extras.json")] = root / "extras.json"
    files.update(
        {
            Path("packages.txt"): root / "packages",
            Path("sources.tsv"): root / "sources.tsv",
            Path("README.md"): root / "README.md",
        }
    )
    files.update(
        {path.relative_to(root): path for path in (root / "notices").iterdir()}
    )
    with tempfile.TemporaryDirectory() as tmp:
        recipe = Path(tmp, "bincfi-images.tar.gz")
        subprocess.run(
            [
                "git",
                "archive",
                "--prefix=bincfi-images/",
                "--format=tar.gz",
                "-o",
                str(recipe),
                "HEAD",
            ],
            check=True,
        )
        files[Path(recipe.name)] = recipe
        hashes = Path(tmp, "SHA256SUMS")
        hashes.write_text(
            "".join(f"{sha(file)}  {name}\n" for name, file in sorted(files.items()))
        )
        files[Path(hashes.name)] = hashes
        with tarfile.open(output, "w") as archive:
            for name, file in sorted(files.items()):
                entry = tarfile.TarInfo(service + "-sources/" + str(name))
                entry.size = file.stat().st_size
                with file.open("rb") as stream:
                    archive.addfile(entry, stream)
    print(sha(output), output.name)


if __name__ == "__main__":
    bundle(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
