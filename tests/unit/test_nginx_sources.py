# SPDX-License-Identifier: BSD-2-Clause
import unittest

from lib.nginx_sources import ROOT, inputs


class Sources(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(len((ROOT / "packages").read_text().splitlines()), 151)
        files = inputs()
        self.assertEqual(sum(p.suffix == ".dsc" for p in files), 115)
        self.assertEqual(len(files), 382)
