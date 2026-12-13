#!/usr/bin/env python3
"""Original research metadata scanner. No ECC code is executed or installed.
Use --source PINNED_CHECKOUT --output OUTPUT_OUTSIDE_SOURCE (Python 3.11+).
All tracked bytes are checked against HEAD's tree, never the mutable index.
"""
import argparse, ast, collections, csv, hashlib, json, re, subprocess
from pathlib import Path
from urllib.parse import quote
PIN='c05b2d6614f62f6db0047669aa4eefb223d478f9'
BASE='https://github.com/affaan-m/ECC/blob/'+PIN+'/'
CODE={'.js','.cjs','.mjs','.ts','.py','.rs','.sh','.ps1'}
ADAPTERS={'.adal','.agents','.claude','.codebuddy','.codex','.cursor','.gemini','.hermes','.kimi','.kiro','.openclaw','.opencode','.pi','.qwen','.trae','.vscode','.zed'}
LANG={'.js':'JavaScript','.cjs':'JavaScript','.mjs':'JavaScript','.ts':'TypeScript','.py':'Python','.rs':'Rust','.sh':'Shell','.ps1':'PowerShell','.md':'Markdown instructions/documentation','.json':'JSON configuration','.yaml':'YAML','.yml':'YAML','.toml':'TOML','.hook':'Hook configuration'}
SIGNALS={'process_execution':r'child_process|subprocess\.|execSync\(|spawn\(|Command::new|shell\s*=\s*True','network':r'https?://|\bfetch\(|requests\.|urllib|reqwest|ureq','filesystem_write':r'writeFile|appendFile|mkdir|unlink|rmSync|\.write_text\(|\.write_bytes\(|fs::write','error_handling':r'\bcatch\b|\bexcept\b|process\.exit\(|throw new|Result<|anyhow!','input':r'process\.argv|process\.stdin|readFile|JSON\.parse|argparse|sys\.argv|std::env::args','output':r'process\.stdout|console\.log|writeFile|appendFile|\bprint\(|println!|return\s','safety':r'realpath|isPathSafe|pathSafety|sanitize|validate|allowlist|denylist|consent|dryRun|dry.run|ownership|origin|csrf|constantTime'}

def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()
def tracked_tree(root):
    result=[]
    for raw in git(root,'ls-tree','-r','--full-tree','HEAD').splitlines():
        meta,p=raw.split('\t',1);mode,kind,oid=meta.split()
        if kind!='blob':raise SystemExit('Non-blob requires separate audit: '+p)
        result.append((mode,oid,p))
    return result

def read_pinned_blob(root,p,oid):
    f=root/p;data=f.readlink().as_posix().encode() if f.is_symlink() else f.read_bytes()
    if hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()!=oid:raise SystemExit('Tracked bytes differ from pinned source: '+p)
    return data

def category(p):
    top=Path(p).parts[0]
    if top=='skills':return 'skill' if p.endswith('/SKILL.md') else 'skill-resource'
    if top=='tests':return 'test-fixture' if '/fixtures/' in p else 'test-suite/support'
    if top in ADAPTERS:return 'harness-adapter-resource'
    mapping={'agents':'agent','commands':'command','rules':'rule','contexts':'context-preset','docker':'container-evaluation-fixture/runtime','docs':'documentation/translation','assets':'visual-asset','scripts':'runtime/maintenance-script','src':'python-provider-module','ecc2':'rust-control-plane','.claude-plugin':'plugin-distribution','.codex-plugin':'plugin-distribution','plugins':'plugin-distribution','hooks':'hook-dispatch/configuration','mcp-configs':'mcp-configuration','manifests':'install/context-manifest','schemas':'schema','pi':'pi-curated-profile','integrations':'integration','workflows':'orchestration-workflow','legacy-command-shims':'command-compatibility','scaffolds':'scaffold','examples':'example'}
    if top in mapping:return mapping[top]
    if top=='.github':return 'ci-workflow' if '/workflows/' in p else 'repository-governance'
    if p=='.mcp.json':return 'mcp-configuration'
    if p in {'install.sh','install.ps1'}:return 'installer-entrypoint'
    if p=='ecc_dashboard.py':return 'python-dashboard'
    return 'root-configuration/documentation'

