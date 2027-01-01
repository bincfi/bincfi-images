# SPDX-License-Identifier: BSD-2-Clause
"""Run pairs of isolated Compose projects using only disposable volumes."""

import json
import subprocess
import time
from pathlib import Path
from uuid import uuid4

from lib.build import catalog, inspect, out, run
from lib.profiles import conversion, fixtures, options, sql

OBSERVER = (
    "python@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2"
)


def probe(cid, name, protected, scenario, started):
    cfg = catalog()["images"][name]
    script = (
        Path("tests/integration/probe.py").read_text()
        + "\nexec("
        + repr(Path("images", name, "test.py").read_text())
        + ", {})"
    )
    data = subprocess.check_output(
        [
            "docker",
            "run",
            "--rm",
            "--network",
            "container:" + cid,
            "--pid",
            "container:" + cid,
            "--read-only",
            "--cap-drop",
            "ALL",
            "--cap-add",
            "SYS_PTRACE",
            "--cap-add",
            "KILL",
            "--cap-add",
            "DAC_OVERRIDE",
            "-i",
            OBSERVER,
            "python",
            "-I",
            "-",
            name,
            cfg.get("mapped_program", cfg["program"]),
            str(cfg["port"]),
            "yes" if protected else "no",
            scenario,
            str(started),
        ],
        input=script,
        text=True,
        timeout=150,
    )
    return json.loads(data)


def config(name, custom):
    if name not in ("nginx", "memcached", "valkey", "redis"):
        return options(name, custom)
    if not custom:
        return {}
    if name == "nginx":
        return {"environment": {"FIXTURE": "from-template"}}
    if name == "memcached":
        return {"command": ["-m", "32", "-t", "2"]}
    return {"command": ["--appendonly", "yes", "--appendfsync", "always"]}


def tls(cid):
    template = """server {
 listen 8443 ssl;
 ssl_certificate /tmp/cert.pem;
 ssl_certificate_key /tmp/key.pem;
 location /proxy { proxy_pass http://127.0.0.1:80/source; }
}
server { listen 80; server_name 127.0.0.1; location /source { return 200 '${FIXTURE}'; } }
"""
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        run(
            "openssl",
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-days",
            "1",
            "-subj",
            "/CN=localhost",
            "-keyout",
            d + "/key.pem",
            "-out",
            d + "/cert.pem",
            stderr=subprocess.DEVNULL,
        )
        for f in ["key.pem", "cert.pem"]:
            run("docker", "cp", d + "/" + f, cid + ":/tmp/" + f)
        source = Path(d, "templates")
        source.mkdir()
        (source / "fixture.conf.template").write_text(template)
        run("docker", "cp", str(source), cid + ":/etc/nginx/")


def exercise(name, image, protected, custom):
    project = "bci" + uuid4().hex[:12]
    definition = {
        "services": {
            name: dict(image=image, network_mode="none", **config(name, custom))
        }
    }
    if name in ("redis", "valkey"):
        definition["volumes"] = {"data": {}}
        definition["services"][name]["volumes"] = ["data:/data"]

    def compose(*args):
        return subprocess.check_output(
            ["docker", "compose", "-p", project, "-f", "-", *args],
            text=True,
            input=json.dumps(definition),
        ).strip()

    cid = None
    try:
        compose("create", "--pull", "never", "--no-build")
        cid = compose("ps", "-aq", name)
        fixtures(cid, name, custom)
        if name == "nginx" and custom:
            tls(cid)
        samples = []
        for scenario in ["custom" if custom else "default", "restart"]:
            started = time.time_ns()
            run("docker", "start", cid, stdout=subprocess.DEVNULL)
            samples.append(probe(cid, name, protected, scenario, started))
            sql(cid, name, custom, scenario)
            if name == "imagemagick":
                conversion(image, custom)
                run("docker", "kill", cid, stdout=subprocess.DEVNULL)
                continue
            run("docker", "stop", "-t", "30", cid, stdout=subprocess.DEVNULL)
            if out("docker", "wait", cid) != "0":
                raise ValueError("unclean exit")
        return samples
    except Exception:
        if cid and name not in ("postgresql", "mysql", "mariadb"):
            run("docker", "logs", "--tail", "16", cid)
        raise
    finally:
        compose("down", "-v")


def check(name, action):
    folder = Path("build", name)
    report = folder / "report.json"
    if action == "report":
        print(report.read_text())
        return
    report.unlink(missing_ok=True)
    record = json.loads((folder / "build.json").read_text())
    image = record["tag"]
    baseline_image = record.get("baseline", record["upstream"])
    original = inspect(baseline_image)
    if original["Id"] != record.get("baseline_id", original["Id"]):
        raise ValueError("baseline changed")
    orig = original["Config"]
    result = inspect(image)
    if result["Id"] != record["image"]:
        raise ValueError("tag changed")
    for key in [
        "User",
        "Entrypoint",
        "Cmd",
        "WorkingDir",
        "Volumes",
        "ExposedPorts",
        "StopSignal",
        "Healthcheck",
    ]:
        if orig.get(key) != result["Config"].get(key):
            raise ValueError("metadata differs: " + key)
    run(
        "docker",
        "run",
        "--network",
        "none",
        "--rm",
        "--entrypoint",
        "/bin/sh",
        image,
        "-ec",
        'test ! -e /opt/bincfi && test "$BINCFI_UNINSTRUMENTED" = deny && test -z "$(find /var/lib/bincfi -perm /022 -print)"',
    )
    missed = subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--entrypoint",
            "/lib64/ld-bincfi64.so.2",
            image,
            "/usr/bin/rpm" if name == "mysql" else "/usr/bin/true",
        ],
        capture_output=True,
        text=True,
    )
    if missed.returncode != 127 or "denied: not instrumented" not in missed.stderr:
        raise ValueError("deny check failed " + missed.stderr)
    for custom in [False, True]:
        case = "custom" if custom else "default"
        baseline = exercise(name, baseline_image, False, custom)
        protected = exercise(name, image, True, custom)
        if [s["users"] for s in baseline] != [s["users"] for s in protected]:
            raise ValueError("server users differ")
        record[case] = {"original": baseline, "protected": protected}
    report.write_text(json.dumps(record, indent=2) + "\n")
    print("PASS", name)
