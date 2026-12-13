#!/usr/bin/env python3
"""Validate the approved product denominator and render progress (not qualification)."""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'docs/research/unified-capabilities'
REPORTS=ROOT/'docs/reports'
STATUSES=('NOT_STARTED','IN_PROGRESS','IMPLEMENTED','VERIFIED','PARTIAL','BLOCKED')
PHASES={'Foundation':'Foundation','MVP':'MVP','Alpha':'Alpha','Beta':'Beta',
        'Release Candidate':'RC','Stable 1.0':'Stable','Future Extensions':'Future'}
QUALIFICATIONS=('NOT_RUN','PARTIAL','BLOCKED','FAIL','PASS')


def percentage(count,total):
    return str((Decimal(count)*100/Decimal(total)).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))


def load():
    source=list(csv.DictReader((BASE/'capability-catalog.csv').open(encoding='utf-8',newline='')))
    planned=[r for r in source if r['decision']!='REMOVE']
    assert len(source)==88 and len(planned)==87
    assert [r['capability_id'] for r in source if r['decision']=='REMOVE']==['UCF-087']
    rows=list(csv.DictReader((REPORTS/'capability-progress.csv').open(encoding='utf-8',newline='')))
    assert len(rows)==87 and len({r['capability_id'] for r in rows})==87
    assert [r['capability_id'] for r in rows]==[r['capability_id'] for r in planned]
    for r,s in zip(rows,planned):
        assert r['name']==s['name'] and r['source_milestone']==s['milestone']
        assert r['phase']==PHASES[s['milestone']] and r['status'] in STATUSES
        assert r['qualification_status'] in QUALIFICATIONS
        assert r['acceptance_locator']==f"docs/research/unified-capabilities/capability-catalog.json#/{int(r['capability_id'][4:])-1}/acceptance_criteria"
        assert r['implementation_scope'] and r['qualification_scope'] and r['limitations']
        for locator in filter(None,r['evidence_paths'].split(';')):assert (ROOT/locator).is_file(),locator
        if r['status']=='NOT_STARTED':assert r['qualification_status']=='NOT_RUN'
        if r['status'] in ('IMPLEMENTED','VERIFIED') or r['qualification_status']=='PASS':
            assert r['acceptance_evidence'] and r['independent_review_evidence']
            assert (ROOT/r['acceptance_evidence']).is_file() and (ROOT/r['independent_review_evidence']).is_file()
        if r['status']=='VERIFIED' or r['qualification_status']=='PASS':
            assert r['status']=='VERIFIED' and r['qualification_status']=='PASS'
    return rows


def summaries(rows):
    groups={'Overall':rows,**{phase:[r for r in rows if r['phase']==phase] for phase in PHASES.values()}}
    result={}
    for group,items in groups.items():
        result[group]={'total':len(items),'implementation':{},'qualification':{}}
        for status in STATUSES:
            count=sum(r['status']==status for r in items)
            result[group]['implementation'][status]={'count':count,'percent':percentage(count,len(items))}
        for status in QUALIFICATIONS:
            count=sum(r['qualification_status']==status for r in items)
            result[group]['qualification'][status]={'count':count,'percent':percentage(count,len(items))}
    assert [result[p]['total'] for p in PHASES.values()]==[9,8,32,24,2,1,11]
    return result


