"""Exercise the actual dashboard JS with deterministically reordered responses."""

import json
import shutil
import subprocess

import pytest
from conftest import ROOT

NODE = shutil.which("node")


@pytest.mark.skipif(NODE is None, reason="Node.js required for dashboard JS")
@pytest.mark.parametrize("old_outcome", ["success", "error"])
@pytest.mark.parametrize("latest_outcome", ["success", "error"])
def test_dashboard_only_latest_request_can_render(old_outcome, latest_outcome):
    script = r"""
const fs = require("fs"), vm = require("vm");
const pending = [], handlers = {};
const nodes = {
  "metrics-result": {innerHTML: ""},
  "metrics-filter-form": {addEventListener: (event, fn) => {handlers[event] = fn;}},
  "m-project-id": {value: "1"}, "m-data-kind": {value: "operational"},
  "m-protocol": {value: ""}, "m-from": {value: "2026-12-01T00:00:00Z"},
  "m-to": {value: "2027-01-01T00:00:00Z"}
};
const window = {};
const context = {window, document: {getElementById: id => nodes[id]}, URLSearchParams,
  fetch: url => new Promise(resolve => pending.push({url, resolve}))};
vm.runInNewContext(fs.readFileSync(process.argv[1], "utf8"), context);
function data(kind, count) {
 return {data_kind: kind, from: "2026-12-01T00:00:00Z", to: "2027-01-01T00:00:00Z",
  generated_at: "2026-12-10T00:00:00Z", operational: {case_count: count, pending_count: 0,
  first_decision_count: 0, usable_count: 0, mean_decision_seconds: null, mean_answer_seconds: null},
  evaluation: null, reuse: {event_count: 0, distinct_source_case_count: 0, distinct_target_task_count: 0}};
}
function settle(index, outcome, kind, message) {
  pending[index].resolve(outcome === "success"
    ? {ok: true, json: async () => data(kind, index ? 30 : 1)}
    : {ok: false, status: 503, json: async () => ({error: {message}})});
}
const flush = () => new Promise(resolve => setImmediate(resolve));
(async () => {
 const initial = window.M14Dashboard.renderDashboard({innerHTML: ""});
 nodes["m-data-kind"].value = "demo";
 handlers.submit({preventDefault() {}});
 settle(1, process.argv[3], "demo", "latest failure");
 await flush();
 const afterLatest = nodes["metrics-result"].innerHTML;
 settle(0, process.argv[2], "operational", "stale failure");
 await initial;
 process.stdout.write(JSON.stringify({afterLatest, finalHtml: nodes["metrics-result"].innerHTML,
   selected: nodes["m-data-kind"].value, urls: pending.map(request => request.url)}));
})().catch(e => {console.error(e); process.exit(1);});
"""
    result = subprocess.run(
        [
            NODE,
            "-e",
            script,
            str(ROOT / "src/frontend/js/dashboard.js"),
            old_outcome,
            latest_outcome,
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=15,
    )
    observed = json.loads(result.stdout)
    assert observed["selected"] == "demo"
    assert "data_kind=operational" in observed["urls"][0]
    assert "data_kind=demo" in observed["urls"][1]
    expected = (
        "<strong>demo</strong>" if latest_outcome == "success" else "latest failure"
    )
    assert expected in observed["afterLatest"]
    assert observed["finalHtml"] == observed["afterLatest"]
    assert "stale failure" not in observed["finalHtml"]
