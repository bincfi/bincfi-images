# SPDX-License-Identifier: BSD-2-Clause
"""Keep the original NGINX source command available."""

import sys
from pathlib import Path

from lib.sources import bundle

if __name__ == "__main__":
    bundle("nginx", Path(sys.argv[1]), Path(sys.argv[2]))
