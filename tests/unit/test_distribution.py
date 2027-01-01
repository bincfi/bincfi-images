# SPDX-License-Identifier: BSD-2-Clause
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import call, patch

from lib.build import catalog, selected
from lib.candidate import eligible, selection, sha
from lib.publish import REPO, gate, promote, set_alias, trusted, validate
from lib.restore_latest import verify_release


class Distribution(unittest.TestCase):
    def test_manual_workflows(self):
        for workflow in ("build", "publish", "restore-latest"):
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
            ("unknown", ""),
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

    @patch("lib.publish.set_alias")
    @patch("lib.publish.existing", return_value="tested")
    @patch("lib.publish.anonymous", return_value="registry/nginx@sha256:abc")
    @patch("lib.verify.exercise", side_effect=ValueError("failed smoke test"))
    def test_failed_retest_leaves_alias_alone(
        self, exercise, anonymous, existing, set_alias
    ):
        with self.assertRaisesRegex(ValueError, "smoke"):
            promote(
                "registry/nginx",
                {"name": "nginx", "application": "1", "bincfi": "2", "image": "tested"},
                "3",
            )
        set_alias.assert_not_called()

    @patch("lib.publish.run")
    @patch("lib.publish.existing", side_effect=["tested", None, None])
    @patch("lib.publish.anonymous", return_value="registry/nginx@sha256:abc")
    @patch("lib.verify.exercise")
    def test_publish_includes_latest(self, exercise, anonymous, existing, run):
        repo = "registry/nginx"
        record = {"name": "nginx", "application": "1", "bincfi": "2", "image": "tested"}
        result = promote(repo, record, "3")
        pinned = result["digest"]
        self.assertEqual(result["latest"], repo + ":latest")
        self.assertEqual(
            exercise.call_args_list,
            [call("nginx", pinned, True, c) for c in (False, True)],
        )
        self.assertEqual(
            run.call_args_list,
            [
                call(
                    "docker",
                    "buildx",
                    "imagetools",
                    "create",
                    "--prefer-index=false",
                    "--tag",
                    repo + tag,
                    pinned,
                )
                for tag in (":1", ":latest")
            ],
        )
        self.assertEqual(
            anonymous.call_args_list,
            [call(repo + tag, "tested") for tag in (":1-bincfi2-r3", ":1", ":latest")],
        )

    @patch("lib.publish.existing", return_value="tested")
    @patch("lib.publish.anonymous", side_effect=["pinned", "wrong"])
    @patch("lib.verify.exercise")
    def test_bad_version_digest_stops_before_latest(
        self, exercise, anonymous, existing
    ):
        with self.assertRaisesRegex(ValueError, "alias digest"):
            promote(
                "registry/nginx",
                {"name": "nginx", "application": "1", "bincfi": "2", "image": "tested"},
                "3",
            )
        self.assertEqual(
            existing.call_args_list,
            [call("registry/nginx:1-bincfi2-r3"), call("registry/nginx:1")],
        )

    @patch("lib.publish.run")
    @patch("lib.publish.anonymous", return_value="pinned")
    @patch("lib.publish.existing", return_value="other")
    @patch("lib.publish.inspect")
    def test_latest_guards(self, inspect, existing, anonymous, run):
        args = ("registry/nginx:latest", "tested", "pinned", "3")
        with self.assertRaisesRegex(ValueError, "replace"):
            set_alias(*args, missing_only=True)
        for source, number in [(REPO, "4"), (REPO, "3"), ("other", "1")]:
            inspect.return_value = {
                "Config": {
                    "Labels": {
                        "org.opencontainers.image.source": "https://github.com/"
                        + source,
                        "dev.bincfi.build": number,
                    }
                }
            }
            with self.assertRaisesRegex(ValueError, "backwards"):
                set_alias(*args)
        existing.return_value = "tested"
        set_alias(*args, missing_only=True)
        anonymous.assert_called_once_with(args[0], "tested")
        run.assert_not_called()

    @patch("lib.restore_latest.check_sources")
    @patch("lib.restore_latest.existing", return_value="tested")
    @patch("lib.restore_latest.inspect")
    @patch("lib.restore_latest.out")
    @patch("lib.restore_latest.anonymous", return_value="pinned")
    @patch("lib.restore_latest.retest")
    def test_restore_requires_matching_public_release(
        self, retest, anonymous, out, inspect, existing, sources
    ):
        cfg = catalog()
        item = cfg["images"]["redis"]
        version = cfg["defaults"]["bincfi_version"]
        repo = "ghcr.io/bincfi/redis"
        alias = repo + ":" + item["version"]
        inspect.return_value = {
            "Config": {
                "Labels": {
                    "org.opencontainers.image.source": "https://github.com/" + REPO,
                    "org.opencontainers.image.version": item["version"],
                    "org.opencontainers.image.base.digest": item["digest"],
                    "org.opencontainers.image.revision": "rev",
                    "dev.bincfi.build": "3",
                    "dev.bincfi.version": version,
                    "dev.bincfi.wheel": cfg["defaults"]["wheel_sha256"],
                }
            }
        }
        release = {
            "immutable": alias + "-bincfi" + version + "-r3",
            "alias": alias,
            "revision": "rev",
            "sources": item["sources"],
            "digest": "pinned",
            "build": "https://github.com/" + REPO + "/actions/runs/3",
        }
        for field in release:
            out.return_value = json.dumps({**release, field: "wrong"})
            with self.assertRaises(ValueError):
                verify_release("redis")
        retest.assert_not_called()
        out.return_value = json.dumps(release)
        self.assertEqual(
            verify_release("redis"), (repo + ":latest", "tested", "pinned", "3")
        )
        retest.assert_called_once_with("redis", "pinned")

    def test_reviewed_images(self):
        items = catalog()["images"]
        self.assertEqual(
            {k for k, v in items.items() if v["publish"]},
            set(
                (
                    "nginx redis valkey memcached haproxy apache postgresql mysql "
                    "mariadb wordpress node bind9 unbound squid imagemagick pyapp ssh"
                ).split()
            ),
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
