# SPDX-License-Identifier: BSD-2-Clause
import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lib.build import catalog, selected
from lib.prepare import adapt
from lib.profiles import options, sql
from lib.publish import main, public_pull
from lib.sources import inputs, rpm_sources


class CloudTests(unittest.TestCase):
    @patch("lib.publish.time.sleep")
    @patch("lib.publish.subprocess.run")
    @patch("builtins.print")
    def test_first_pull_waits_for_public_visibility_only(self, log, run, sleep):
        ref = "ghcr.io/bincfi/ssh:example"
        blocked = subprocess.CompletedProcess([], 1, stderr="unauthorized")
        ok = subprocess.CompletedProcess([], 0, stdout="digest")
        run.side_effect = [blocked, ok]
        self.assertEqual(public_pull("empty", ref), "digest")
        self.assertEqual(
            run.call_args.args[0], ["docker", "--config", "empty", "pull", ref]
        )
        sleep.assert_called_once_with(15)
        run.side_effect = [subprocess.CompletedProcess([], 1, stderr="bad manifest")]
        with self.assertRaisesRegex(RuntimeError, "bad manifest"):
            public_pull("empty", ref)
        run.side_effect = [blocked] * 41
        with self.assertRaisesRegex(RuntimeError, "unauthorized"):
            public_pull("empty", ref)
        self.assertEqual(sleep.call_count, 41)

    def test_sources(self):
        for name in selected("all"):
            with self.subTest(name=name):
                files = inputs(name)
                self.assertIn(Path("binCFI.tar.gz"), files)
                for digest, url in files.values():
                    self.assertRegex(digest, r"^[a-f0-9]{64}$")
                    self.assertTrue(url.startswith("https://"))
                if name == "mysql":
                    self.assertTrue(
                        any(
                            p.name.startswith("mysql-community-minimal-") for p in files
                        )
                    )
                else:
                    self.assertTrue(any(p.suffix == ".dsc" for p in files))

    def test_missing_rpm(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "packages").write_text("example 1 example-1.src.rpm\n")
            (root / "sources.tsv").write_text("")
            with self.assertRaises(ValueError):
                rpm_sources(root)

    def test_final_exec(self):
        for binary in ("httpd", "apache2", "mysqld", "mariadbd", "postgres"):
            launch = (
                f'exec {binary} -DFOREGROUND "$@"\n'
                if binary in ("httpd", "apache2")
                else '_main() {\n\tinit\n\texec "$@"\n}\n_main "$@"\n'
            )
            script = ("#!/bin/sh\n" + launch).encode()
            path = Path("/bin", binary)
            result = adapt(script, path, hashlib.sha256(script).hexdigest())
            self.assertEqual(result.count("/lib64/ld-bincfi64.so.2"), 1)
            self.assertIn(' "$@"', result)
            if "init" in launch:
                self.assertLess(result.index("init"), result.index("ld-bincfi"))
            bad = b"#!/bin/sh\nexec /other\n"
            with self.assertRaises(ValueError):
                adapt(bad, path, hashlib.sha256(bad).hexdigest())

    def test_reference_images(self):
        for name, cfg in catalog()["images"].items():
            if not cfg.get("reference"):
                continue
            base = Path("images", name, "base")
            self.assertEqual(
                hashlib.sha256((base / "entry").read_bytes()).hexdigest(),
                cfg["entry_sha256"],
            )
            self.assertIn(
                name.upper() + "_VERSION=" + cfg["version"],
                (base / "Dockerfile").read_text(),
            )

    @patch("lib.profiles.out", return_value="42\n64")
    def test_database_profiles(self, out):
        for name in ("mysql", "postgresql", "mariadb"):
            self.assertIn("64", " ".join(options(name, True)["command"]))
            sql("cid", name, True, "custom")
            self.assertIn("CREATE TABLE", out.call_args.args[-1])
            sql("cid", name, True, "restart")
            self.assertNotIn("CREATE TABLE", out.call_args.args[-1])

    @patch("lib.publish.out", return_value="sha")
    @patch("lib.publish.check_sources")
    @patch("lib.publish.gate", return_value="1")
    def test_batch_gate(self, gate, check_sources, out):
        with tempfile.TemporaryDirectory() as tmp:
            result = Path(tmp, "outputs")
            summary = Path(tmp, "summary")
            env = {
                "SERVICE": "nginx,redis",
                "BUILD_RUN": "12",
                "GITHUB_OUTPUT": str(result),
                "GITHUB_STEP_SUMMARY": str(summary),
            }
            with patch.dict("os.environ", env), patch("sys.argv", ["publish", "gate"]):
                main()
                self.assertIn("/container/redis/settings", summary.read_text())
                self.assertNotIn("/container/mysql/settings", summary.read_text())
                self.assertEqual(gate.call_count, 2)
                self.assertEqual(check_sources.call_count, 2)
                self.assertEqual(
                    json.loads(result.read_text().split("services=")[1]),
                    ["nginx", "redis"],
                )
                gate.side_effect = ["1", "2"]
                with self.assertRaisesRegex(ValueError, "attempt"):
                    main()
