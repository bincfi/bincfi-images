# SPDX-License-Identifier: BSD-2-Clause
import hashlib
import unittest
from pathlib import Path

from lib.build import catalog, selected
from lib.prepare import adapt


class Catalog(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(catalog()["images"]), 17)
        self.assertEqual(
            set(selected("all")), {"nginx", "redis", "valkey", "memcached"}
        )
        with self.assertRaises(ValueError):
            selected("apache")

    def test_handoff(self):
        original = b'#!/bin/sh\ninit\nexec "$@" $VALKEY_EXTRA_FLAGS\n'
        path = Path("/usr/local/bin/valkey-server")
        result = adapt(original, path, hashlib.sha256(original).hexdigest())
        self.assertIn("init\ncase", result)
        self.assertIn('valkey-server "$@" $VALKEY_EXTRA_FLAGS', result)
        with self.assertRaises(ValueError):
            adapt(original, path, "wrong")

    def test_recipes(self):
        for name in selected("all"):
            cfg = catalog()["images"][name]
            folder = Path("images", name)
            self.assertIn(cfg["upstream"], (folder / "compose.yaml").read_text())
            recipe = (folder / "Dockerfile").read_text()
            self.assertIn(cfg["program"] + " " + cfg["entry"], recipe)
            runtime = recipe.split("\nFROM base\n")[1]
            self.assertIn("BINCFI_UNINSTRUMENTED=deny", runtime)
            self.assertNotIn("/opt/bincfi", runtime)
            self.assertNotRegex(runtime, r"(?m)^(CMD|USER|ENTRYPOINT|RUN) ")
            for path in ("test.py", "README.md", "prewarm.txt"):
                self.assertTrue((folder / path).is_file())

    def test_local_links(self):
        import re

        for file in Path(".").rglob("*.md"):
            if any(part.startswith(".") or part == "build" for part in file.parts):
                continue
            for link in re.findall(r"\]\(([^)]+)\)", file.read_text()):
                if not link.startswith(("https://", "http://", "#")):
                    self.assertTrue((file.parent / link.split("#")[0]).exists(), link)
