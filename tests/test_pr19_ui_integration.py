"""Render the merged frontend against DTOs from real auth/review/release routes."""

import json
import shutil
import subprocess

import pytest
from conftest import ROOT
from fastapi.testclient import TestClient
from test_cases import create
from test_t10_t18_integration import REVIEW_BODY, build_app, login, new_draft, publish


@pytest.fixture
def published_ui_data(settings):
    app, _ = build_app(
        settings, (("annotator", "annotator"), ("reviewer", "reviewer"))
    )
    try:
        with TestClient(app) as annotator, TestClient(app) as reviewer:
            login(annotator, "annotator")
            login(reviewer, "reviewer")
            response = create(annotator)
            assert response.status_code == 201
            case = response.json()
            response = reviewer.post(
                f"/api/cases/{case['id']}/reviews", json=REVIEW_BODY
            )
            assert response.status_code == 201
            revision = response.json()["decision_revision"]
            draft = new_draft(reviewer, revision["id"])
            assert publish(reviewer, draft).status_code == 200
            # Keep v1 frozen while a different decision is published as v1.1.
            response = reviewer.post(
                f"/api/cases/{case['id']}/reviews",
                json={
                    **REVIEW_BODY,
                    "expected_version": 2,
                    "decision_text": "Quyết định mới chỉ thuộc v1.1",
                    "reason": "Cập nhật sau khi phát hành v1",
                    "supersedes_revision_id": revision["id"],
                    "change_reason": "Đổi quyết định",
                },
            )
            assert response.status_code == 201, response.text
            updated = response.json()["decision_revision"]
            draft_two = new_draft(
                reviewer, updated["id"], version="v1.1", previous=draft["id"]
            )
            assert publish(reviewer, draft_two).status_code == 200
            yield {
                "case": reviewer.get(f"/api/cases/{case['id']}").json(),
                "history": annotator.get(f"/api/cases/{case['id']}/history").json(),
                "release": annotator.get(
                    f"/api/guideline-releases/{draft['id']}"
                ).json(),
            }
    finally:
        app.state.engine.dispose()


def run_node(script, payload):
    if shutil.which("node") is None:
        pytest.skip("Node.js required for frontend execution")
    result = subprocess.run(
        [shutil.which("node"), "-e", script],
        input=json.dumps(payload),
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=True,
        timeout=15,
    )
    return json.loads(result.stdout)


def test_history_and_guideline_render_real_nested_dtos(published_ui_data):
    observed = run_node(
        r"""
const fs = require('fs'), vm = require('vm');
const p = JSON.parse(fs.readFileSync(0, 'utf8'));
const window = {M14Api: {
  listCases: async () => ({items: [{...p.case, display_id: p.case.case_code}]}),
  getCaseHistory: async () => p.history,
  listReleases: async () => ({items: [p.release]}),
  getReleaseSnapshot: async () => p.release,
  getExportUrl: (id, format) => `/api/guideline-releases/${id}/export?format=${format}`,
}};
for (const name of ['history', 'guidelines']) {
  vm.runInNewContext(fs.readFileSync(`src/frontend/js/${name}.js`, 'utf8'), {window});
}
const container = () => ({
  innerHTML: '', querySelector: () => null, querySelectorAll: () => [],
});
(async () => {
  const h = container(), g = container();
  await window.M14History.renderHistory(h, String(p.case.id));
  await window.M14Guidelines.renderGuidelines(g, p.release.id);
  process.stdout.write(JSON.stringify({history: h.innerHTML, guideline: g.innerHTML}));
})().catch(e => {console.error(e); process.exit(1);});
""",
        published_ui_data,
    )
    history, guideline = observed["history"], observed["guideline"]
    assert "approve" in history
    assert "Reviewer" in history
    assert REVIEW_BODY["decision_text"] in history
    assert REVIEW_BODY["reason"] in history
    assert "Revision #2" in history and "Thay thế revision ID" in history
    assert "Invalid Date" not in history
    assert published_ui_data["case"]["title"] in guideline
    assert REVIEW_BODY["decision_text"] in guideline
    assert REVIEW_BODY["reason"] in guideline
    assert "Rev #1" in guideline
    assert "Quyết định mới chỉ thuộc v1.1" not in guideline
    assert "format=markdown" in guideline and "format=pdf" in guideline