def frontmatter(lines):
    if not lines or lines[0].lstrip('\ufeff')!='---':return {}
    result={}
    for i,line in enumerate(lines[1:],2):
        if line=='---':break
        m=re.match(r'^([\w-]+):\s*(.*)',line)
        if m:result[m[1]]=(m[2].strip('"\''),i)
    return result

def compact(s):return ' '.join(s.split()[:30])
def decision(p,cat):
    if p in {'scripts/ito.js','scripts/nasiko.js'} or 'compute-sponsor' in p:return 'REPLACE','Keep optional provider integration behind a neutral adapter; this specific provider/commercial coupling is not a universal core contract.'
    if p in {'SPONSORING.md','SPONSORS.md'} or '/sponsors/' in p:return 'REMOVE','Exclude upstream-specific sponsorship identity from the future framework; retain this research locator only.'
    if cat in {'command','command-compatibility'}:return 'IMPROVE','Preserve the '+Path(p).stem+' entry point concept; replace implicit harness assumptions with an explicit activation/capability contract and deduplicate skill overlap.'
    if cat=='skill':return 'KEEP','Retain '+Path(p).parent.name+' as an optional research capability, subject to provenance, environment and task authorization; this is not permission to copy or activate it.'
    if cat=='agent':return 'IMPROVE','Preserve the '+Path(p).stem+' role; model/tool declarations need host capability negotiation and enforcement beyond prompt text.'
    if cat in {'hook-dispatch/configuration','harness-adapter-resource','installer-entrypoint','mcp-configuration','runtime/maintenance-script','python-provider-module','rust-control-plane','python-dashboard'}:return 'IMPROVE','Preserve the purpose of '+p+' while specifying portable interfaces, permission/side-effect boundaries and negative tests; static presence does not establish safe execution.'
    return 'KEEP','Retain the '+cat+' evidence/support role of '+p+' for research; redistribution or activation is a separate license and design decision.'

def activation(cat):
    return {'skill':'Native skill discovery or explicit invocation; host selection is not proven.','agent':'Agent selected by host/orchestrator; model/tools are declarations.','command':'Native slash command/compatibility dispatch; text cannot grant permission.','rule':'Host instruction discovery; no standalone enforcement runtime.','ci-workflow':'Declared workflow event/job; execution evidence separate.','visual-asset':'Presentation/documentation reference, not executable.'}.get(cat,'Explicit caller/import/configuration/installer registration; inspect before activation.')

