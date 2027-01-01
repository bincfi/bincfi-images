# SPDX-License-Identifier: BSD-2-Clause
"""Build the private preparation tools from the published wheel, never from a source checkout."""

import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile


def toolkit_tag(version, legacy):
    return "bci-toolkit:" + version + ("-bullseye" if legacy else "")


def toolkit(version, expected, legacy=False):
    tag = toolkit_tag(version, legacy)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        name = f"bincfi-{version}-py3-none-any.whl"
        with urlopen(
            f"https://pypi.org/pypi/bincfi/{version}/json", timeout=30
        ) as resp:
            package = next(
                item for item in json.load(resp)["urls"] if item["filename"] == name
            )
        digest = package["digests"]["sha256"]
        if expected and expected != digest:
            raise ValueError("PyPI wheel differs from the reviewed wheel")
        with urlopen(package["url"], timeout=60) as resp:
            data = resp.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("wheel checksum mismatch")
        (root / name).write_bytes(data)
        with ZipFile(root / name) as archive:
            for asset in ("Dockerfile", "bundle.sh", "prepare", "launch"):
                (root / asset).write_bytes(archive.read("bincfi/_docker/" + asset))
                if asset in ("prepare", "launch"):
                    (root / asset).chmod(0o755)
        path = root / "Dockerfile"
        recipe = path.read_text()
        if legacy:
            # Oracle Linux 9 ships glibc 2.34. Build private tools against
            # the older ABI while keeping the application loader intact.
            recipe = recipe.replace(
                "python:3.12-slim-bookworm",
                "python@sha256:411fa4dcfdce7e7a3057c45662beba9dcd4fa36b2e50a2bfcd6c9333e59bf0db",
            )
        marker = '"bincfi==${BINCFI_VERSION}"'
        if recipe.count(marker) != 1 or recipe.count("RUN pip install") != 1:
            raise ValueError("unrecognized binCFI toolkit recipe")
        path.write_text(
            recipe.replace(
                "RUN pip install", f"COPY {name} /tmp/\nRUN pip install"
            ).replace(marker, f"/tmp/{name}")
        )
        subprocess.run(
            [
                "docker",
                "build",
                "-t",
                tag,
                "--label",
                "dev.bincfi.wheel=" + digest,
                tmp,
            ],
            check=True,
        )
    actual = subprocess.check_output(
        ["docker", "run", "--rm", "--network", "none", tag, "--version"], text=True
    )
    if actual.strip() != "bincfi " + version:
        raise ValueError(actual)
    return tag, digest
