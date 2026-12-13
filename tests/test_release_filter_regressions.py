"""Run real frontend filter events and check their queries against migrated APIs."""

from html.parser import HTMLParser

from test_cases import create
from test_pr19_ui_integration import run_node
from test_review_export_regressions import authenticated_clients
from test_t10_t18_integration import REVIEW_BODY, new_draft, publish

from backend.models import Project


class ReleaseOptions(HTMLParser):
    def __init__(self):
        super().__init__()
        self.options = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "option" and "data-project-id" in attrs:
            self.options.append(attrs)


def test_release_selection_and_project_changes_send_valid_api_queries(settings):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        created = create(author)
        assert created.status_code == 201
        case_id = created.json()["id"]
        approved = reviewer.post(f"/api/cases/{case_id}/reviews", json=REVIEW_BODY)
        assert approved.status_code == 201
        draft = new_draft(reviewer, approved.json()["decision_revision"]["id"])
        assert publish(reviewer, draft).status_code == 200
        releases = author.get("/api/guideline-releases").json()["items"]
        # Add an empty second project without changing any case or release.
        with app.state.session_factory() as db:
            db.add(Project(id=2, name="Other project"))
            db.commit()
        projects = author.get("/api/projects").json()["items"]
        rendered = run_node(
            r"""
const fs=require('fs'), vm=require('vm');
const p=JSON.parse(fs.readFileSync(0,'utf8')), window={};
vm.runInNewContext(fs.readFileSync('src/frontend/js/search.js','utf8'),{window});
process.stdout.write(JSON.stringify(window.M14Search.renderFilterBar(
  window.M14Search.createDefaultFilters(),p)));
""",
            {"projects": projects, "releases": releases},
        )
        parser = ReleaseOptions()
        parser.feed(rendered)
        assert len(parser.options) == 1
        observed = run_node(
            r"""
const fs=require('fs'), vm=require('vm');
const p=JSON.parse(fs.readFileSync(0,'utf8')), requests=[], window={
 M14Auth:{request:async path=>{requests.push(path);return {items:[],total:0};}}};
for(const name of ['api','search'])vm.runInNewContext(
 fs.readFileSync(`src/frontend/js/${name}.js`,'utf8'),{window,URLSearchParams});
function input(value='all',options=[]) {
 return {value,options,handlers:{},get selectedOptions(){return this.options.filter(o=>o.value===this.value);},
 addEventListener(type,fn){this.handlers[type]=fn;}};
}
const nodes={
 '#filter-q':input(''), '#filter-project':input('all',p.projects.map(x=>({value:String(x.id)}))), '#filter-tag':input(),
 '#filter-status':input(), '#btn-clear-filters':input(),
 '#filter-release':input('all', [{value:'all',dataset:{}},...p.options.map(o=>({
   value:o.value,dataset:{projectId:o['data-project-id']}}))]),
};
const state={filters:{...window.M14Search.createDefaultFilters(),scope:'effective'}};
const pending=[], transitions=[];
window.M14Search.bindFilterEvents({querySelector:s=>nodes[s]},state,()=>{
 transitions.push({...state.filters,visibleProject:nodes['#filter-project'].value,
  visibleRelease:nodes['#filter-release'].value});
 pending.push(window.M14Api.listCases({...state.filters}));
});
const project=nodes['#filter-project'], release=nodes['#filter-release'];
release.value=p.options[0].value;release.handlers.change();
project.value='2';project.handlers.change();
release.value=p.options[0].value;release.handlers.change();
project.value='all';project.handlers.change();
release.value=p.options[0].value;release.handlers.change();
release.value='all';release.handlers.change();
nodes['#btn-clear-filters'].handlers.click();
Promise.all(pending).then(()=>process.stdout.write(JSON.stringify({requests,transitions})));
""",
            {"options": parser.options, "projects": projects},
        )
        transitions = observed["transitions"]
        assert transitions[0]["project_id"] == transitions[0]["visibleProject"] == "1"
        assert transitions[0]["scope"] == "all"
        assert transitions[1]["project_id"] == "2"
        assert transitions[1]["release_id"] == transitions[1]["visibleRelease"] == "all"
        assert transitions[2]["project_id"] == transitions[2]["visibleProject"] == "1"
        assert transitions[3]["project_id"] == transitions[3]["release_id"] == "all"
        assert transitions[5]["project_id"] == "1"
        assert transitions[5]["release_id"] == "all"
        assert transitions[6]["project_id"] == transitions[6]["release_id"] == "all"
        for index, path in enumerate(observed["requests"]):
            result = author.get(path)
            assert result.status_code == 200, (path, result.text)
            expected = 0 if index == 1 else 1
            assert result.json()["total"] == expected
            if expected:
                assert result.json()["items"][0]["id"] == case_id