def test_history_renders_request_info_without_revision():
    observed = run_node(
        r"""
const fs = require('fs'), vm = require('vm');
const window = {M14Api: {
  listCases: async () => ({items: [{id: 1, display_id: 'CASE-1', title: 'Case'}]}),
  getCaseHistory: async () => ({items: [{review: {
    action: 'request_info', reason: 'Cần ảnh bổ sung',
    actor: {display_name: 'Người kiểm'}, created_at: '2026-12-10T09:00:00Z',
  }, decision_revision: null}]}),
}};
vm.runInNewContext(fs.readFileSync('src/frontend/js/history.js', 'utf8'), {window});
const c = {innerHTML: '', querySelector: () => null};
window.M14History.renderHistory(c, 1).then(() => process.stdout.write(JSON.stringify(c.innerHTML)));
""",
        {},
    )
    assert "request_info" in observed
    assert "Cần ảnh bổ sung" in observed
    assert "Người kiểm" in observed
    assert "Revision #" not in observed


def test_merged_filters_use_backend_values_and_visible_labels():
    observed = run_node(
        r"""
const fs = require('fs'), vm = require('vm');
const window = {};
vm.runInNewContext(fs.readFileSync('src/frontend/js/search.js', 'utf8'), {window});
const html = window.M14Search.renderFilterBar(
  {...window.M14Search.createDefaultFilters(), status: 'needs_info', release_id: 7},
  {projects: [{id: 1, name: 'ADAS'}], tags: ['person'], releases: [{id: 7, project_id: 1, status: 'published', version_label: 'v1'}]}
);
process.stdout.write(JSON.stringify(html));
""",
        {},
    )
    assert 'value="needs_info" selected' in observed
    assert 'value="7" selected' in observed
    assert 'for="filter-release"' in observed
    assert observed.count("<label") == observed.count("</label>") == 5
    assert 'value="pending"' not in observed


def test_image_keyboard_and_review_update_survive_merge(published_ui_data):
    observed = run_node(
        r"""
const fs = require('fs'), vm = require('vm');
const p = JSON.parse(fs.readFileSync(0, 'utf8'));
const nodes = {};
for (const id of ['detail-case-img', 'btn-toggle-update-review', 'btn-cancel-update-review',
  'review-form-wrapper', 'review-form', 'review-error', 'btn-submit-review',
  'review-action', 'review-decision', 'review-guideline-ref', 'review-reason']) {
  nodes[id] = {handlers: {}, hidden: true, style: {},
    setAttribute(k, v) {this[k] = v;},
    addEventListener(type, fn) {this.handlers[type] = fn;}};
}
let submitted, opened;
const window = {M14CvatLink: require(process.cwd() + '/src/frontend/js/cvat-link.js'),
  M14Confirm: {ask: async () => true},
  M14Auth: {request: async (url, options) => {
    if (options?.method === 'POST') {submitted = JSON.parse(options.body); return {};}
    return p.case;
  }},
};
for (const name of ['api', 'cases']) {
  vm.runInNewContext(fs.readFileSync(`src/frontend/js/${name}.js`, 'utf8'), {window});
}
const c = {innerHTML: '', querySelector: sel => nodes[sel.slice(1)] || null};
(async () => {
  await window.M14Cases.renderCaseDetail(c, p.case.id, src => {opened = src;});
  const hasForm = c.innerHTML.includes('id="review-form"');
  nodes['detail-case-img'].handlers.keydown({key: 'Enter', preventDefault() {}});
  nodes['btn-toggle-update-review'].handlers.click();
  const expanded = !nodes['review-form-wrapper'].hidden;
  nodes['review-action'].value = 'approve';
  nodes['review-decision'].value = 'Quyết định cập nhật từ UI';
  nodes['review-guideline-ref'].value = 'GL-UPDATED';
  nodes['review-reason'].value = 'Căn cứ mới';
  await nodes['review-form'].handlers.submit({preventDefault() {}});
  process.stdout.write(JSON.stringify({hasForm, expanded, opened, submitted,
    imageRole: nodes['detail-case-img'].role}));
})().catch(e => {console.error(e); process.exit(1);});
""",
        published_ui_data,
    )
    assert observed["hasForm"] and observed["expanded"]
    assert observed["opened"] == published_ui_data["case"]["attachments"][0]["url"]
    assert observed["imageRole"] == "button"
    assert observed["submitted"] == {
        "expected_version": published_ui_data["case"]["row_version"],
        "action": "approve",
        "reason": "Căn cứ mới",
        "decision_text": "Quyết định cập nhật từ UI",
        "guideline_ref": "GL-UPDATED",
        "supersedes_revision_id": published_ui_data["case"]["latest_decision"]["id"],
        "change_reason": "Căn cứ mới",
    }
