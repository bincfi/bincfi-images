# SPDX-License-Identifier: BSD-2-Clause
"""Collect evidence for a passing image. Keep archives private until review."""

import hashlib
import json
import os
import sys
from pathlib import Path

from lib.build import catalog, inspect, run, selected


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
