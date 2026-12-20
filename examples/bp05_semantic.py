"""Runnable offline hybrid boundary demo. Synthetic proposal, NOT an AI benchmark.

A real host can use SelectionSession.catalog_page(), ask its existing model for
the closed proposal, then call propose()/prepare(). No API client is installed.
"""
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'examples'))
from arexon.cli.semantic import SelectionSession
from arexon.contracts.validation import canonical,identity
from arexon.readers.pages import TranscriptVerifier
from bp05_mvp_cli import scenario


def run_demo():
    values,packet,sources=scenario();packet['format_version']='2.0'
    skill=packet['catalog']['skills'][0]['record_id'];agent=packet['catalog']['agents'][0]['record_id']
    source=packet['instructions'][0]['source_id']
    packet['requirements']=dict(format_version='2.0',skill_ids=[],agent_ids=[],actions=['metadata.read','source.read'],agent_sources={agent:[source]})
    stages=[dict(stage_id='prepare',query='Prepare supplied metadata and verify its original instruction pages.')]
    session=SelectionSession(values['contracts'],packet,stages,allowed_actions=('metadata.read','source.read'))
    catalog=session.catalog_page()
    proposal=dict(format_version='1.0',snapshot_digest=session.snapshot_digest,revision=1,parent_digest=None,
        stages=[dict(stage_id='prepare',requirements=[dict(requirement_id='metadata',evidence='Prepare supplied metadata',
            skill_ids=[skill],agent_ids=[agent],state='SELECTED',confidence='HIGH',reason='Synthetic boundary demonstration only')])])
    selection=session.propose(proposal);host,receipt=session.prepare(sources);metadata=host.client_metadata()
    delivery=host.client_packet(expected_plan=metadata['plan_digest'],current_scope=metadata['scope_key'])
    verifiers={s['source_id']:TranscriptVerifier(s['manifest'],expected_plan=identity(s['manifest']),expected_scope=metadata['scope_key'],current_scope=metadata['scope_key']) for s in metadata['sources']}
    frames=0;frame_bytes=0
    for frame in delivery.iter_pages(expected_plan=metadata['plan_digest'],current_scope=metadata['scope_key']):
        verifiers[frame['source_id']].accept(frame,current_scope=metadata['scope_key']);frames+=1;frame_bytes+=len(canonical(frame))
    statuses=[v.finish(current_scope=metadata['scope_key'])['transcript_status'] for v in verifiers.values()]
    return dict(scope='Synthetic supplied-source boundary demo; model selection NOT_RUN, native delivery UNKNOWN',
        snapshot=session.snapshot_digest,proposal_digest=selection['proposal_digest'],status=selection['status'],
        available_skills=len(packet['catalog']['skills']),selected_skills=metadata['selected_skills'],
        available_agents=len(packet['catalog']['agents']),selected_agents=metadata['selected_agents'],
        semantic_completeness=receipt['semantic_completeness'],authority=receipt['authority'],
        catalog_bytes=len(canonical(catalog)),proposal_bytes=len(canonical(proposal)),metadata_bytes=len(canonical(metadata)),
        canonical_page_frame_bytes=frame_bytes,pages=frames,transcripts=statuses,
        native_tokens=None,framework_provider_api_requests=0,model_provider_calls='UNAVAILABLE',
        performance=host.performance_report())


if __name__=='__main__':print(json.dumps(run_demo(),indent=2))
