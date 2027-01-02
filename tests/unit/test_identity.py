# SPDX-License-Identifier: BSD-2-Clause
import unittest
from pathlib import Path
from unittest.mock import patch

from lib.build import catalog, selected
from lib.candidate import check_image_identity
from lib.identity import DISCLAIMER, INHERITED, PROVENANCE, TITLES, identity


class Identity(unittest.TestCase):
    def setUp(self):
        self.record = {
            "name": "mariadb",
            "application": "11.4.14",
            "revision": "abc",
            "image": "tested",
        }
        upstream = catalog()["images"]["mariadb"]["upstream"]
        self.labels = identity("mariadb", "11.4.14", upstream, "abc")
        self.labels.update(dict.fromkeys(PROVENANCE | INHERITED, "value"))

    def check(self, labels):
        with patch(
            "lib.candidate.inspect", return_value={"Config": {"Labels": labels}}
        ):
            check_image_identity(self.record)

    def test_rejects_upstream_identity(self):
        self.check(self.labels)
        for key, value in {
            "maintainer": "NGINX Docker Maintainers <docker-maint@nginx.com>",
            "org.opencontainers.image.vendor": "MariaDB Community",
            "org.opencontainers.image.base.name": "docker.io/library/ubuntu:noble",
        }.items():
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                self.check({**self.labels, key: value})
        del self.labels["org.opencontainers.image.authors"]
        with self.assertRaisesRegex(ValueError, "authors"):
            self.check(self.labels)

    def test_rejects_new_upstream_label(self):
        with self.assertRaisesRegex(ValueError, "com.example.vendor"):
            self.check({**self.labels, "com.example.vendor": "upstream"})

    def test_base_name(self):
        key = "org.opencontainers.image.base.name"
        for upstream, expected in {
            "nginx:1": "docker.io/library/nginx:1",
            "valkey/valkey:9": "docker.io/valkey/valkey:9",
        }.items():
            self.assertEqual(identity("nginx", "1", upstream, "abc")[key], expected)

    def test_every_image_says_it_is_unofficial(self):
        self.assertEqual(set(TITLES), set(catalog()["images"]))
        for name in selected("all"):
            for file in ("README.md", "distribution/notices/README.md"):
                with self.subTest(name=name, file=file):
                    text = Path("images", name, file).read_text()
                    self.assertIn(DISCLAIMER, " ".join(text.split()))


if __name__ == "__main__":
    unittest.main()
