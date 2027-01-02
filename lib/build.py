# SPDX-License-Identifier: BSD-2-Clause
import json
import os
import re
import shutil
import subprocess
import tempfile
import tomllib
from pathlib import Path

from lib.identity import identity
from lib.toolkit import toolkit, toolkit_tag


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def out(*args):
    return subprocess.check_output(args, text=True).strip()


def inspect(ref):
    return json.loads(out("docker", "image", "inspect", ref))[0]


def catalog():
    data = tomllib.loads(Path("catalog.toml").read_text())
    defaults = data["defaults"]
    if (defaults["platform"], defaults["mode"]) != (
        "linux/amd64",
        "deny",
    ) or not re.fullmatch("[a-f0-9]{64}", defaults["wheel_sha256"]):
        raise ValueError("unsupported platform, policy or wheel digest")
    for name, item in data["images"].items():
        if item["status"] not in (
            "planned",
            "experimental",
            "verified",
            "published",
            "blocked",
        ):
            raise ValueError(name)
        if item["publish"] and (
            item["status"] not in ("verified", "published")
            or not item.get("sources", "").startswith(
                "https://github.com/bincfi/bincfi-images/releases/tag/"
            )
            or not re.fullmatch("[a-f0-9]{64}", item.get("source_sha256", ""))
        ):
            raise ValueError(f"{name} requires verified status and license sources")
        if item["status"] not in ("planned", "blocked"):
            if not re.fullmatch(
                r"sha256:[a-f0-9]{64}", item["digest"]
            ) or not re.fullmatch("[a-f0-9]{64}", item["entry_sha256"]):
                raise ValueError(name)
    return data


def selected(target):
    items = catalog()["images"]
    available = [
        k for k, v in items.items() if v["status"] not in ("planned", "blocked")
    ]
    if target == "all":
        return available
    if target not in available:
        raise ValueError(f"{target} is not implemented or is blocked")
    return [target]


