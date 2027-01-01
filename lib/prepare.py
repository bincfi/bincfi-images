# SPDX-License-Identifier: BSD-2-Clause
"""Runs inside the temporary stage. Preserve upstream initialization and final argv."""

import hashlib
import os
import subprocess
import sys
from pathlib import Path


def adapt(script, program, expected):
    if hashlib.sha256(script).hexdigest() != expected:
        raise ValueError("upstream entrypoint changed; review its final handoff")
    text = script.decode()
    if program.name in ("httpd", "apache2"):
        marker = f'exec {program.name} -DFOREGROUND "$@"'
        if not text.rstrip().endswith("\n" + marker):
            raise ValueError("unexpected foreground launcher")
        return text.rstrip().removesuffix(marker) + (
            f'exec /lib64/ld-bincfi64.so.2 --argv0 {program.name} {program} -DFOREGROUND "$@"\n'
        )
    # Database launchers initialize the data directory and drop privileges
    # before the final exec inside _main. Preserve their sourceable functions.
    if program.name in ("mysqld", "mariadbd", "postgres"):
        marker = '\n\texec "$@"\n}'
        if text.count(marker) != 1:
            raise ValueError("unexpected database launcher")
        return text.replace(
            marker,
            f"""
    case "$1" in
        {program.name}|{program})
            original=$1
            shift
            exec /lib64/ld-bincfi64.so.2 --argv0 "$original" {program} "$@"
            ;;
    esac"""
            + marker,
        )
    prefix, marker, tail = text.rpartition('\nexec "$@"')
    if not marker or tail.rstrip() not in ("", " $VALKEY_EXTRA_FLAGS"):
        raise ValueError("unexpected entrypoint")
    return (
        prefix
        + f'''
case "$1" in
    {program.name}|{program})
        original=$1
        shift
        exec /lib64/ld-bincfi64.so.2 --argv0 "$original" {program} "$@"{tail.rstrip()}
        ;;
esac'''
        + marker
        + tail
    )


def prepare(program, script, expected):
    target = Path("/tmp/protected-entry")
    target.write_text(adapt(script.read_bytes(), program, expected))
    target.chmod(0o755)
    paths = [
        line.strip()
        for line in Path("/tmp/prewarm.txt").read_text().splitlines()
        if line.strip() and not line.startswith("#")
    ]
    root = Path("/var/lib/bincfi")
    if root.exists():
        raise ValueError("upstream already uses the binCFI store path")
    if program == Path("/usr/local/bin/node"):
        # Enable V8 before rewriting so the stored checksum covers the opt-in.
        subprocess.run(
            [
                "/opt/bincfi/bin/bincfi",
                "jit",
                "--store",
                str(root),
                "enable",
                str(program),
                "v8",
            ],
            check=True,
        )
    subprocess.run(["/bin/sh", "/opt/bincfi/prepare", program, *paths], check=True)
    os.environ["BINCFI_STORE"] = str(root)
    with (root / "expected").open("w") as out:
        libc = Path("/lib/x86_64-linux-gnu/libc.so.6")
        for file in (program, libc if libc.exists() else "/lib64/libc.so.6"):
            subprocess.run(
                ["/opt/bincfi/bin/bincfi", "store", "path", file],
                stdout=out,
                check=True,
            )
    subprocess.run(["chmod", "-R", "a+rX,a-w", root], check=True)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
