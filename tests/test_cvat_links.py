"""T07 - contract tests for the CVAT link helper.

The helper is browser JavaScript, so the tests run the real file with Node.js
instead of duplicating its rules in Python. Các URL trong test là URL tổng hợp
để kiểm tra validator; chúng không phải bằng chứng rằng một job/frame CVAT
thật đã mở đúng. Bằng chứng cho ba link thật nằm trong docs/CVAT_SETUP.md.
"""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "src" / "frontend" / "js" / "cvat-link.js"
NODE = shutil.which("node")

NODE_RUNNER = r"""
const fs = require("fs");
const helper = require(process.argv[1]);
const payload = JSON.parse(fs.readFileSync(0, "utf8"));
const fn = helper[payload.fn];
if (typeof fn !== "function") {
  process.stderr.write("Unknown helper function: " + payload.fn);
  process.exit(2);
}
const results = payload.cases.map((args) => fn(...args));
process.stdout.write(JSON.stringify(results));
"""


def run_helper(fn, cases):
    """Run one exported helper function over a list of argument lists."""
    if not NODE:
        raise unittest.SkipTest("Node.js is required to test cvat-link.js")

    process = subprocess.run(
        [NODE, "-e", NODE_RUNNER, str(HELPER)],
        input=json.dumps({"fn": fn, "cases": cases}),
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


@unittest.skipUnless(NODE, "Node.js is required to test cvat-link.js")
class CvatLinkTests(unittest.TestCase):
    def test_three_distinct_valid_positions(self):
        cases = [
            ["https://app.cvat.ai/tasks/12/jobs/42?frame=185", None],
            ["https://app.cvat.ai/jobs/7?frame=0&view=annotation", None],
            [
                "https://cvat.example.org/tasks/3/jobs/9/?frame=1200",
                {"allowedHosts": ["cvat.example.org"]},
            ],
        ]

        results = run_helper("parseCvatUrl", cases)

        self.assertTrue(results[0]["ok"], results[0])
        self.assertEqual("12", results[0]["taskId"])
        self.assertEqual("42", results[0]["jobId"])
        self.assertEqual(185, results[0]["frame"])
        self.assertIn("Task 12", results[0]["label"])

        self.assertTrue(results[1]["ok"], results[1])
        self.assertIsNone(results[1]["taskId"])
        self.assertEqual("7", results[1]["jobId"])
        self.assertEqual(0, results[1]["frame"])

        self.assertTrue(results[2]["ok"], results[2])
        self.assertEqual("9", results[2]["jobId"])
        self.assertEqual(1200, results[2]["frame"])

    def test_frame_can_come_from_hash_for_legacy_links(self):
        result = run_helper(
            "parseCvatUrl",
            [["https://app.cvat.ai/tasks/12/jobs/42#frame=99", None]],
        )[0]

        self.assertTrue(result["ok"], result)
        self.assertEqual(99, result["frame"])

    def test_frontend_mock_urls_from_hoa_branch_are_supported(self):
        urls = [
            "https://app.cvat.ai/tasks/12/jobs/42?frame=185",
            "https://app.cvat.ai/tasks/12/jobs/45?frame=92",
            "https://app.cvat.ai/tasks/14/jobs/41?frame=304",
        ]

        results = run_helper("parseCvatUrl", [[url, None] for url in urls])

        self.assertEqual([True, True, True], [result["ok"] for result in results])

    def test_placeholder_detection_matches_seed_format(self):
        results = run_helper(
            "isCvatPlaceholder",
            [
                ["TBD_PENDING_T07_JOB_01_FRAME_001", None],
                ["PLACEHOLDER", None],
                ["https://app.cvat.ai/jobs/7?frame=3", None],
                ["", None],
            ],
        )

        self.assertEqual([True, True, False, False], results)

    def test_rejects_invalid_and_unsafe_links(self):
        cases = [
            ["", None, "EMPTY"],
            ["   ", None, "EMPTY"],
            ["TBD_PENDING_T07_JOB_01_FRAME_001", None, "PLACEHOLDER"],
            ["PLACEHOLDER", None, "PLACEHOLDER"],
            ["not a url", None, "NOT_A_URL"],
            ["javascript:alert(1)", None, "UNSUPPORTED_PROTOCOL"],
            ["data:text/html,<b>x</b>", None, "UNSUPPORTED_PROTOCOL"],
            ["ftp://app.cvat.ai/tasks/1/jobs/2?frame=3", None, "UNSUPPORTED_PROTOCOL"],
            [
                "https://user:pass@app.cvat.ai/tasks/1/jobs/2?frame=3",
                None,
                "CREDENTIALS_NOT_ALLOWED",
            ],
            ["https://evil.example/tasks/1/jobs/2?frame=3", None, "HOST_NOT_ALLOWED"],
            ["https://app.cvat.ai/tasks/1?frame=3", None, "INVALID_PATH"],
            ["https://app.cvat.ai/jobs/0?frame=3", None, "INVALID_PATH"],
            ["https://app.cvat.ai/jobs/2", None, "MISSING_FRAME"],
            ["https://app.cvat.ai/jobs/2?frame=", None, "MISSING_FRAME"],
            ["https://app.cvat.ai/jobs/2?frame=abc", None, "INVALID_FRAME"],
            ["https://app.cvat.ai/jobs/2?frame=-1", None, "INVALID_FRAME"],
            ["https://app.cvat.ai/jobs/2?frame=3.5", None, "INVALID_FRAME"],
            ["https://app.cvat.ai/jobs/2#frame=abc", None, "INVALID_FRAME"],
        ]

        results = run_helper("parseCvatUrl", [[url, options] for url, options, _ in cases])

        for result, (_, _, expected_reason) in zip(results, cases):
            self.assertFalse(result["ok"], result)
            self.assertEqual(expected_reason, result["reason"], result)
            self.assertTrue(result["message"])

    def test_rejects_url_longer_than_limit(self):
        long_url = "https://app.cvat.ai/jobs/2?frame=1&padding=" + ("a" * 2100)
        result = run_helper("parseCvatUrl", [[long_url, None]])[0]

        self.assertFalse(result["ok"], result)
        self.assertEqual("TOO_LONG", result["reason"])

    def test_allowed_hosts_are_configurable(self):
        cases = [
            ["https://cvat.example.org/tasks/1/jobs/2?frame=3", None],
            [
                "https://cvat.example.org/tasks/1/jobs/2?frame=3",
                {"allowedHosts": ["cvat.example.org"]},
            ],
            [
                "https://cvat.example.org/tasks/1/jobs/2?frame=3",
                {"allowedHosts": "app.cvat.ai, cvat.example.org"},
            ],
        ]

        results = run_helper("isValidCvatUrl", cases)

        self.assertEqual([False, True, True], results)

    def test_frame_and_job_helpers_return_null_for_invalid_links(self):
        cases = [
            ["https://app.cvat.ai/tasks/12/jobs/42?frame=185", None],
            ["https://app.cvat.ai/jobs/7", None],
            ["https://evil.example/jobs/7?frame=1", None],
        ]

        frames = run_helper("getCvatFrame", cases)
        jobs = run_helper("getCvatJobId", cases)

        self.assertEqual([185, None, None], frames)
        self.assertEqual(["42", None, None], jobs)

    def test_label_is_empty_for_invalid_links(self):
        results = run_helper(
            "formatCvatLabel",
            [
                ["https://app.cvat.ai/jobs/7?frame=3", None],
                ["https://app.cvat.ai/jobs/7", None],
            ],
        )

        self.assertEqual("Job 7 · Frame 3", results[0])
        self.assertEqual("", results[1])

    def test_helper_does_not_call_network(self):
        source = HELPER.read_text(encoding="utf-8")

        for token in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket"):
            self.assertNotIn(token, source)

    def test_seed_placeholders_are_rejected(self):
        seed_path = ROOT / "data" / "cases" / "seed_cases.json"
        seed = json.loads(seed_path.read_text(encoding="utf-8"))
        placeholders = [
            case["cvat_link"]
            for case in seed["cases"]
            if str(case.get("cvat_link", "")).startswith("TBD_PENDING_T07")
        ]

        self.assertTrue(placeholders, "seed phải còn placeholder T07 để test")
        results = run_helper("parseCvatUrl", [[url, None] for url in placeholders])

        for url, result in zip(placeholders, results):
            self.assertFalse(result["ok"], result)
            self.assertEqual("PLACEHOLDER", result["reason"], result)
            self.assertEqual("", result["label"], result)


if __name__ == "__main__":
    unittest.main()
