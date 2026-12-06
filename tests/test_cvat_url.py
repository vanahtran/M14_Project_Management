"""Tests for the backend CVAT URL validator used by T10/T12."""

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from backend.services.cvat_url import (  # noqa: E402
    CREDENTIALS_NOT_ALLOWED,
    EMPTY,
    HOST_NOT_ALLOWED,
    INVALID_FRAME,
    INVALID_PATH,
    MISSING_FRAME,
    NOT_A_URL,
    PLACEHOLDER,
    TOO_LONG,
    UNSUPPORTED_PROTOCOL,
    allowed_hosts_from_env,
    is_cvat_placeholder,
    is_valid_cvat_url,
    parse_cvat_url,
)

HELPER = ROOT / "src" / "frontend" / "js" / "cvat-link.js"
NODE = shutil.which("node")

NODE_RUNNER = r"""
const fs = require("fs");
const helper = require(process.argv[1]);
const payload = JSON.parse(fs.readFileSync(0, "utf8"));
const results = payload.urls.map((url) => helper.parseCvatUrl(url));
process.stdout.write(JSON.stringify(results));
"""


def node_parse(urls):
    process = subprocess.run(
        [NODE, "-e", NODE_RUNNER, str(HELPER)],
        input=json.dumps({"urls": urls}),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if process.returncode != 0:
        raise AssertionError(
            "Node helper failed:\nstdout: {}\nstderr: {}".format(
                process.stdout, process.stderr
            )
        )
    return json.loads(process.stdout)


class CvatUrlTests(unittest.TestCase):
    def test_valid_links(self):
        cases = [
            (
                "https://app.cvat.ai/tasks/12/jobs/42?frame=185",
                "12",
                "42",
                185,
            ),
            (
                "https://app.cvat.ai/jobs/7?frame=0&view=annotation",
                None,
                "7",
                0,
            ),
            (
                "https://app.cvat.ai/tasks/3/jobs/9/?frame=1200",
                "3",
                "9",
                1200,
            ),
            (
                "https://app.cvat.ai/tasks/12/jobs/42#frame=99",
                "12",
                "42",
                99,
            ),
        ]

        for url, task_id, job_id, frame in cases:
            with self.subTest(url=url):
                info = parse_cvat_url(url)
                self.assertTrue(info.ok, info)
                self.assertEqual(task_id, info.task_id)
                self.assertEqual(job_id, info.job_id)
                self.assertEqual(frame, info.frame)
                self.assertTrue(info.label)

    def test_custom_allowed_hosts(self):
        url = "https://cvat.example.org/tasks/1/jobs/2?frame=3"

        self.assertFalse(parse_cvat_url(url).ok)
        self.assertTrue(parse_cvat_url(url, ["cvat.example.org"]).ok)
        self.assertTrue(parse_cvat_url(url, "app.cvat.ai, cvat.example.org").ok)

    def test_invalid_and_unsafe_links(self):
        cases = [
            ("", EMPTY),
            ("   ", EMPTY),
            ("TBD_PENDING_T07_JOB_01_FRAME_001", PLACEHOLDER),
            ("PLACEHOLDER", PLACEHOLDER),
            ("not a url", NOT_A_URL),
            ("javascript:alert(1)", UNSUPPORTED_PROTOCOL),
            ("data:text/html,<b>x</b>", UNSUPPORTED_PROTOCOL),
            ("ftp://app.cvat.ai/tasks/1/jobs/2?frame=3", UNSUPPORTED_PROTOCOL),
            (
                "https://user:pass@app.cvat.ai/tasks/1/jobs/2?frame=3",
                CREDENTIALS_NOT_ALLOWED,
            ),
            ("https://evil.example/tasks/1/jobs/2?frame=3", HOST_NOT_ALLOWED),
            ("https://app.cvat.ai/tasks/1?frame=3", INVALID_PATH),
            ("https://app.cvat.ai/jobs/0?frame=3", INVALID_PATH),
            ("https://app.cvat.ai/jobs/2", MISSING_FRAME),
            ("https://app.cvat.ai/jobs/2?frame=", MISSING_FRAME),
            ("https://app.cvat.ai/jobs/2?frame=abc", INVALID_FRAME),
            ("https://app.cvat.ai/jobs/2?frame=-1", INVALID_FRAME),
            ("https://app.cvat.ai/jobs/2?frame=3.5", INVALID_FRAME),
            ("https://app.cvat.ai/jobs/2#frame=abc", INVALID_FRAME),
        ]

        for url, reason in cases:
            with self.subTest(url=url):
                info = parse_cvat_url(url)
                self.assertFalse(info.ok, info)
                self.assertEqual(reason, info.reason)
                self.assertTrue(info.message)
                self.assertEqual("", info.label)

    def test_url_longer_than_limit(self):
        url = "https://app.cvat.ai/jobs/2?frame=1&padding=" + ("a" * 2100)
        self.assertEqual(TOO_LONG, parse_cvat_url(url).reason)

    def test_frame_must_fit_javascript_safe_integer(self):
        url = "https://app.cvat.ai/jobs/2?frame=9007199254740992"
        self.assertEqual(INVALID_FRAME, parse_cvat_url(url).reason)

    def test_placeholder_detection(self):
        self.assertTrue(is_cvat_placeholder("TBD_PENDING_T07_JOB_01_FRAME_001"))
        self.assertTrue(is_cvat_placeholder("PLACEHOLDER"))
        self.assertFalse(is_cvat_placeholder("https://app.cvat.ai/jobs/7?frame=3"))
        self.assertFalse(is_cvat_placeholder(""))

    def test_allowed_hosts_from_env(self):
        default = allowed_hosts_from_env({})
        self.assertEqual(("app.cvat.ai",), default)

        custom = allowed_hosts_from_env(
            {"CVAT_ALLOWED_HOSTS": " app.cvat.ai , cvat.example.org "}
        )
        self.assertEqual(("app.cvat.ai", "cvat.example.org"), custom)

    def test_is_valid_helper(self):
        self.assertTrue(is_valid_cvat_url("https://app.cvat.ai/jobs/7?frame=3"))
        self.assertFalse(is_valid_cvat_url("https://evil.example/jobs/7?frame=3"))

    @unittest.skipUnless(NODE, "Node.js is required for JS/Python parity check")
    def test_python_and_javascript_rules_agree(self):
        urls = [
            "https://app.cvat.ai/tasks/12/jobs/42?frame=185",
            "https://app.cvat.ai/jobs/7?frame=0&view=annotation",
            "https://app.cvat.ai/tasks/3/jobs/9/?frame=1200",
            "https://app.cvat.ai/tasks/12/jobs/42#frame=99",
            "",
            "TBD_PENDING_T07_JOB_01_FRAME_001",
            "not a url",
            "javascript:alert(1)",
            "https://user:pass@app.cvat.ai/tasks/1/jobs/2?frame=3",
            "https://evil.example/tasks/1/jobs/2?frame=3",
            "https://app.cvat.ai/tasks/1?frame=3",
            "https://app.cvat.ai/jobs/2",
            "https://app.cvat.ai/jobs/2?frame=abc",
            "https://app.cvat.ai/jobs/2?frame=-1",
        ]

        js_results = node_parse(urls)

        for url, js in zip(urls, js_results):
            with self.subTest(url=url):
                py = parse_cvat_url(url)
                self.assertEqual(js["ok"], py.ok)
                self.assertEqual(js["reason"], py.reason)
                self.assertEqual(js["taskId"], py.task_id)
                self.assertEqual(js["jobId"], py.job_id)
                self.assertEqual(js["frame"], py.frame)
                self.assertEqual(js["label"], py.label)


if __name__ == "__main__":
    unittest.main()
