"""Independent regressions found when reviewing PR #19."""

import json
import shutil
import subprocess

import pytest
from conftest import ROOT
from test_backup_restore import BackupWorkspace

from backend.services.backup_service import BackupError, restore_backup


@pytest.fixture
def backup_workspace():
    workspace = BackupWorkspace()
    try:
        workspace.backup()
        yield workspace
    finally:
        workspace.close()


@pytest.mark.parametrize("location", ["same", "inside", "ancestor"])
def test_restore_cannot_replace_or_modify_backup_tree(backup_workspace, location):
    w = backup_workspace
    backup = w.backups / "b1"
    target = {"same": backup, "inside": backup / "restored", "ancestor": w.backups}[
        location
    ]
    before = {
        p.relative_to(backup).as_posix(): p.read_bytes()
        for p in backup.rglob("*")
        if p.is_file()
    }
    with pytest.raises(BackupError):
        restore_backup(backup, target, force=True)
    after = {
        p.relative_to(backup).as_posix(): p.read_bytes()
        for p in backup.rglob("*")
        if p.is_file()
    }
    assert before == after


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js required")
def test_route_change_dismisses_image_modal():
    script = r"""
const fs=require('fs'), vm=require('vm');
const handlers={}, windowHandlers={};
let dashboardRendered=false;
function element(id,hidden=false) {
 const classes=new Set(hidden?['hidden']:[]);
 return {id,src:'',textContent:'',style:{}, addEventListener(){},
  focus(){document.activeElement=this;},
  classList:{contains:c=>classes.has(c),add:c=>classes.add(c),remove:c=>classes.delete(c)}};
}
const ids=['app','image-modal','modal-img','modal-caption','modal-close','modal-backdrop','mode-badge','mock-banner','btn-reset-mock'];
const nodes=Object.fromEntries(ids.map(id=>[id,element(id,id==='image-modal')]));
const image=element('detail-case-img');
const document={activeElement:null,getElementById:id=>nodes[id],querySelectorAll:()=>[],addEventListener:(type,fn)=>handlers[type]=fn};
const window={location:{hash:'#/cases'},M14Api:{isMockMode:()=>true},
 M14Cases:{renderCaseList:async()=>{},renderCaseDetail:async(app,id,open)=>{image.focus();open('test.png','fixture');}},
 M14Dashboard:{renderDashboard:async()=>{dashboardRendered=true;}},
 M14Guidelines:{renderGuidelines:async()=>{}},addEventListener:(type,fn)=>windowHandlers[type]=fn};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{window,document});
(async()=>{
 await handlers.DOMContentLoaded();
 window.location.hash='#/cases/1'; await windowHandlers.hashchange();
 const opened=!nodes['image-modal'].classList.contains('hidden');
 window.location.hash='#/guidelines'; await windowHandlers.hashchange();
 window.location.hash='#/dashboard'; await windowHandlers.hashchange();
 process.stdout.write(JSON.stringify({opened,closed:nodes['image-modal'].classList.contains('hidden'),src:nodes['modal-img'].src,dashboardRendered}));
})().catch(e=>{console.error(e);process.exit(1);});
"""
    result = subprocess.run(
        [shutil.which("node"), "-e", script, str(ROOT / "src/frontend/js/app.js")],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    observed = json.loads(result.stdout)
    assert observed["opened"]
    assert observed["closed"] and observed["src"] == ""
    assert observed["dashboardRendered"]
