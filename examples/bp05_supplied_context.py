"""Maintainer source-authoring demo with synthetic bytes; not an installed CLI.

The harness reads only owned schemas/fixtures during setup. Core preparation and
paging operate on supplied data. No actual project FILE/state/native admission.
Use the preserved qualified interpreter with -I -S -B, like the source tests.
"""
import copy
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from arexon.contracts.supplied import SuppliedContracts
from arexon.contracts.validation import canonical,identity
from arexon.extensions.metadata import select_bundle
from arexon.context.plan import prepare_context
from arexon.readers.pages import plan_bytes,scope_key,PreparedPages,TranscriptVerifier


def inputs():
    documents={n:(ROOT/'src/arexon/contracts'/n).read_bytes() for n in
        ('contracts.schema.json','acceptance-plan.schema.json','reader-manifest.schema.json')}
    contracts=SuppliedContracts(documents)
    fixture=ROOT/'docs/specification/stage-05/fixtures'
    records={r['record_type']:r for r in json.loads((fixture/'valid-records.json').read_bytes())}
    raw=('Original synthetic instruction. Preserve every page.\r\nZażółć🙂\n'*80).encode()
    source=copy.deepcopy(records['Source']);source.update(locator='instructions.md',digest='sha256:'+hashlib.sha256(raw).hexdigest(),byte_length=len(raw))
    task=copy.deepcopy(records['Task']);task['title']='Prepare an original document task without external actions'
    acceptance=json.loads((fixture/'acceptance-plan.json').read_bytes())
    acceptance['source_set_digest']=identity([{k:source[k] for k in ('record_id','revision','digest')}])
    criteria_artifact=copy.deepcopy(records['Artifact']);criteria_artifact.update(digest=identity(acceptance),byte_length=len(canonical(acceptance)),media_type='application/json')
    extension=copy.deepcopy(records['Extension']);extension['artifact_id']='art-'+'2'*32
    extension['resources']=[dict(path=source['locator'],digest=source['digest'],byte_length=source['byte_length'],kind='GUIDANCE')]
    extension_artifact=copy.deepcopy(records['Artifact']);extension_artifact.update(record_id=extension['artifact_id'],digest=identity(extension),byte_length=len(canonical(extension)),media_type='application/json')
    catalog=dict(extensions=[extension],artifacts=[extension_artifact],skills=[copy.deepcopy(records['Skill'])],agents=[copy.deepcopy(records['Agent'])],sources=[source])
    agent_ids=[catalog['agents'][0]['record_id']]
    bundle=select_bundle(catalog,contracts=contracts,project_id=task['project_id'],agent_ids=agent_ids)
    context=dict(project_id=task['project_id'],source_set_digest=acceptance['source_set_digest'],bundle_digest=bundle['selection_digest'],
        policy_digest='sha256:'+'1'*64,config_digest='sha256:'+'2'*64,client_digest='sha256:'+'3'*64,
        permission_scope_digest='sha256:'+'4'*64,transform_version='pages-v1',session_epoch='synthetic-demo-1')
    key=scope_key(context);manifest=plan_bytes(raw,source_id=source['record_id'],source_revision=1,page_bytes=1024)
    instruction=copy.deepcopy(records['Instruction']);instruction.update(scope_id=key,manifest_artifact_id='art-'+'3'*32,page_bytes=1024,page_count=len(manifest['pages']),plan_digest=identity(manifest))
    artifact=copy.deepcopy(records['Artifact']);artifact.update(record_id=instruction['manifest_artifact_id'],digest=identity(manifest),byte_length=len(canonical(manifest)),media_type='application/json')
    return dict(task=task,acceptance=acceptance,subjects=[source,criteria_artifact],catalog=catalog,
        instruction_inputs=[dict(raw=raw,instruction=instruction,artifact=artifact,manifest=manifest)],contracts=contracts,
        context=context,context_id='ctx-'+'a'*32,expected_scope=key,current_scope=key,agent_ids=agent_ids)


def main():
    values=inputs();prepared=prepare_context(**values);item=values['instruction_inputs'][0]
    pin=identity(item['manifest']);key=prepared['scope_key'];kwargs=dict(expected_plan=pin,expected_scope=key,current_scope=key)
    snapshot=PreparedPages(item['raw'],item['manifest'],**kwargs);verifier=TranscriptVerifier(item['manifest'],**kwargs)
    for frame in snapshot.iter_pages(expected_plan=pin,current_scope=key):verifier.accept(frame,current_scope=key)
    summary=verifier.finish(current_scope=key)
    output=dict(scope='Synthetic supplied-data source demo only',preparation=prepared['preparation'],task_state=prepared['task']['state'],
        plan_digest=prepared['plan_digest'],selected_skills=len(prepared['bundle']['selected_skill_ids']),
        selected_agents=len(prepared['bundle']['selected_agent_ids']),required_instructions=len(prepared['instructions']),
        supplied_pages_verified=summary['page_count'],supplied_transcript=summary['transcript_status'],
        client_delivery=summary['client_delivery'],authority=prepared['current_authority'],telemetry=prepared['telemetry'],
        source_observation=prepared['source_observation'],storage=prepared['storage'])
    print(canonical(output).decode())


if __name__=='__main__':main()
