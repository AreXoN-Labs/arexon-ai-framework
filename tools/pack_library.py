#!/usr/bin/env python3
"""Build original native guidance data; no upstream acquisition or executable plugin.

Source Markdown remains canonical in the repository. The delivered profile uses
only lossless JSON assets, so hundreds of instruction files do not expand C09's
executable discovery or its existing128-file ceiling. Run with retained -I -S -B.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import uuid

REPO = Path(__file__).resolve().parents[1]
FIELDS = {'id','kind','domain','description','requires','activation','acceptance',
          'license_expression','authors','origin','design_references','path','digest'}


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode('utf-8')


def pin(raw):
    return 'sha256:'+hashlib.sha256(raw).hexdigest()


def assemble(entries, reader):
    """Pure deterministic packing, validating metadata before any body acquisition."""
    from arexon.library.packed import PackedLibrary
    if type(entries) is not list or not 1 <= len(entries) <= 1024:
        raise ValueError('Bounded original guidance entries required')
    if not all(type(row) is dict and set(row) == FIELDS for row in entries):
        raise ValueError('Original source metadata shape')
    ordered=sorted(entries,key=lambda row:row['id'])
    sources=[dict(row,asset='bundles/part-'+str(index%8).zfill(2)+'.json',byte_length=1) for index,row in enumerate(ordered)]
    empty=encoded(dict(format_version='1.0',entries=[]))
    assets={'bundles/part-'+str(index).zfill(2)+'.json':empty for index in range(8)}
    manifest=dict(format_version='2.0',library_id='arexon-native-v2',license_expression='MIT',entries=sources,
                  assets={path:dict(digest=pin(raw),byte_length=len(raw)) for path,raw in assets.items()})
    # The native parser checks identifiers, paths, rights declarations and graphs
    # before the caller's reader can see a source locator.
    PackedLibrary(encoded(manifest),assets.__getitem__)
    records={path:[] for path in assets}
    for row in sources:
        raw=reader(row['path'])
        if type(raw) is not bytes or not 0 < len(raw) <= 16384 or pin(raw)!=row['digest']:
            raise ValueError('Canonical instruction changed or unavailable')
        row['byte_length']=len(raw)
        records[row['asset']].append(dict(id=row['id'],text=raw.decode('utf-8',errors='strict')))
    assets={path:encoded(dict(format_version='1.0',entries=values)) for path,values in records.items()}
    manifest['assets']={path:dict(digest=pin(raw),byte_length=len(raw)) for path,raw in assets.items()}
    raw=encoded(manifest)
    library=PackedLibrary(raw,assets.__getitem__)
    integrity=library.verify_all()
    return {'catalog-v2.json':raw,**assets},integrity


def write_owned(outputs,destination):
    """Only deterministic known generated files; preserve unrelated contents."""
    from arexon.workflows.operations import OwnedChanges,Change
    expected={'catalog-v2.json'} | {'bundles/part-'+str(index).zfill(2)+'.json' for index in range(8)}
    if type(outputs) is not dict or set(outputs)!=expected or any(type(raw) is not bytes for raw in outputs.values()):
        raise ValueError('Closed generated output set required')
    destination=Path(destination).absolute()
    # Require an existing root. Its original no-follow descriptor anchors even
    # parent creation, avoiding check-then-pathname writes through linked parents.
    with OwnedChanges(str(destination),'library-data-builder') as manager:
        try:os.mkdir('bundles',mode=0o700,dir_fd=manager._fd)
        except FileExistsError:pass
        changes=[]
        for relative,raw in sorted(outputs.items()):
            previous=manager._observe(relative)
            if previous!=raw:changes.append(Change(relative,previous,raw))
        if not changes:return []
        order=[change.path for change in changes if change.path!='catalog-v2.json']
        if any(change.path=='catalog-v2.json' for change in changes):order.append('catalog-v2.json')
        plan=manager.plan('generate-'+uuid.uuid4().hex,changes,publication_order=order)
        result=manager.apply(plan)
        if result['status']!='APPLIED':raise ValueError('Generated data partial; retain owned operation journal for inspection')
        return order


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root',type=Path,default=REPO/'src/arexon/library')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    sys.path.insert(0,str(REPO/'src'))  # Trusted developer data build, never C09 runtime startup.
    from arexon.contracts.validation import strict_json
    from arexon.policies import TrustedOperation,portable_path
    from arexon.readers.snapshot import _read
    from arexon.cli.local import ACTOR,CONFIG,POLICY
    from arexon.contracts.validation import identity
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location('packer_daily',REPO/'tools/daily.py');daily=module_from_spec(spec);spec.loader.exec_module(daily)
    root=args.source_root.absolute()
    def read(path):
        key=('source.read',path,identity({'purpose':'original-library-data-build','path':path}))
        with TrustedOperation(project=daily._catalog_project(root),root=root,actor=ACTOR,grants=[key],host_ceiling=[key],policy_digest=POLICY,config_digest=CONFIG,deadline_ms=30000) as op:
            cap=op.authorize(*key);op.require(cap,*key);raw=_read(op,portable_path(path),1048576 if path=='source-manifest.json' else 16384);op.require(cap,*key)
            return raw
    value=strict_json(read('source-manifest.json'))
    if type(value) is not dict or set(value)!={'format_version','quality','entries'} or value['format_version']!='1.0' or value['quality']!='CONTENT_CANDIDATE_NOT_PARITY_QUALIFIED':
        raise ValueError('Canonical original source manifest required')
    outputs,report=assemble(value['entries'],read)
    changed=write_owned(outputs,args.output)
    print(json.dumps(dict(report,generated_files=len(outputs),changed_files=changed,bytes=sum(map(len,outputs.values())),source_dependencies='NO_ECC_INSTALLATION_OR_EXTERNAL_SKILL_READS')))


if __name__=='__main__':
    main()
