"""Exercise the mock case detail using the shared CVAT validator."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "Node.js required")
class CvatFrontendIntegrationTests(unittest.TestCase):
    def test_detail_only_links_allowed_job_frames(self):
        script = r"""
const fs = require("fs"), vm = require("vm");
const helper = require(process.argv[1]);
const cases = fs.readFileSync(process.argv[2], "utf8");
const urls = JSON.parse(fs.readFileSync(0, "utf8"));
async function run(url, withHelper) {
  const window = {
    M14Api: {getCase: async () => ({
      id: 1, status: "pending", tags: [], cvat_url: url
    })}
  };
  if (withHelper) window.M14CvatLink = helper;
  vm.runInNewContext(cases, {window, URL, console});
  const container = {innerHTML: "", querySelector: () => null};
  await window.M14Cases.renderCaseDetail(container, 1, () => {});
  return container.innerHTML.includes('>Mở trên CVAT ↗</a>');
}
(async () => {
  const result = [];
  for (const url of urls) result.push(await run(url, true));
  result.push(await run(urls[0], false));
  process.stdout.write(JSON.stringify(result));
})().catch(e => { console.error(e); process.exit(1); });
"""
        urls = [
            "https://app.cvat.ai/tasks/12/jobs/42?frame=185",
            "https://evil.example/jobs/42?frame=1",
            "https://app.cvat.ai/jobs/42?frame=abc",
            "TBD_PENDING_T07_JOB_01_FRAME_001",
            "https://app.cvat.ai/jobs/42#frame=0",
        ]
        proc = subprocess.run(
            [NODE, "-e", script, str(ROOT / "src/frontend/js/cvat-link.js"),
             str(ROOT / "src/frontend/js/cases.js")],
            input=json.dumps(urls), capture_output=True, text=True,
            encoding="utf-8", check=True,
        )
        self.assertEqual([True, False, False, False, True, False],
                         json.loads(proc.stdout))

    def test_helper_loaded_before_cases(self):
        html = (ROOT / "src/frontend/index.html").read_text(encoding="utf-8")
        scripts = [urlsplit(src).path for src in re.findall(r'<script[^>]+src="([^"]+)"', html)]
        self.assertLess(scripts.index("js/cvat-link.js"), scripts.index("js/cases.js"))
