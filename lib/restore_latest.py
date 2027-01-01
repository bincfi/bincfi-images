# SPDX-License-Identifier: BSD-2-Clause
"""Restore a missing latest tag from an already published catalog release."""

import json
import os
import re

from lib.build import catalog, inspect, out
from lib.candidate import check_sources
from lib.publish import (
    REPO,
    anonymous,
    api,
    check_labels,
    existing,
    registry_login,
    require,
    require_reviewers,
    retest,
    set_alias,
)


def verify_release(name):
    cfg = catalog()
    item = cfg["images"][name]
    require(item["publish"] is True, "service is not approved for distribution")
    check_sources(name)
    repo = "ghcr.io/bincfi/" + name
    alias = repo + ":" + item["version"]
    image = existing(alias)
    require(image, "missing application tag")
    labels = inspect(image)["Config"]["Labels"]
    number = labels["dev.bincfi.build"]
    require(re.fullmatch("[1-9][0-9]*", number), "invalid build ID")
    release = json.loads(
        out(
            "gh",
            "release",
            "download",
            name + "-r" + number,
            "--repo",
            REPO,
            "--pattern",
            "release.json",
            "--output",
            "-",
        )
    )
    version = cfg["defaults"]["bincfi_version"]
    immutable = f"{alias}-bincfi{version}-r{number}"
    require(
        release["immutable"] == immutable
        and release["alias"] == alias
        and release["sources"] == item["sources"]
        and release["build"] == f"https://github.com/{REPO}/actions/runs/{number}",
        "release does not match the catalog",
    )
    check_labels(
        labels,
        {
            "application": item["version"],
            "upstream": item["upstream"] + "@" + item["digest"],
            "bincfi": version,
            "wheel": cfg["defaults"]["wheel_sha256"],
            "revision": release["revision"],
        },
    )
    pinned = anonymous(immutable, image)
    require(
        pinned == release["digest"] == anonymous(alias, image),
        "release digest mismatch",
    )
    retest(name, pinned)
    return repo + ":latest", image, pinned, number


def main():
    require_reviewers()
    target = verify_release(os.environ["SERVICE"])
    require(
        api("commits/main")["sha"] == out("git", "rev-parse", "HEAD"), "main advanced"
    )
    with registry_login():
        set_alias(*target, missing_only=True)


if __name__ == "__main__":
    main()
