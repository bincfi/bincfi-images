# SPDX-License-Identifier: BSD-2-Clause
import time

from probe import main, ready


def wait():
    ready()
    # PostgreSQL forks a temporary backend for each readiness connection.
    time.sleep(0.3)
    return True


main(wait, wait)