def test_failed_reload_clears_previous_result_count():
    observed = run_node(
        r"""
const fs=require('fs'),vm=require('vm');
let reload, calls=0;
const summary={textContent:''}, body={innerHTML:'',querySelector:()=>null};
const container={innerHTML:'',querySelector:s=>s==='#search-summary'?summary:body};
const window={M14Search:{renderFilterBar:()=>'',bindFilterEvents:(c,s,fn)=>{reload=fn;}},
 M14Api:{getFilterOptions:async()=>({}),listCases:async()=>{
  if(calls++===0)return {items:[{id:1,title:'Case',tags:[]}],total:1};
  throw new Error('Máy chủ không trả được danh sách');
 }}};
vm.runInNewContext(fs.readFileSync('src/frontend/js/cases.js','utf8'),{window});
(async()=>{
 await window.M14Cases.renderCaseList(container,{filters:{}});
 const before=summary.textContent;await reload();
 process.stdout.write(JSON.stringify({before,after:summary.textContent,error:body.innerHTML}));
})().catch(e=>{console.error(e);process.exit(1);});
""",
        {},
    )
    assert observed["before"] == "Tìm thấy 1 case."
    assert observed["after"] == ""
    assert "Máy chủ không trả được danh sách" in observed["error"]


def test_case_filters_exclude_drafts_without_removing_guideline_drafts(settings):
    with authenticated_clients(settings) as (_, _, author, reviewer):
        case_id = create(author).json()["id"]
        approved = reviewer.post(f"/api/cases/{case_id}/reviews", json=REVIEW_BODY)
        assert approved.status_code == 201
        revision_id = approved.json()["decision_revision"]["id"]
        published = publish(reviewer, new_draft(reviewer, revision_id)).json()
        draft = new_draft(
            reviewer, revision_id, version="next-draft", previous=published["id"]
        )
        response = reviewer.get("/api/guideline-releases").json()
        projects = reviewer.get("/api/projects").json()["items"]
        observed = run_node(
            r"""
const fs=require('fs'),vm=require('vm');
const p=JSON.parse(fs.readFileSync(0,'utf8'));
const window={M14Auth:{request:async()=>p.response}};
for(const name of ['api','search'])vm.runInNewContext(
 fs.readFileSync(`src/frontend/js/${name}.js`,'utf8'),{window});
(async()=>{
 const releases=await window.M14Api.listReleases();
 const html=window.M14Search.renderFilterBar(window.M14Search.createDefaultFilters(),{
   projects:p.projects,releases:releases.items});
 process.stdout.write(JSON.stringify({html,releaseIds:releases.items.map(r=>r.id)}));
})();
""",
            {"response": response, "projects": projects},
        )
        options = ReleaseOptions()
        options.feed(observed["html"])
        assert [o["value"] for o in options.options] == [str(published["id"])]
        assert draft["id"] in observed["releaseIds"]
        assert "next-draft" not in observed["html"]
        assert reviewer.get(f"/api/guideline-releases/{draft['id']}").status_code == 200


def test_missing_project_disables_release_and_does_not_hide_active_project():
    observed = run_node(
        r"""
const fs=require('fs'),vm=require('vm');
const window={};
vm.runInNewContext(fs.readFileSync('src/frontend/js/search.js','utf8'),{window});
const release={id:7,project_id:99,status:'published',version_label:'v1'};
const state={filters:window.M14Search.createDefaultFilters()};
const html=window.M14Search.renderFilterBar(state.filters,{projects:[],releases:[release]});
const nodes={};
for(const id of ['filter-q','filter-project','filter-tag','filter-status','filter-release','btn-clear-filters']){
 nodes['#'+id]={value:'all',handlers:{},options:[{value:'all'}],
  addEventListener(type,fn){this.handlers[type]=fn;}};
}
nodes['#filter-release'].value='7';
nodes['#filter-release'].selectedOptions=[{value:'7',dataset:{projectId:'99'},disabled:true}];
let sent;
window.M14Search.bindFilterEvents({querySelector:s=>nodes[s]},state,()=>{sent={...state.filters};});
nodes['#filter-release'].handlers.change();
process.stdout.write(JSON.stringify({html,sent,visibleProject:nodes['#filter-project'].value,
 visibleRelease:nodes['#filter-release'].value}));
""",
        {},
    )
    options = ReleaseOptions()
    options.feed(observed["html"])
    assert "disabled" in options.options[0]
    assert "chưa tải được dự án" in observed["html"]
    assert observed["sent"]["project_id"] == observed["visibleProject"] == "all"
    assert observed["sent"]["release_id"] == observed["visibleRelease"] == "all"