def write_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n");w.writeheader();w.writerows(rows)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();root=a.source.resolve();out=a.output.resolve()
    if out==root or root in out.parents:raise SystemExit('Output must be outside ECC source')
    if git(root,'rev-parse','HEAD')!=PIN:raise SystemExit('Wrong source revision')
    texts={};metadata={}
    for mode,oid,p in tracked_tree(root):
        data=read_pinned_blob(root,p,oid)
        try:text=data.decode('utf-8');text='' if '\x00' in text else text
        except UnicodeDecodeError:text=''
        texts[p]=text;metadata[p]=(mode,oid,len(data),hashlib.sha256(data).hexdigest())
    test_texts={p:t for p,t in texts.items() if p.startswith(('tests/','docker/'))};rows=[]
    for n,p in enumerate(sorted(texts),1):
        text=texts[p];lines=text.splitlines();fm=frontmatter(lines);cat=category(p);symbols=[];symbol_refs=[]
        title=fm.get('name',('',0))[0] or next((x.lstrip('# ').strip() for x in lines if x.startswith('# ')),Path(p).stem);description=fm.get('description',('',0))[0]
        if description in ('|','>','|-','>-'):description='Block description: inspect source; inline extraction deliberately does not parse YAML.'
        if Path(p).suffix=='.py':
            try:
                for node in ast.walk(ast.parse(text)):
                    if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):symbols.append(node.name);symbol_refs.append(str(node.lineno)+':'+node.name)
            except SyntaxError:symbol_refs=['Python AST parse failed; source inspection required']
        else:
            for i,line in enumerate(lines,1):
                m=re.search(r'(?:\bfunction|\bclass|\bfn|\bstruct|\btrait|\benum)\s+([A-Za-z_$][\w$]*)',line)
                if m:symbols.append(m[1]);symbol_refs.append(str(i)+':'+m[1])
        groups=re.findall(r'(?:require\(\s*[\"\x27]([^\"\x27\r\n]+)|from\s+[\"\x27]([^\"\x27\r\n]+)|^import\s+([\w.]+)|^from\s+([\w.]+)\s+import)',text,re.M);deps=sorted({x for group in groups for x in group if x})
        hits={k:[i for i,line in enumerate(lines,1) if re.search(pat,line)] for k,pat in SIGNALS.items()};related=[]
        if cat not in {'test-suite/support','test-fixture','documentation/translation','visual-asset'}:
            needle=p.removesuffix(Path(p).suffix);related=[t for t,body in test_texts.items() if (needle in body or p in body) and t!=p]
        choice,reason=decision(p,cat);mode,oid,size,digest=metadata[p];evidence=BASE+quote(p,safe='/')
        rows.append({'file_id':f'FILE-{n:04d}','path':p,'category':cat,'title':compact(title),'declared_purpose_excerpt':compact(description),'source_url':evidence,'git_blob':oid,'sha256':digest,'bytes':size,'lines':len(lines),'git_mode':mode,'language':LANG.get(Path(p).suffix,'data/other'),'artifact_kind':'executable source artifact' if Path(p).suffix in CODE else ('instruction artifact' if Path(p).suffix=='.md' else 'configuration/data/binary artifact'),'architecture_symbols':'; '.join(symbol_refs),'activation':activation(cat),'inputs':'Task/context input (instruction)' if Path(p).suffix=='.md' else 'Static input-signal lines: '+','.join(map(str,hits['input'])),'outputs':'Guidance/artifact requirements; no mechanically validated output contract' if Path(p).suffix=='.md' else 'Static output-signal lines: '+','.join(map(str,hits['output'])),'dependencies_static':'; '.join(deps),'declared_tools':fm.get('tools',('',0))[0],'declared_license':fm.get('license',('',0))[0],'permission_signals':' '.join(k+':'+','.join(map(str,hits[k])) for k in ['process_execution','network','filesystem_write'] if hits[k]),'environment':'Host-specific declarations; inspect native manifest/compatibility analysis; universal support not inferred','security_signal_lines':','.join(map(str,hits['safety'])),'error_handling_signal_lines':','.join(map(str,hits['error_handling'])),'test_reference_candidates':'; '.join(related),'test_evidence':'Static textual references only; execution register separate','limitations':'Static extraction is not semantic proof, exhaustive dependency resolution, safety enforcement or measured coverage; blank means no extracted declaration.','extensibility':'Symbols/manifest schema/instruction body are review extension points; public compatibility contract not presumed.','decision':choice,'decision_rationale':reason,'decision_evidence':evidence+('#L1' if lines else '')})
    out.mkdir(parents=True,exist_ok=True);write_csv(out/'file-inventory.csv',rows)
    components=[r for r in rows if r['category'] not in {'documentation/translation','visual-asset','test-fixture'} and (Path(r['path']).suffix in CODE or r['category'] in {'skill','agent','command','rule','context-preset','installer-entrypoint','mcp-configuration','hook-dispatch/configuration','install/context-manifest','schema','ci-workflow','plugin-distribution','orchestration-workflow','command-compatibility','integration'})];write_csv(out/'component-inventory.csv',components);features=[]
    for r in components:
        if r['category']=='test-suite/support' and r['path']!='tests/run-all.js':continue
        features.append({'feature_id':'CAP-'+r['file_id'].split('-')[1],'name':r['title'],'category':r['category'],'component_path':r['path'],'decision':r['decision'],'rationale':r['decision_rationale'],'evidence':r['decision_evidence'],'documented':'instruction/declaration' if Path(r['path']).suffix not in CODE else 'source artifact; documentation varies','implemented':'artifact present; inspect component type/symbols; not host execution','verified':'See verification-results.csv; references are not pass results','uncertainty':'Provisional research decision; detailed semantics outside reviewed paths remain PARTIAL.'})
    def add(identifier,name,category,p,line,rationale,choice='IMPROVE',implemented='Source parser/dispatch/manifest surface; see handler and component inventory'):
        features.append({'feature_id':identifier,'name':name,'category':category,'component_path':p,'decision':choice,'rationale':rationale,'evidence':BASE+p+'#L'+str(line),'documented':'source/configuration declaration','implemented':implemented,'verified':'NOT_RUN as a native end-to-end operation','uncertainty':'Multi-level research entry; aliases/subcommands can share implementation. Proposed gaps are not upstream implementations.'})
    for p in ['hooks/hooks.json','hooks/codex-hooks.json']:
        for event,groups in json.loads(texts[p]).get('hooks',{}).items():
            for i,g in enumerate(groups,1):
                for j,h in enumerate(g.get('hooks',[]),1):
                    names=sorted(set(re.findall(r'scripts/[\w/.-]+\.(?:js|sh|mjs)',h.get('command',''))));add(f'HOOK-{Path(p).stem}-{event}-{i}-{j}',event+' '+('; '.join(names) or h.get('type','hook')),'hook-registration',p,1,'Retain this lifecycle action with explicit consent, bounded execution, observable errors and host capability checks.')
    for p in ['.mcp.json','mcp-configs/mcp-servers.json']:
        for name,value in json.loads(texts[p]).get('mcpServers',{}).items():
            add('MCP-'+p.replace('/','_').replace('.','_')+'-'+name,name,'mcp-server-definition',p,1,'Keep optional '+name+' integration with data-access/egress, executable-version, authorization and rights verification.',implemented='bundled ECC JSON-RPC server scripts/memory-mcp.mjs' if value.get('command')=='ecc-memory-mcp' else 'External executable/service definition; implementation not vendored here')
    p='ecc2/src/main.rs'
    for e in re.finditer(r'^enum (\w*Commands)\s*\{(.*?)^\}',texts[p],re.M|re.S):
        for v in re.finditer(r'^    ([A-Z]\w*)\s*(?:\{|,|\()',e.group(2),re.M):
            name=e.group(1)+'::'+v.group(1);add('RUST-CLI-'+name,name,'rust-cli-dispatch',p,texts[p][:e.start(2)+v.start()].count('\n')+1,'Evaluate '+name+' with command-specific input/mutation/migration/remote qualification.')
    p='scripts/ecc.js';registry=texts[p].split('const COMMANDS = {',1)[1].split('\n};',1)[0]
    for m in re.finditer(r"^  (?:'([^']+)'|([\w-]+)):\s*\{",registry,re.M):
        name=m.group(1) or m.group(2);add('NODE-CLI-'+name,'ecc '+name,'node-cli-dispatch',p,texts[p][:texts[p].index(registry)+m.start()].count('\n')+1,'Preserve '+name+' operator capability with portable contracts and explicit side effects.')
    for p in ['scripts/hooks/posttooluse-dispatcher.js','scripts/hooks/bash-hook-dispatcher.js']:
        for m in re.finditer(r"\bid:\s*['\"]([^'\"]+)['\"]",texts[p]):add('SUBHOOK-'+m.group(1),m.group(1),'nested-hook-action',p,texts[p][:m.start()].count('\n')+1,'Test dispatch order, asynchronous effects, failure policy and profile disabling for this action.')
    for p,key in [('manifests/install-profiles.json','profiles'),('manifests/install-modules.json','modules'),('manifests/install-components.json','components')]:
        values=json.loads(texts[p])[key];items=values.items() if isinstance(values,dict) else [(v.get('id',str(i)),v) for i,v in enumerate(values)]
        for identifier,value in items:
            offset=texts[p].find(json.dumps(identifier));add('MANIFEST-'+key+'-'+identifier,identifier,'install-'+key,p,texts[p][:offset].count('\n')+1 if offset>=0 else 1,'Retain explicit '+key+' selection; verify dependency/materialization plan separately from runtime.')
    for r in components:
        p=r['path']
        if Path(p).suffix!='.py' or r['category'].startswith('test'):continue
        try:tree=ast.parse(texts[p])
        except SyntaxError:continue
        seen=set()
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='add_parser' and node.args and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str):
                name=node.args[0].value
                if name in seen:continue
                seen.add(name);add('PY-CLI-'+r['file_id']+'-'+name,name,'python-cli-parser',p,node.lineno,'Preserve this declared CLI entry with explicit input, local/provider side-effect and provenance limits; parser presence is not end-to-end success.')
    gaps=[('Independent instruction-delivery attestation','rules/common/agents.md','IMPROVE','Policies alone do not prove all rules reached or influenced the model; require measured delivery/application tests.'),('Cross-harness permission conformance','scripts/lib/harness-capabilities.js','IMPROVE','Negotiate capabilities and test denial instead of inferring parity from packaged files.'),('Complete content provenance register','LICENSE','ADD','Root license does not resolve every service/model/dataset/adapted skill/asset; keep a per-origin register.'),('Comparative token/correctness benchmark','scripts/eval-harness.js','ADD','Existing artifacts do not establish AreXoN superiority; require repeated equivalent workloads.'),('Prompt semantic contract qualification','scripts/ci/validate-skills.js','ADD','Structural/frontmatter validation is not task correctness or authorization compliance.'),('Memory retention/deletion qualification','scripts/lib/memory-vault.js','IMPROVE','Qualify opt-in capture, filtering, deletion/export and crash consistency per host.'),('Public/private leakage fixtures','scripts/ci/validate-no-personal-paths.js','ADD','Path patterns cannot prove confidential content absent; add synthetic leakage/isolation tests.'),('Installer permission envelope','scripts/lib/install/guarded-write.js','IMPROVE','Ownership checks need explicit resource grants and interrupted-write recovery qualification.')]
    for i,(name,p,choice,why) in enumerate(gaps,1):add(f'GAP-{i:03d}',name,'research-improvement/gap',p,1,why,choice,implemented='Proposed research requirement, not attributed upstream implementation')
    add('EXCLUDE-UPSTREAM-BRANDING','Upstream-specific commercial branding','scope-exclusion','SPONSORS.md',1,'Exclude ECC-specific sponsor/brand identity; independent project policy is separate.','REMOVE')
    write_csv(out/'functional-matrix.csv',features)
    summary={'schema':1,'repository':'https://github.com/affaan-m/ECC','tag':'v2.2.3','commit':PIN,'tree':git(root,'rev-parse','HEAD^{tree}'),'tag_object':git(root,'rev-parse','refs/tags/v2.2.3'),'tracked_files':len(rows),'tracked_bytes':sum(r['bytes'] for r in rows),'file_categories':dict(sorted(collections.Counter(r['category'] for r in rows).items())),'components':len(components),'component_categories':dict(sorted(collections.Counter(r['category'] for r in components).items())),'feature_records':len(features),'feature_categories':dict(sorted(collections.Counter(r['category'] for r in features).items())),'decisions':dict(collections.Counter(r['decision'] for r in features)),'scope':'Every tracked blob validated against pinned HEAD tree, not index. Counts are structural research records, not manually reviewed files or demonstrated behaviors. No ECC implementation copied.','static_inventory':'PASS','semantic_and_runtime_qualification':'PARTIAL'}
    (out/'inventory-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
