# SPDX-License-Identifier: BSD-2-Clause
"""Promote one archived image. No Docker builds or binCFI release events."""

import json
import os
import re
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

from lib.build import catalog, inspect, out, run
from lib.candidate import (
    check_image_identity,
    check_sources,
    eligible,
    selection,
    sha,
)
from lib.identity import DISCLAIMER

REPO = "bincfi/bincfi-images"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def api(path):
    return json.loads(out("gh", "api", f"repos/{REPO}/{path}"))


def trusted(source, revision):
    return (
        source["conclusion"] == "success"
        and source["event"] == "workflow_dispatch"
        and source["path"] == ".github/workflows/build.yml"
        and source["head_repository"]["full_name"] == REPO
        and source["head_branch"] == "main"
        and source["head_sha"] == revision
    )


def gate(name, number, revision):
    cfg = catalog()["images"].get(name, {})
    require(cfg.get("publish") is True, "service is not approved for distribution")
    require(re.fullmatch("[1-9][0-9]*", number), "expected a numeric build run ID")
    require(api("commits/main")["sha"] == revision, "main advanced, rebuild and review")
    source = api("actions/runs/" + number)
    require(trusted(source, revision), "untrusted or stale build")
    attempt = str(source["run_attempt"])
    artifacts = api("actions/runs/" + number + "/artifacts?per_page=100")["artifacts"]
    available = {a["name"] for a in artifacts if not a["expired"]}
    require(
        {f"{kind}-{name}-{attempt}" for kind in ("evidence", "candidate")} <= available,
        "missing or expired candidate, rerun the whole build",
    )
    require_reviewers()
    return attempt


def require_reviewers():
    rules = api("environments/ghcr")["protection_rules"]
    require(
        any(
            rule["type"] == "required_reviewers" and rule.get("reviewers")
            for rule in rules
        ),
        "configure ghcr required reviewers first",
    )


def validate(folder, name, revision):
    sums = json.loads((folder / "checksums.json").read_text())
    require(
        set(sums) == {"image.tar", "report.json", "image.spdx.json"},
        "incomplete evidence",
    )
    for file, digest in sums.items():
        require(sha(folder / file) == digest, "checksum mismatch for " + file)
    record = json.loads((folder / "report.json").read_text())
    require(
        record["name"] == name and record["revision"] == revision and eligible(record),
        "candidate does not match this catalog and commit",
    )
    for case in ("default", "custom"):
        for side in ("original", "protected"):
            require(len(record[case][side]) == 2, "missing comparison")
    return record


def load(folder, record):
    run("docker", "load", "-i", str(folder / "image.tar"))
    info = inspect(record["tag"])
    require(
        info["Id"] == record["image"]
        and (info["Os"], info["Architecture"]) == ("linux", "amd64"),
        "unexpected image",
    )
    check_labels(info["Config"]["Labels"], record)
    check_image_identity(record)


def check_labels(labels, record):
    for key, value in {
        "dev.bincfi.version": record["bincfi"],
        "dev.bincfi.wheel": record["wheel"],
        "org.opencontainers.image.revision": record["revision"],
        "org.opencontainers.image.source": "https://github.com/" + REPO,
        "org.opencontainers.image.base.digest": record["upstream"].split("@")[1],
        "org.opencontainers.image.version": record["application"],
    }.items():
        require(labels[key] == value, "mismatched image label " + key)


def existing(ref):
    pull = subprocess.run(
        ["docker", "pull", ref], capture_output=True, text=True, check=False
    )
    if not pull.returncode:
        return inspect(ref)["Id"]
    if re.search(
        "manifest unknown|manifest_unknown|: not found|manifest .* not found",
        pull.stderr,
        re.I,
    ):
        return None
    raise RuntimeError(pull.stderr)


def push(image, ref):
    run("docker", "tag", image, ref)
    run("docker", "push", ref)


def public_pull(config, ref):
    # GHCR creates private packages on the first push. Give the owner time
    # to change visibility, keeping the alias checks in this approved job.
    for attempt in range(41):
        pull = subprocess.run(
            ["docker", "--config", config, "pull", ref], capture_output=True, text=True
        )
        if pull.returncode == 0:
            return pull.stdout
        if attempt == 40 or "unauthorized" not in pull.stderr.lower():
            raise RuntimeError(pull.stderr)
        if not attempt:
            name = ref.split("/")[-1].split(":")[0]
            print(
                f"::warning::Anonymous pull unauthorized. Review visibility at https://github.com/orgs/bincfi/packages/container/{name}/settings",
                flush=True,
            )
        time.sleep(15)


def anonymous(ref, image):
    repo = ref.rsplit(":", 1)[0]
    with tempfile.TemporaryDirectory() as config:
        result = public_pull(config, ref)
        require(inspect(ref)["Id"] == image, "unexpected public tag")
        digest = re.search(r"Digest: (sha256:[a-f0-9]{64})", result)
        require(digest, "registry did not return a digest")
        pinned = repo + "@" + digest.group(1)
        run("docker", "--config", config, "pull", pinned)
        require(inspect(pinned)["Id"] == image, "unexpected public digest")
        return pinned


