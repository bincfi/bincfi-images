# SPDX-License-Identifier: BSD-2-Clause
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lib.build import catalog, selected
from lib.candidate import eligible, selection, sha
from lib.publish import REPO, gate, promote, trusted, validate


class Distribution(unittest.TestCase):
    def test_manual_workflows(self):
        for workflow in ("build", "publish"):
            text = Path(".github/workflows", workflow + ".yml").read_text()
            self.assertEqual(
                text.split("\non:\n")[1].split("\npermissions:")[0].splitlines()[0],
                "  workflow_dispatch:",
            )
            self.assertNotRegex(
                text, r"(?m)^  (push|schedule|pull_request|release|workflow_run):"
            )
        self.assertIn("environment: ghcr", text)
        self.assertNotIn("docker build", text)

    def test_selection(self):
        self.assertEqual(selection("redis, nginx", ""), ["redis", "nginx"])
        self.assertEqual(selection("all", ""), selected("all"))
        for names, tag in [
            ("all", "test"),
            ("redis,redis", ""),
            ("apache", ""),
            ("nginx,", ""),
            ("", ""),
        ]:
            with self.assertRaises(ValueError):
                selection(names, tag)

    def test_provenance(self):
        run = {
            "conclusion": "success",
            "event": "workflow_dispatch",
            "head_branch": "main",
            "head_sha": "abc",
            "path": ".github/workflows/build.yml",
            "head_repository": {"full_name": REPO},
        }
        self.assertTrue(trusted(run, "abc"))
        for key, value in dict(
            conclusion="failure",
            event="push",
            head_branch="not-main",
            head_sha="def",
            path="other",
            head_repository={"full_name": "fork"},
        ).items():
            self.assertFalse(trusted({**run, key: value}, "abc"))

    @patch("lib.publish.api")
    def test_review_gate(self, api):
        with patch(
            "lib.publish.catalog",
            return_value={"images": {"nginx": {"publish": False}}},
        ):
            with self.assertRaisesRegex(ValueError, "not approved"):
                gate("nginx", "7", "abc")
            api.assert_not_called()
        with (
            patch(
                "lib.publish.catalog",
                return_value={"images": {"nginx": {"publish": True}}},
            ),
            patch("lib.publish.trusted", return_value=True),
        ):
            for expired, reviewers in [(True, True), (False, False), (False, True)]:
                api.side_effect = [
                    {"sha": "abc"},
                    {"run_attempt": 1},
                    {
                        "artifacts": [
                            {"name": kind + "-nginx-1", "expired": expired}
                            for kind in ("candidate", "evidence")
                        ]
                    },
                    {
                        "protection_rules": [
                            {
                                "type": "required_reviewers",
                                "reviewers": [{}] if reviewers else [],
                            }
                        ]
                    },
                ]
                if expired or not reviewers:
                    with self.assertRaises(ValueError):
                        gate("nginx", "7", "abc")
                else:
                    self.assertEqual(gate("nginx", "7", "abc"), "1")

    def test_eligibility(self):
        cfg = catalog()
        item = cfg["images"]["nginx"]
        item["publish"] = True
        record = {
            "name": "nginx",
            "application": item["version"],
            "wheel": cfg["defaults"]["wheel_sha256"],
            "upstream": "nginx@" + item["digest"],
            "bincfi": cfg["defaults"]["bincfi_version"],
            "override": None,
        }
        with patch("lib.candidate.catalog", return_value=cfg):
            self.assertTrue(eligible(record))
            for key in ("application", "bincfi", "upstream", "override", "wheel"):
                self.assertFalse(eligible({**record, key: "different"}))

    @patch("lib.publish.eligible", return_value=True)
    def test_changed_bytes(self, _):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            samples = {"original": [{}, {}], "protected": [{}, {}]}
            report = {
                "name": "nginx",
                "revision": "abc",
                "default": samples,
                "custom": samples,
            }
            (root / "report.json").write_text(json.dumps(report))
            (root / "image.spdx.json").write_text("{}")
            (root / "image.tar").write_bytes(b"candidate")
            sums = {f.name: sha(f) for f in root.iterdir()}
            (root / "checksums.json").write_text(json.dumps(sums))
            self.assertEqual(validate(root, "nginx", "abc"), report)
            with self.assertRaisesRegex(ValueError, "commit"):
                validate(root, "nginx", "stale")
            (root / "image.tar").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "checksum"):
                validate(root, "nginx", "abc")

    @patch("lib.publish.push")
    @patch("lib.publish.existing", return_value="different")
    def test_no_overwrite(self, _, push):
        with self.assertRaisesRegex(ValueError, "replace"):
            promote(
                "registry/nginx",
                {"application": "1", "bincfi": "2", "image": "tested"},
                "3",
            )
        push.assert_not_called()

    @patch("lib.publish.push")
    @patch("lib.publish.existing", return_value="tested")
    @patch("lib.publish.anonymous", return_value="registry/nginx@sha256:abc")
    @patch("lib.verify.exercise", side_effect=ValueError("failed smoke test"))
    def test_failed_retest_leaves_alias_alone(
        self, exercise, anonymous, existing, push
    ):
        with self.assertRaisesRegex(ValueError, "smoke"):
            promote(
                "registry/nginx",
                {"name": "nginx", "application": "1", "bincfi": "2", "image": "tested"},
                "3",
            )
        push.assert_not_called()

    def test_reviewed_images(self):
        items = catalog()["images"]
        self.assertEqual(
            {k for k, v in items.items() if v["publish"]},
            {"nginx", "valkey", "memcached", "redis"},
        )
        for service in selected("all"):
            item = items[service]
            record = {
                "name": service,
                "application": item["version"],
                "wheel": catalog()["defaults"]["wheel_sha256"],
                "upstream": item["upstream"].split(":")[0] + "@" + item["digest"],
                "bincfi": catalog()["defaults"]["bincfi_version"],
                "override": None,
            }
            self.assertEqual(eligible(record), item["publish"])
            self.assertFalse(eligible({**record, "override": "test-tag"}))
            if item["publish"]:
                notices = Path(
                    "images", service, "distribution", "notices", "README.md"
                )
                self.assertIn(item["sources"], notices.read_text())

    def test_redis_74_is_test_only(self):
        data = catalog()
        redis = data["images"]["redis"]
        self.assertEqual(redis["test_tag"], "7.4.12-bookworm")
        self.assertNotEqual(redis["test_digest"], redis["digest"])
        self.assertEqual(redis["version"], "7.2.17")
        redis["publish"] = True
        record = {
            "name": "redis",
            "application": "7.4.12",
            "upstream": "redis@" + redis["test_digest"],
            "wheel": data["defaults"]["wheel_sha256"],
            "bincfi": data["defaults"]["bincfi_version"],
            "override": redis["test_tag"],
        }
        with patch("lib.candidate.catalog", return_value=data):
            self.assertFalse(eligible(record))
            self.assertFalse(eligible({**record, "override": None}))
