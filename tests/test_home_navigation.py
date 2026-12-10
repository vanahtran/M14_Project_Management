"""Logo activation uses the current server session, including cross-tab changes."""

import pytest
from test_pr19_ui_integration import run_node


@pytest.mark.parametrize("signed_in", [True, False])
def test_logo_rechecks_session_instead_of_following_stale_link(signed_in):
    observed = run_node(
        r"""
const fs=require('fs'),vm=require('vm');
const p=JSON.parse(fs.readFileSync(0,'utf8')),handlers={};
let destination=null,calls=0,prevented=false;
const link={href:'',target:'',label:'',hasAttribute:()=>false,
 setAttribute(k,v){if(k==='href')this.href=v;else this.label=v;}};
const document={querySelectorAll:()=>[link],body:{hasAttribute:()=>false},
 addEventListener:(type,fn)=>{handlers[type]=fn;}};
const window={location:{assign:url=>{destination=url;}},M14Auth:{me:async()=>{
 calls++;if(p.signedIn)return {user:{id:1,role:'annotator'}};
 throw Object.assign(new Error('Logged out'),{status:401});
}}};
vm.runInNewContext(fs.readFileSync('src/frontend/js/home-link.js','utf8'),{window,document});
window.M14HomeLink.update(p.signedIn?null:{id:1});
(async()=>{
 const oldHref=link.href;
 const handler=handlers.click;
 if(handler)await handler({target:{closest:()=>link},button:0,
  preventDefault(){prevented=true;}});
 process.stdout.write(JSON.stringify({oldHref,destination,calls,prevented,href:link.href}));
})().catch(e=>{console.error(e);process.exit(1);});
""",
        {"signedIn": signed_in},
    )
    expected = "/index.html#/cases" if signed_in else "/home.html"
    assert observed["oldHref"] != expected
    assert observed["destination"] == observed["href"] == expected
    assert observed["calls"] == 1
    assert observed["prevented"]


@pytest.mark.parametrize("kind", ["modifier", "other_link", "new_tab", "prevented"])
def test_browser_native_link_actions_are_preserved(kind):
    observed = run_node(
        r"""
const fs=require('fs'),vm=require('vm');
const p=JSON.parse(fs.readFileSync(0,'utf8')),handlers={};
let calls=0,navigated=false,prevented=false;
const link={target:p.kind==='new_tab'?'_blank':'',hasAttribute:()=>false,setAttribute(){}};
const document={querySelectorAll:()=>[],body:{hasAttribute:()=>false},
 addEventListener:(type,fn)=>{handlers[type]=fn;}};
const window={location:{assign:()=>{navigated=true;}},M14Auth:{me:async()=>{
 calls++;return {user:{id:1}};
}}};
vm.runInNewContext(fs.readFileSync('src/frontend/js/home-link.js','utf8'),{window,document});
(async()=>{
 if(handlers.click)await handlers.click({
  target:{closest:()=>p.kind==='other_link'?null:link},button:0,
  metaKey:p.kind==='modifier',defaultPrevented:p.kind==='prevented',
  preventDefault(){prevented=true;}});
 process.stdout.write(JSON.stringify({calls,navigated,prevented}));
})().catch(e=>{console.error(e);process.exit(1);});
""",
        {"kind": kind},
    )
    assert observed == {"calls": 0, "navigated": False, "prevented": False}