def retest(name, pinned):
    from lib.verify import exercise

    for custom in (False, True):
        exercise(name, pinned, True, custom)


def set_alias(alias, image, pinned, number, *, missing_only=False):
    previous = existing(alias)
    if previous and previous != image:
        require(not missing_only, "refusing to replace " + alias)
        labels = inspect(previous)["Config"]["Labels"]
        require(
            labels["org.opencontainers.image.source"] == "https://github.com/" + REPO
            and int(labels["dev.bincfi.build"]) < int(number),
            "refusing to move alias backwards",
        )
    if previous != image:
        # Copy the single-platform manifest without wrapping it in a new index.
        run(
            "docker",
            "buildx",
            "imagetools",
            "create",
            "--prefer-index=false",
            "--tag",
            alias,
            pinned,
        )
    require(anonymous(alias, image) == pinned, "alias digest mismatch")


def promote(repo, record, number):
    version = record["application"]
    tag = f"{version}-bincfi{record['bincfi']}-r{number}"
    ref = repo + ":" + tag
    image = record["image"]
    old = existing(ref)
    require(old in (None, image), "refusing to replace " + ref)
    if not old:
        push(image, ref)
    pinned = anonymous(ref, image)
    retest(record["name"], pinned)
    alias = repo + ":" + version
    latest = repo + ":latest"
    set_alias(alias, image, pinned, number)
    set_alias(latest, image, pinned, number)
    return {"immutable": ref, "digest": pinned, "alias": alias, "latest": latest}


@contextmanager
def registry_login():
    with tempfile.TemporaryDirectory() as auth:
        previous = os.environ.get("DOCKER_CONFIG")
        run(
            "docker",
            "--config",
            auth,
            "login",
            "ghcr.io",
            "-u",
            os.environ["GITHUB_ACTOR"],
            "--password-stdin",
            input=os.environ["GH_TOKEN"],
            text=True,
        )
        os.environ["DOCKER_CONFIG"] = auth
        try:
            yield
        finally:
            if previous is None:
                del os.environ["DOCKER_CONFIG"]
            else:
                os.environ["DOCKER_CONFIG"] = previous


def review_summary(names, number):
    if not (path := os.getenv("GITHUB_STEP_SUMMARY")):
        return
    items = catalog()["images"]
    with open(path, "a") as stream:
        print(
            f"### [Build {number}](https://github.com/{REPO}/actions/runs/{number})",
            file=stream,
        )
        print(
            "Review the reports and source before approving the ghcr deployment. "
            "Package settings become available after the first push. "
            "If the new package is private, an owner must make it public "
            "for the anonymous pull to pass. This visibility change is irreversible.\n",
            file=stream,
        )
        print("| Service | Version | Source | Package visibility |", file=stream)
        print("| --- | --- | --- | --- |", file=stream)
        for name in names:
            cfg = items[name]
            print(
                f"| {name} | {cfg['version']} | [Archive]({cfg['sources']}) | "
                f"[{name} settings](https://github.com/orgs/bincfi/packages/container/{name}/settings) |",
                file=stream,
            )


def main():
    name = os.environ["SERVICE"]
    number = os.environ["BUILD_RUN"]
    revision = out("git", "rev-parse", "HEAD")
    if sys.argv[1] == "gate":
        require(name.strip() != "all", "list the services reviewed for publication")
        names = selection(name, "")
        attempts = {gate(service, number, revision) for service in names}
        require(len(attempts) == 1, "build attempt changed during preflight")
        for service in names:
            check_sources(service)
        review_summary(names, number)
        with open(os.environ["GITHUB_OUTPUT"], "a") as stream:
            print("attempt=" + attempts.pop(), file=stream)
            print("services=" + json.dumps(names), file=stream)
        return
    attempt = gate(name, number, revision)
    check_sources(name)
    require(
        sys.argv[1] == "promote" and attempt == os.environ["ATTEMPT"],
        "build attempt changed",
    )
    folder = Path("candidate")
    record = validate(folder, name, revision)
    load(folder, record)
    require(
        inspect(record["image"])["Config"]["Labels"]["dev.bincfi.build"] == number,
        "wrong build",
    )
    with registry_login():
        release = promote("ghcr.io/bincfi/" + name, record, number)
    release.update(
        build=f"https://github.com/{REPO}/actions/runs/{number}",
        sources=catalog()["images"][name]["sources"],
        revision=revision,
        compatibility=f"https://github.com/{REPO}/blob/{revision}/images/{name}/README.md",
    )
    metadata = folder / "release.json"
    metadata.write_text(json.dumps(release, indent=2) + "\n")
    run(
        "gh",
        "release",
        "create",
        name + "-r" + number,
        "--target",
        revision,
        "--latest=false",
        "--title",
        release["immutable"],
        "--notes",
        f"Pull `{release['digest']}`\n\n{DISCLAIMER}\n\n[Notices and source]({release['sources']}) · [Compatibility]({release['compatibility']})",
        str(metadata),
        str(folder / "report.json"),
        str(folder / "image.spdx.json"),
        str(folder / "checksums.json"),
    )


if __name__ == "__main__":
    main()
