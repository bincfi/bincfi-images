# SPDX-License-Identifier: BSD-2-Clause
"""Collect evidence for a passing image. Keep archives private until review."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.request import Request, urlopen

from lib.build import catalog, inspect, run, selected
from lib.identity import check_identity, identity


def selection(value, tag):
    names = (
        selected("all")
        if value.strip() == "all"
        else [part.strip() for part in value.split(",")]
    )
    if (
        not set(names) <= set(selected("all"))
        or len(names) != len(set(names))
        or (tag and len(names) != 1)
    ):
        raise ValueError(
            "choose distinct implemented services and at most one for a tag override"
        )
    return names


def sha(file):
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def eligible(record):
    cfg = catalog()
    item = cfg["images"][record["name"]]
    defaults = cfg["defaults"]
    return (
        item["publish"] is True
        and not record["override"]
        and record["upstream"] == item["upstream"].split(":")[0] + "@" + item["digest"]
        and record["application"] == item["version"]
        and record["wheel"] == defaults["wheel_sha256"]
        and record["bincfi"] == defaults["bincfi_version"]
    )


def check_image_identity(record):
    """Refuse an image that still names the upstream project as its source."""
    upstream = catalog()["images"][record["name"]]["upstream"]
    check_identity(
        inspect(record["image"])["Config"]["Labels"],
        identity(record["name"], record["application"], upstream, record["revision"]),
    )


def check_sources(name):
    item = catalog()["images"][name]
    tag = item["sources"].rsplit("/", 1)[-1]
    url = "https://api.github.com/repos/bincfi/bincfi-images/releases/tags/" + tag
    request = Request(url)
    if token := os.environ.get("GH_TOKEN"):
        request.add_unredirected_header("Authorization", "Bearer " + token)
    with urlopen(request, timeout=30) as response:
        release = json.load(response)
    if (
        release["draft"]
        or release["html_url"] != item["sources"]
        or not any(
            asset["name"] == name + "-sources.tar"
            and asset["state"] == "uploaded"
            and asset["digest"] == "sha256:" + item["source_sha256"]
            for asset in release["assets"]
        )
    ):
        raise ValueError("missing or changed corresponding source archive")
    # No authorization header on the public download, including redirects.
    download = f"https://github.com/bincfi/bincfi-images/releases/download/{tag}/{name}-sources.tar"
    with urlopen(
        Request(download, headers={"Range": "bytes=0-0"}), timeout=60
    ) as response:
        if not response.read(1):
            raise ValueError("empty source archive")


def check_notice_files(record):
    root = Path("images", record["name"], "distribution")
    args = ["docker", "run", "--rm", "--network", "none", "--entrypoint"]
    if record["name"] == "mysql":
        lines = subprocess.check_output(
            [
                *args,
                "rpm",
                record["image"],
                "-qa",
                "--qf",
                "%{NAME} %{VERSION}-%{RELEASE} %{SOURCERPM}\n",
            ]
        )
        packages = b"".join(sorted(lines.splitlines(keepends=True)))
    else:
        packages = subprocess.check_output(
            [
                *args,
                "dpkg-query",
                record["image"],
                "-W",
                "-f=${Package} ${Version} ${source:Package} ${source:Version}\n",
            ]
        )
    if packages != (root / "packages").read_bytes():
        raise ValueError("package inventory differs from reviewed source")
    expected = "".join(
        f"{sha(path)}  /usr/share/doc/bincfi-images/{path.name}\n"
        for path in (root / "notices").iterdir()
    )
    run(*args, "sha256sum", "-i", record["image"], "-c", "-", input=expected, text=True)


def collect(name):
    folder = Path("build", name)
    report = folder / "report.json"
    record = json.loads(report.read_text())
    if record["name"] != name or inspect(record["tag"])["Id"] != record["image"]:
        raise ValueError("image changed since comparison")
    archive = folder / "image.tar"
    sbom = folder / "image.spdx.json"
    with archive.open("wb") as output:
        run("docker", "save", record["tag"], stdout=output)
    run(
        "syft",
        "scan",
        "docker-archive:" + str(archive),
        "-o",
        "spdx-json=" + str(sbom),
        env={**os.environ, "SYFT_CHECK_FOR_APP_UPDATE": "false"},
    )
    if not json.loads(sbom.read_text()).get("packages"):
        raise ValueError("empty inventory")
    files = [report, sbom]
    if eligible(record):
        check_image_identity(record)
        check_sources(name)
        check_notice_files(record)
        files.append(archive)
    (folder / "checksums.json").write_text(
        json.dumps({f.name: sha(f) for f in files}, indent=2) + "\n"
    )
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as stream:
            print("publishable=" + str(eligible(record)).lower(), file=stream)
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as stream:
            print(
                f"### {name} {record['application']} with binCFI {record['bincfi']}\n",
                file=stream,
            )
            print(
                f"Both profiles passed. Local size changed from {record['original_size']:,} to {record['size']:,} bytes.\n",
                file=stream,
            )
            print(
                f"Upstream `{record['upstream']}`\n\nCandidate `{record['image']}`",
                file=stream,
            )


if __name__ == "__main__":
    for app in selected(sys.argv[1]):
        collect(app)
