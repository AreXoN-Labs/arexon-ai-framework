#!/usr/bin/env python3
"""Original declared dependency/license inventory, without installing packages.
Use --source PINNED_CHECKOUT --output OUTPUT_OUTSIDE_SOURCE (Python 3.11+).
Manifest bytes are verified against pinned HEAD blobs, not index or HEAD alone.
"""
import argparse,csv,json,re,tomllib
from pathlib import Path
from reproduce_inventory import PIN,BASE,git,tracked_tree,read_pinned_blob

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();s=a.source.resolve();o=a.output.resolve()
    if git(s,'rev-parse','HEAD')!=PIN:raise SystemExit('Wrong source revision')
    if o==s or s in o.parents:raise SystemExit('Output must be outside source')
    oids={p:oid for mode,oid,p in tracked_tree(s)};cache={};rows=[];licenses=[]
    def text(p):
        if p not in cache:cache[p]=read_pinned_blob(s,p,oids[p]).decode('utf-8')
        return cache[p]
    def add(ecosystem,path,name,version,license='UNRESOLVED',integrity='',scope='runtime',engine=''):
        rows.append({'ecosystem':ecosystem,'path':path,'name':name,'version':version,'license':license,'license_evidence':'Declared source/lock metadata; distribution notices and full license text not independently verified','integrity':integrity,'runtime_or_dev':scope,'engine':engine,'source':BASE+path})
    for path in oids:
        f=Path(path)
        if path=='package-lock.json':
            for name,v in json.loads(text(path)).get('packages',{}).items():
                if name:add('npm-lock',path,v.get('name',name.rsplit('node_modules/',1)[-1]),v.get('version',''),v.get('license','UNDECLARED'),v.get('integrity',''),'dev' if v.get('dev') else 'runtime/transitive',json.dumps(v.get('engines',{}),sort_keys=True))
        elif path.endswith('package.json'):
            d=json.loads(text(path))
            for group in ['dependencies','devDependencies','peerDependencies','optionalDependencies']:
                for name,version in d.get(group,{}).items():add('npm-manifest',path,name,version,scope=group,engine=json.dumps(d.get('engines',{}),sort_keys=True))
        elif path.endswith('pyproject.toml'):
            d=tomllib.loads(text(path));project=d.get('project',{})
            for value in project.get('dependencies',[]):add('python-manifest',path,value,'manifest range',engine=project.get('requires-python',''))
            for group,values in project.get('optional-dependencies',{}).items():
                for value in values:add('python-manifest',path,value,'manifest range',scope='optional:'+group,engine=project.get('requires-python',''))
            for value in d.get('build-system',{}).get('requires',[]):add('python-build',path,value,'manifest range',scope='build-system.requires')
            for group,values in d.get('dependency-groups',{}).items():
                for value in values:add('python-dependency-group',path,json.dumps(value) if isinstance(value,dict) else value,'declared constraint',scope='dependency-group:'+group)
        elif path.endswith('Cargo.toml'):
            d=tomllib.loads(text(path))
            for group in ['dependencies','dev-dependencies','build-dependencies']:
                for name,version in d.get(group,{}).items():add('cargo-manifest',path,name,json.dumps(version),scope=group,engine='Rust edition '+d['package']['edition'])
            for target,config in d.get('target',{}).items():
                for group in ['dependencies','dev-dependencies','build-dependencies']:
                    for name,version in config.get(group,{}).items():add('cargo-manifest',path,name,json.dumps(version),scope=target+':'+group,engine='Rust edition '+d['package']['edition'])
        elif path.endswith('Cargo.lock'):
            for d in tomllib.loads(text(path)).get('package',[]):add('cargo-lock',path,d['name'],d['version'],integrity=d.get('checksum',''),scope='locked dependency; feature/platform activation varies')
        elif f.name.startswith('requirements') and f.suffix=='.txt':
            for line in text(path).splitlines():
                line=line.strip()
                if line and not line.startswith('#'):add('python-requirements',path,line,'declared constraint',scope='requirements file; see activation')
        if f.name in ['LICENSE','COPYING','NOTICE']:licenses.append({'path':path,'declaration':'MIT' if 'MIT License' in text(path) else 'Inspect source','source':BASE+path,'scope':'Local license file; nearest-path applicability requires context'})
        if path.endswith('/SKILL.md'):
            m=re.search(r'^license:\s*(.+)',text(path),re.M)
            if m:licenses.append({'path':path,'declaration':m.group(1).strip(),'source':BASE+path+'#L'+str(text(path)[:m.start()].count('\n')+1),'scope':'Skill frontmatter, including adapter/translation copies; not legal determination'})
    o.mkdir(parents=True,exist_ok=True)
    for name,data in [('dependency-register.csv',rows),('component-license-declarations.csv',licenses)]:
        with (o/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=data[0],lineterminator="\n");w.writeheader();w.writerows(data)
    print(json.dumps({'dependency_records':len(rows),'license_declarations':len(licenses)},indent=2))
if __name__=='__main__':main()