def build(name, version, override=None):
    data = catalog()
    for stale in ("build.json", "report.json"):
        Path("build", name, stale).unlink(missing_ok=True)
    cfg = data["images"][name]
    defaults = data["defaults"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("expected stable binCFI version")
    repo = cfg["upstream"].split(":")[0]
    if override and override == cfg.get("test_tag"):
        digest = cfg["test_digest"]
    elif override:
        if not re.fullmatch(r"[A-Za-z0-9._-]+", override):
            raise ValueError("expected tag only")
        run("docker", "pull", "--platform", "linux/amd64", repo + ":" + override)
        digest = inspect(repo + ":" + override)["RepoDigests"][0].split("@")[1]
    else:
        digest = cfg["digest"]
    base = repo + "@" + digest
    if subprocess.run(
        ["docker", "image", "inspect", base], capture_output=True
    ).returncode:
        run("docker", "pull", "--platform", "linux/amd64", base)
    upstream = base
    if cfg.get("reference"):
        if override:
            raise ValueError("package reference images use the pinned Debian base")
        base = "bci-base/" + name + ":" + cfg["version"]
        run(
            "docker",
            "build",
            "--build-arg",
            "BASE=" + upstream,
            "-t",
            base,
            "images/" + name + "/base",
        )
    info = inspect(base)
    if info["Architecture"] != "amd64" or info["Os"] != "linux":
        raise ValueError("expected linux/amd64")
    pin = defaults["wheel_sha256"] if version == defaults["bincfi_version"] else None
    legacy = name == "mysql"
    tool = toolkit_tag(version, legacy)
    if (
        pin
        and subprocess.run(
            ["docker", "image", "inspect", tool], capture_output=True
        ).returncode
        == 0
        and inspect(tool)["Config"]["Labels"].get("dev.bincfi.wheel") == pin
    ):
        wheel = pin
    else:
        tool, wheel = toolkit(version, pin, legacy)
    env = dict(x.split("=", 1) for x in info["Config"]["Env"])
    key = {"postgresql": "PG_VERSION", "apache": "HTTPD_VERSION"}.get(
        name, name.upper() + "_VERSION"
    )
    if name == "wordpress":
        php = out(
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--entrypoint",
            "cat",
            base,
            "/usr/src/wordpress/wp-includes/version.php",
        )
        app = re.search(r"\$wp_version = '([0-9.]+)'", php)[1]
    else:
        app = env[key].split(":")[-1].split("+")[0].split("-")[0]
    if not override and app != cfg["version"]:
        raise ValueError("application version differs from catalog")
    # Exercise the actual upstream before freezing the deny-mode store.
    from lib.verify import exercise

    # Services with reviewed module manifests need no live discovery.
    modules = (
        []
        if cfg.get("manifest")
        else sorted(
            {
                path
                for sample in exercise(name, base, False, True)
                for path in sample["modules"]
                if ".so" in Path(path).name
                and not Path(path).name.startswith("ld-linux")
            }
        )
    )
    if (not modules and not cfg.get("manifest")) or any(
        not re.fullmatch(r"/[a-zA-Z0-9._+/-]+", m) for m in modules
    ):
        raise ValueError("unexpected upstream library paths")
    tag = "bci-local/" + name + ":" + version
    if name == "redis":
        tag = f"bci-local/redis:{app}-bincfi{version}"
    revision = out("git", "rev-parse", "HEAD")
    labels = identity(
        name, app, repo + ":" + override if override else cfg["upstream"], revision
    )
    with tempfile.TemporaryDirectory() as tmp:
        for path in [
            Path("images", name, "Dockerfile"),
            Path("images", name, "prewarm.txt"),
            Path("lib/prepare.py"),
        ]:
            shutil.copy(path, tmp)
        notices = Path("images", name, "distribution", "notices")
        if name == "redis" and (
            digest != cfg["digest"] or version != defaults["bincfi_version"]
        ):
            testing = Path(tmp, "notices")
            testing.mkdir()
            (testing / "README.md").write_text(
                f"Redis {app} with binCFI {version}. Local evaluation only. See https://redis.io/legal/licenses/ for terms.\n"
            )
        elif notices.is_dir():
            shutil.copytree(notices, Path(tmp, "notices"))
        with Path(tmp, "prewarm.txt").open("a") as paths:
            paths.write("\n" + "\n".join(modules) + "\n")
        run(
            "docker",
            "build",
            "--build-arg",
            "UPSTREAM=" + base,
            "--build-arg",
            "TOOLKIT=" + tool,
            "--build-arg",
            "ENTRY_SHA=" + cfg["entry_sha256"],
            "--label",
            "org.opencontainers.image.revision=" + revision,
            "--label",
            "org.opencontainers.image.source=https://github.com/bincfi/bincfi-images",
            "--label",
            "org.opencontainers.image.version=" + app,
            "--label",
            "dev.bincfi.version=" + version,
            "--label",
            "dev.bincfi.wheel=" + wheel,
            "--label",
            "dev.bincfi.build=" + os.environ.get("GITHUB_RUN_ID", "0"),
            "--label",
            "org.opencontainers.image.base.digest=" + digest,
            *(x for k, v in labels.items() for x in ("--label", f"{k}={v}")),
            "-t",
            tag,
            tmp,
        )
    directory = Path("build", name)
    directory.mkdir(exist_ok=True, parents=True)
    result = inspect(tag)
    record = {
        "name": name,
        "discovered": modules,
        "upstream": upstream,
        "baseline": base,
        "baseline_id": info["Id"],
        "application": app,
        "bincfi": version,
        "wheel": wheel,
        "revision": revision,
        "tag": tag,
        "image": result["Id"],
        "size": result["Size"],
        "original_size": info["Size"],
        "override": override,
    }
    (directory / "build.json").write_text(json.dumps(record, indent=2))