def test_returning_to_list_with_missing_project_clears_invisible_filters():
    observed = run_node(
        r"""
const fs=require('fs'),vm=require('vm');
let sent;
const window={M14Api:{
 getFilterOptions:async()=>({projects:[],releases:[{id:7,project_id:99,status:'published',version_label:'v1'}]}),
 listCases:async filters=>{sent={...filters};return {items:[],total:0};}}};
for(const name of ['search','cases'])vm.runInNewContext(
 fs.readFileSync(`src/frontend/js/${name}.js`,'utf8'),{window});
const summary={textContent:''},body={innerHTML:'',querySelector:()=>null};
const controls={};
for(const id of ['filter-q','filter-project','filter-tag','filter-status','filter-release','btn-clear-filters']){
 controls['#'+id]={value:'all',options:[],addEventListener(){}};
}
const container={innerHTML:'',querySelector:s=>s==='#search-summary'?summary:s==='#case-list-body'?body:controls[s]};
const state={filters:{...window.M14Search.createDefaultFilters(),project_id:'99',release_id:'7',q:'người'}};
window.M14Cases.renderCaseList(container,state).then(()=>{
 process.stdout.write(JSON.stringify({sent,html:container.innerHTML}));
}).catch(e=>{console.error(e);process.exit(1);});
""",
        {},
    )
    assert observed["sent"]["project_id"] == "all"
    assert observed["sent"]["release_id"] == "all"
    assert observed["sent"]["q"] == "người"
    assert 'value="7" selected' not in observed["html"]


def test_slow_previous_search_cannot_replace_newer_results():
    for old_outcome in ("success", "error"):
        observed = run_node(
            r"""
const fs=require('fs'),vm=require('vm');
const p=JSON.parse(fs.readFileSync(0,'utf8')),pending=[];
let reload;
const summary={textContent:''},body={innerHTML:'',querySelector:()=>null};
const container={innerHTML:'',querySelector:s=>s==='#search-summary'?summary:body};
const state={filters:{q:'old',tag:'all'}};
const window={M14Search:{renderFilterBar:()=>'',bindFilterEvents:(c,s,fn)=>{reload=fn}},
 M14Api:{getFilterOptions:async()=>({}),listCases:filters=>new Promise((resolve,reject)=>{
  pending.push({filters,resolve,reject});
 })}};
vm.runInNewContext(fs.readFileSync('src/frontend/js/cases.js','utf8'),{window});
(async()=>{
 const first=window.M14Cases.renderCaseList(container,state);
 await new Promise(setImmediate);
 state.filters.q='new';state.filters.tag='car';
 const second=reload();
 pending[1].resolve({total:2,items:[{id:2,title:'Latest result',tags:['car']}]});
 await second;
 if(p.outcome==='success')pending[0].resolve({total:6,items:[{id:1,title:'Stale result',tags:[]}]});
 else pending[0].reject(Object.assign(Error('Stale auth failure'),{needsLogin:true}));
 await first;
 process.stdout.write(JSON.stringify({summary:summary.textContent,html:body.innerHTML,
  container:container.innerHTML,oldFilters:pending[0].filters}));
})().catch(e=>{console.error(e);process.exit(1)});
""",
            {"outcome": old_outcome},
        )
        assert observed["summary"] == "Tìm thấy 2 case."
        assert "Latest result" in observed["html"]
        assert "Stale result" not in observed["html"]
        assert "Bạn chưa đăng nhập" not in observed["container"]
        assert observed["oldFilters"] == {"q": "old", "tag": "all"}
