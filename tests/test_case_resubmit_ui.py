"""Exercise the owner UI with permissions from real auth/review DTOs."""

import pytest
from fastapi.testclient import TestClient
from test_cases import create, png
from test_pr19_ui_integration import run_node
from test_t10_t18_integration import build_app, login


@pytest.fixture
def needs_info_data(settings):
    app, _ = build_app(settings, (("annotator", "annotator"), ("reviewer", "reviewer")))
    try:
        with TestClient(app) as owner, TestClient(app) as reviewer:
            login(owner, "annotator")
            login(reviewer, "reviewer")
            case = create(owner).json()
            result = reviewer.post(f"/api/cases/{case['id']}/reviews", json={
                "expected_version": 1, "action": "request_info", "reason": "Bổ sung bối cảnh",
            })
            assert result.status_code == 201
            original_owner = owner.get(f"/api/cases/{case['id']}").json()
            original_reviewer = reviewer.get(f"/api/cases/{case['id']}").json()
            saved = owner.patch(f"/api/cases/{case['id']}", json={
                "expected_version": 2, "description": "Bổ sung từ UI",
            })
            assert saved.status_code == 200
            uploaded = owner.post(f"/api/cases/{case['id']}/attachments",
                data={"expected_version": "3", "image_source_ref": "qa-source", "image_source_note": "Synthetic QA"},
                files=[("images", ("new.png", png("blue"), "image/png"))])
            assert uploaded.status_code == 201
            assert set(uploaded.json()) == {"case_id", "row_version", "attachments"}
            yield {"owner": original_owner, "reviewer": original_reviewer,
                   "attachment_response": uploaded.json()}
    finally:
        app.state.engine.dispose()


SCRIPT = r"""
const fs=require('fs'),vm=require('vm'),p=JSON.parse(fs.readFileSync(0,'utf8'));
const nodes={},calls=[];
for(const id of ['case-resubmit-form','resubmit-title','resubmit-question','resubmit-description',
 'resubmit-cvat','resubmit-tags','resubmit-images','resubmit-source-ref','resubmit-source-note',
 'resubmit-error','btn-resubmit-case','btn-refresh-case']) {
 nodes[id]={value:'',files:[],style:{},disabled:false,textContent:'',handlers:{},
 addEventListener(k,f){this.handlers[k]=f;}};
}
Object.defineProperty(nodes['resubmit-images'],'value',{
 get(){return ''},set(v){if(v==='')this.files=[];}
});
let detail={...p.owner},failed=false,unblock;
const window={M14Auth:{request:async(url,opts={})=>{
 if(!opts.method)return detail;
 const body=opts.body?.entries ? Object.fromEntries(opts.body.entries()) : JSON.parse(opts.body);
 calls.push({url,method:opts.method,body});
 if(p.mode==='double'&&opts.method==='PATCH') await new Promise(resolve=>{unblock=resolve});
 if(url.endsWith('/resubmit')&&p.mode.includes('retry')&&!failed){failed=true;throw Error('VERSION_CONFLICT: tải lại dữ liệu');}
 detail={...detail,row_version:detail.row_version+1};
 if(opts.method==='PATCH')detail={...detail,...body,row_version:detail.row_version};
 if(url.endsWith('/resubmit'))detail.status='open';
 if(url.endsWith('/attachments'))return p.attachment_response;
 return detail;
}}};
for(const name of ['api','cases'])vm.runInNewContext(fs.readFileSync(`src/frontend/js/${name}.js`,'utf8'),
 {window,FormData,URLSearchParams});
const c={innerHTML:'',querySelector:sel=>nodes[sel.slice(1)]||null};
(async()=>{
 await window.M14Cases.renderCaseDetail(c,p.owner.id,()=>{});
 const visible=c.innerHTML.includes('id="case-resubmit-form"');
 if(p.mode==='visibility'){
  window.M14Api.getCase=async()=>p.reviewer;
  await window.M14Cases.renderCaseDetail(c,p.reviewer.id,()=>{});
  return process.stdout.write(JSON.stringify({visible,reviewerVisible:c.innerHTML.includes('id="case-resubmit-form"')}));
 }
 nodes['resubmit-title'].value=p.owner.title;nodes['resubmit-question'].value=p.owner.question;
 nodes['resubmit-description'].value='Bổ sung từ UI';nodes['resubmit-cvat'].value=p.owner.cvat_url||'';
 nodes['resubmit-tags'].value=p.owner.tags.join(',');
 if(p.mode.startsWith('images')){
  nodes['resubmit-images'].files=[new File(['qa'],'new.png',{type:'image/png'})];
  nodes['resubmit-source-ref'].value='qa-source';nodes['resubmit-source-note'].value='Synthetic QA';
 }
 const event={preventDefault(){}};
 const first=nodes['case-resubmit-form'].handlers.submit(event);
 if(p.mode==='double'){
  await nodes['case-resubmit-form'].handlers.submit(event);
  unblock();
 }
 await first;
 const error=nodes['resubmit-error'].textContent;
 if(p.mode.includes('retry'))await nodes['case-resubmit-form'].handlers.submit(event);
 process.stdout.write(JSON.stringify({visible,calls,error,enabled:!nodes['btn-resubmit-case'].disabled,status:detail.status}));
})().catch(e=>{console.error(e);process.exit(1)});
"""


def test_resubmit_form_uses_server_permissions(needs_info_data):
    observed = run_node(SCRIPT, {**needs_info_data, "mode": "visibility"})
    assert observed == {"visible": True, "reviewerVisible": False}


@pytest.mark.parametrize("mode", ["normal", "images", "images-retry", "retry", "double"])
def test_owner_edit_upload_resubmit_versions_and_retries(needs_info_data, mode):
    observed = run_node(SCRIPT, {**needs_info_data, "mode": mode})
    calls = observed["calls"]
    assert observed["visible"] and observed["status"] == "open"
    assert calls[0]["method"] == "PATCH" and calls[0]["body"] == {
        "expected_version": 2, "description": "Bổ sung từ UI",
    }
    if mode.startswith("images"):
        assert calls[1]["url"].endswith("/attachments")
        assert calls[1]["body"]["expected_version"] == "3"
        assert calls[1]["body"]["image_source_ref"] == "qa-source"
        assert calls[2]["body"] == {"expected_version": 4}
        assert len(calls) == (4 if mode == "images-retry" else 3)
        if mode == "images-retry":
            assert calls[3]["url"].endswith("/resubmit")
            assert calls[3]["body"] == {"expected_version": 4}
    else:
        assert calls[1]["url"].endswith("/resubmit")
        assert calls[1]["body"] == {"expected_version": 3}
        assert len(calls) == (3 if mode == "retry" else 2)
    if mode == "retry":
        assert "VERSION_CONFLICT" in observed["error"]
        assert calls[2]["body"] == {"expected_version": 3}
