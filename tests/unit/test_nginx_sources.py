# SPDX-License-Identifier: BSD-2-Clause
import unittest

from lib.nginx_sources import ROOT, inputs


class Sources(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(len((ROOT / "packages").read_text().splitlines()), 151)
        files = inputs()
        self.assertEqual(sum(p.suffix == ".dsc" for p in files), 115)
        self.assertEqual(len(files), 382)

    def test_release_integrity(self):
        import io
        import json
        import os
        from unittest.mock import patch

        from lib.build import catalog
        from lib.candidate import check_sources

        cfg = catalog()["images"]["nginx"]
        asset = {
            "name": "nginx-sources.tar",
            "digest": "sha256:" + cfg["source_sha256"],
            "state": "uploaded",
        }
        release = {"html_url": cfg["sources"], "draft": False, "assets": [asset]}

        def response():
            return io.BytesIO(json.dumps(release).encode())

        with (
            patch.dict(os.environ, {"GH_TOKEN": "test-token"}),
            patch(
                "lib.candidate.urlopen", side_effect=[response(), io.BytesIO(b"x")]
            ) as opened,
        ):
            check_sources("nginx")
            metadata, download = opened.call_args_list
            self.assertEqual(
                metadata.args[0].get_header("Authorization"), "Bearer test-token"
            )
            self.assertFalse(download.args[0].has_header("Authorization"))
            self.assertEqual(download.args[0].get_header("Range"), "bytes=0-0")
        for field, value in [
            ("digest", "sha256:other"),
            ("state", "starter"),
            ("name", "wrong.tar"),
        ]:
            release["assets"] = [{**asset, field: value}]
            with (
                patch("lib.candidate.urlopen", return_value=response()),
                self.assertRaises(ValueError),
            ):
                check_sources("nginx")
