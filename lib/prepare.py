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
    prefix, marker, tail = script.decode().rpartition('\nexec "$@"')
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
    subprocess.run(["/bin/sh", "/opt/bincfi/prepare", program, *paths], check=True)
    os.environ["BINCFI_STORE"] = str(root)
    with (root / "expected").open("w") as out:
        for file in (program, "/lib/x86_64-linux-gnu/libc.so.6"):
            subprocess.run(
                ["/opt/bincfi/bin/bincfi", "store", "path", file],
                stdout=out,
                check=True,
            )
    subprocess.run(["chmod", "-R", "a+rX,a-w", root], check=True)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
