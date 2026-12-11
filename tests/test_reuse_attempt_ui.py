"""Run the real reuse form JS; do not mint identities or pilot observations."""

import json
import shutil
import subprocess

import pytest
from conftest import ROOT


@pytest.mark.skipif(shutil.which("node") is None, reason="Node required")
@pytest.mark.parametrize(
    "mode,value,status,expected",
    [
        ("pilot", "17", 201, 17),
        ("regular", "99", 201, None),
        ("pilot", "", 201, "blocked"),
        ("pilot", "0", 201, "blocked"),
        ("pilot", "-1", 201, "blocked"),
        ("pilot", "1.5", 201, "blocked"),
        ("pilot", "1e2", 201, "blocked"),
        ("pilot", "9007199254740992", 201, "blocked"),
        ("pilot", "17", 422, 17),
        ("pilot", "17", 404, 17),
    ],
)
def test_reuse_form_attempt_payload_and_errors(mode, value, status, expected):
    script = r"""
const fs=require('fs'),vm=require('vm');
const nodes={},calls=[];
for(const id of ['reuse-modal','reuse-case-label','reuse-error','reuse-form','reuse-task-key','reuse-scene-key','reuse-cvat-url','reuse-note','reuse-context','reuse-attempt-id','reuse-cancel','reuse-backdrop','reuse-submit']) {
 const handlers={},classes=new Set(['hidden']);
 nodes[id]={value:'',style:{},textContent:'',disabled:false,required:false,focus(){},
 addEventListener:(k,f)=>handlers[k]=f,removeEventListener:(k,f)=>{if(handlers[k]===f)delete handlers[k]},handlers,
 classList:{add:k=>classes.add(k),remove:k=>classes.delete(k),contains:k=>classes.has(k)}};
}
const document={getElementById:id=>nodes[id],addEventListener(){}};
const window={M14Api:{recordReuseEvent:async payload=>{calls.push(payload);if(Number(process.argv[4])>=400)throw Error('Invalid participant or scene');return {id:1};}}};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{window,document});
(async()=>{
 window.M14Reuse.open({release_item_id:3,revision_id:4});
 nodes['reuse-context'].value=process.argv[2];nodes['reuse-context'].handlers.change();
 nodes['reuse-attempt-id'].value=process.argv[3];
 nodes['reuse-task-key'].value='pilot:question-1';nodes['reuse-scene-key'].value='scene-1';nodes['reuse-note'].value='applied';
 await nodes['reuse-form'].handlers.submit({preventDefault(){}});
 const closed=nodes['reuse-modal'].classList.contains('hidden');
 const error=nodes['reuse-error'].textContent;
 const enabled=!nodes['reuse-submit'].disabled;
 if(closed){window.M14Reuse.open({release_item_id:5,revision_id:6});}
 process.stdout.write(JSON.stringify({calls,closed,error,enabled,reset:nodes['reuse-attempt-id'].value,disabled:nodes['reuse-attempt-id'].disabled}));
})().catch(e=>{console.error(e);process.exit(1)});
"""
    result = subprocess.run(
        [
            shutil.which("node"),
            "-e",
            script,
            str(ROOT / "src/frontend/js/app.js"),
            mode,
            value,
            str(status),
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    observed = json.loads(result.stdout)
    if expected == "blocked":
        assert observed["calls"] == [] and not observed["closed"]
        assert observed["error"]
    else:
        assert observed["calls"][0]["attempt_id"] == expected
        assert (
            "user_id" not in observed["calls"][0]
            and "data_kind" not in observed["calls"][0]
        )
        if status >= 400:
            assert not observed["closed"] and observed["enabled"]
            assert "Invalid participant or scene" in observed["error"]
        else:
            assert (
                observed["closed"] and observed["reset"] == "" and observed["disabled"]
            )


@pytest.mark.skipif(shutil.which("node") is None, reason="Node required")
@pytest.mark.parametrize("outcome", ["success", "error"])
def test_old_request_does_not_change_reopened_form(outcome):
    script = r"""
const fs=require('fs'),vm=require('vm'),nodes={},requests=[];
for(const id of ['reuse-modal','reuse-case-label','reuse-error','reuse-form','reuse-task-key','reuse-scene-key','reuse-cvat-url','reuse-note','reuse-context','reuse-attempt-id','reuse-cancel','reuse-backdrop','reuse-submit']) {
 const handlers={},classes=new Set(['hidden']);
 nodes[id]={value:'',style:{},textContent:'',disabled:false,required:false,focus(){},
 addEventListener:(k,f)=>handlers[k]=f,removeEventListener:(k,f)=>{if(handlers[k]===f)delete handlers[k]},handlers,
 classList:{add:k=>classes.add(k),remove:k=>classes.delete(k),contains:k=>classes.has(k)}};
}
const document={getElementById:id=>nodes[id],addEventListener(){}};
const window={M14Api:{recordReuseEvent:payload=>new Promise((resolve,reject)=>requests.push({payload,resolve,reject}))}};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{window,document});
function fill(){nodes['reuse-context'].value='pilot';nodes['reuse-context'].handlers.change();nodes['reuse-attempt-id'].value='17';nodes['reuse-task-key'].value='pilot:1';nodes['reuse-scene-key'].value='scene1';nodes['reuse-note'].value='note';}
(async()=>{
 window.M14Reuse.open({release_item_id:1,revision_id:2});fill();
 const submit=nodes['reuse-form'].handlers.submit;
 const first=submit({preventDefault(){}});
 const duplicate=submit({preventDefault(){}});
 const countBeforeClose=requests.length;
 nodes['reuse-cancel'].handlers.click();
 window.M14Reuse.open({release_item_id:3,revision_id:4});fill();
 const current=nodes['reuse-form'].handlers.submit({preventDefault(){}});
 const latest=requests[requests.length-1];
 for(const request of requests.slice(0,-1)) {
   if(process.argv[2]==='error')request.reject(Error('stale error'));else request.resolve({id:1});
 }
 await Promise.all([first,duplicate]);
 const observed={countBeforeClose,open:!nodes['reuse-modal'].classList.contains('hidden'),pending:nodes['reuse-submit'].disabled,error:nodes['reuse-error'].textContent};
 latest.resolve({id:2});await current;
 process.stdout.write(JSON.stringify(observed));
})().catch(e=>{console.error(e);process.exit(1)});
"""
    result = subprocess.run(
        [
            shutil.which("node"),
            "-e",
            script,
            str(ROOT / "src/frontend/js/app.js"),
            outcome,
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    observed = json.loads(result.stdout)
    assert observed["countBeforeClose"] == 1
    assert observed["open"] and observed["pending"]
    assert not observed["error"]
