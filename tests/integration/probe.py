# SPDX-License-Identifier: BSD-2-Clause
"""External observer for temporary containers. Adapted from binCFI v0.5.0 cloud checks."""

import json
import os
import socket
import sys
import time
from pathlib import Path

sys.modules["probe"] = sys.modules[__name__]
name, program, port, protected, scenario, started = sys.argv[1:]
port = int(port)
store = "/var/lib/bincfi/"
loaders = {"/lib64/ld-bincfi64.so.2", "/usr/lib64/ld-bincfi64.so.2"}


def retry(op):
    for _ in range(1600):
        try:
            if value := op():
                return value
        except (ConnectionRefusedError, FileNotFoundError, ProcessLookupError):
            pass
        time.sleep(0.05)
    raise RuntimeError("timed out waiting for service")


def connect():
    return socket.create_connection(("127.0.0.1", port), timeout=4)


def ready():
    with connect():
        return True


def servers():
    result = {}
    for path in Path("/proc").glob("[0-9]*/comm"):
        try:
            comm = path.read_text().strip()
            assert "bincfid" not in comm
            cmd = path.with_name("cmdline").read_bytes().split(b"\0")[0].decode()
            if int(path.parent.name) != os.getpid() and comm != "tini" and cmd:
                result[int(path.parent.name)] = cmd
        except (FileNotFoundError, ProcessLookupError):
            pass
    return result


def inspect_processes():
    users = []
    modules = set()
    rss = 0
    processes = servers()
    assert processes
    for pid in processes:
        root = Path(f"/proc/{pid}")
        status = dict(
            line.split(":", 1) for line in (root / "status").read_text().splitlines()
        )
        if "VmRSS" not in status:
            raise ProcessLookupError(pid)
        users.append(int(status["Uid"].split()[1]))
        rss += int(status["VmRSS"].split()[0])
        files = {
            line.split()[-1]
            for line in (root / "maps").read_text().splitlines()
            if "x" in line.split()[1] and "/" in line
        }
        if protected == "yes":
            expected = [
                s.split(": ", 1)[1]
                for s in (root / "root/var/lib/bincfi/expected")
                .read_text()
                .splitlines()
            ]
            assert len(expected) == 2 and loaders & files and set(expected) <= files, (
                pid,
                files,
                expected,
            )
            assert all(f in loaders or f.startswith(store) for f in files), files
        else:
            assert (
                program in files
                and not loaders & files
                and not any(f.startswith(store) for f in files)
            ), files
            modules.update(files)
    # Apache adjusts worker counts with traffic. Check all mappings and compare UID sets.
    if name in ("apache", "wordpress", "postgresql"):
        users = set(users)
    return sorted(users), rss, sorted(modules)


def main(test, wait=ready):
    retry(wait)
    elapsed = (time.time_ns() - int(started)) // 1000000
    users, idle, modules = retry(inspect_processes)
    test()
    if name in ("redis", "valkey"):
        assert Path("/proc/1/root/data/dump.rdb").stat().st_uid == users[0] != 0
    rate = None
    if name in ("nginx", "memcached", "redis", "valkey"):
        request, answer = {
            "redis": (b"PING\r\n", b"+PONG"),
            "valkey": (b"PING\r\n", b"+PONG"),
            "memcached": (b"version\r\n", b"VERSION "),
            "nginx": (b"HEAD / HTTP/1.1\r\nHost: localhost\r\n\r\n", b"HTTP/1.1 200"),
        }[name]
        t = time.monotonic()
        for _ in range(30):
            with connect() as sock, sock.makefile("rb") as replies:
                sock.sendall(request)
                assert replies.readline().startswith(answer)
        rate = round(30 / (time.monotonic() - t))
    after, rss, paths = retry(inspect_processes)
    assert after == users, (users, after)
    print(
        json.dumps(
            {
                "users": users,
                "startup_ms": elapsed,
                "idle_rss_kib": idle,
                "post_rss_kib": rss,
                "requests_per_second": rate,
                "modules": sorted(set(modules + paths)),
            }
        )
    )