def render(rows):
    summary=summaries(rows)
    payload={'format_version':'1.0','package_checkpoint':'BP04_IN_PROGRESS','product_denominator':87,
             'source_catalog_sha256':hashlib.sha256((BASE/'capability-catalog.csv').read_bytes()).hexdigest(),
             'excluded_source_ids':{'UCF-087':'Approved REMOVE; upstream-exclusive commercial branding distribution is outside the planned product.'},
             'rounding':'Two decimal places, half up; sums may differ from 100.00 by rounding.',
             'scope':'Product capability progress only. Structural validation does not qualify behavior; no weighted completion score.',
             'summary':summary,'capabilities':rows}
    lines=['# Product capability progress','',
           '**PARTIAL — BP04 in progress; zero capabilities fully qualified.**', '',
           'The denominator is the87 planned product capabilities from the approved',
           '[catalog](../research/unified-capabilities/capability-catalog.csv). Original',
           'IDs are retained: UCF-087 is the one approved REMOVE entry; UCF-088 remains',
           'included. Tests, contracts, components, aliases and submechanisms add no rows.', '',
           'The [CSV register](capability-progress.csv) is manually maintained; the',
           '[JSON register](capability-progress.json) and these tables are derived by',
           '`python3 -B tools/check_capability_progress.py --write`.', '',
           '## Implementation status','',
           '- NOT_STARTED: no product implementation work attributed to this capability.',
           '- IN_PROGRESS: attributed implementation is under active development/review.',
           '- IMPLEMENTED: all specified behavior coded; mandatory qualification pending.',
           '- VERIFIED: all original acceptance criteria met in explicitly qualified scope, with independent review.',
           '- PARTIAL: a bounded implemented subset exists; original scope remains incomplete.',
           '- BLOCKED: no further attributed implementation can proceed because of a named prerequisite.', '',
           'A blocked platform does not automatically make the whole capability BLOCKED.',
           'Package acceptance does not close a UCF: the approved BP08 integration gate',
           'and the original criteria remain applicable. BP01 closes no UCF. There is',
           'no fabricated aggregate percentage of completion.', '',
           '| Phase | Total | '+' | '.join(STATUSES)+' |',
           '| --- | ---: | '+' | '.join('---:' for _ in STATUSES)+' |']
    for phase,g in summary.items():
        lines.append('| '+phase+' | '+str(g['total'])+' | '+' | '.join(f"{g['implementation'][s]['count']} ({g['implementation'][s]['percent']}%)" for s in STATUSES)+' |')
    lines += ['', '## Functional qualification (separate axis)','',
              'PASS requires full original criteria in declared scope; positive subset tests',
              'and green CI jobs do not qualify an entire capability. NOT_RUN means the',
              'capability was not functionally qualified; it is not a failure or a pass.',
              'BP04 currently remains BLOCKED for acceptance while SQLite policy and',
              'the new integrity finding are resolved; local positive subset evidence is',
              'retained. Percentages use each phase denominator and independent rounding.', '',
              '| Phase | Total | '+' | '.join(QUALIFICATIONS)+' |',
              '| --- | ---: | '+' | '.join('---:' for _ in QUALIFICATIONS)+' |']
    for phase,g in summary.items():
        lines.append('| '+phase+' | '+str(g['total'])+' | '+' | '.join(f"{g['qualification'][s]['count']} ({g['qualification'][s]['percent']}%)" for s in QUALIFICATIONS)+' |')
    lines += ['', '## Update and evidence rules','',
              'Update all87 rows after every implementation package, preserving original',
              'IDs, phase assignments, evidence and unresolved scope. Record only actual',
              'changes; a new test or mechanism cannot create a capability. Evidence paths',
              'point to package reports and original acceptance locators. The validator',
              'checks identity/counts/enums/derived tables, not truth of semantic claims.',
              'Any promotion to IMPLEMENTED or VERIFIED needs explicit full-criteria',
              'evidence and independent review, plus an exact source/artifact/platform',
              'scope. Qualification PASS additionally requires an acceptance record.', '',
              '[BP04 report](bp04.md) · [limitations](foundation-limitations.json) ·',
              '[workflow](../development/workflow.md)', '']
    return json.dumps(payload,indent=2,ensure_ascii=False)+'\n','\n'.join(lines)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--write',action='store_true');args=parser.parse_args()
    rows=load();json_text,markdown=render(rows)
    for name,value in [('capability-progress.json',json_text),('capability-progress.md',markdown)]:
        path=REPORTS/name
        if args.write:path.write_text(value,encoding='utf-8')
        else:assert path.read_text(encoding='utf-8')==value,f'Stale generated {name}'
    print('PASS: 87 original planned IDs, phase denominators and separate progress/qualification summaries; behavior not certified')


if __name__=='__main__':main()
