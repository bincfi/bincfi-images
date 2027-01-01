# SPDX-License-Identifier: BSD-2-Clause
from pathlib import Path

from probe import main, program, servers


def waiting():
    return 1 in servers() and any(
        name in Path("/proc/1/maps").read_text()
        for name in (program, "/var/lib/bincfi/")
    )


main(waiting, waiting)
