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
PLATFORMS=('linux','macos','windows')
ECC_STATUSES=('NOT_RUN','PARTIAL','BLOCKED','FAIL')
ALPHA_SCOPES=('SM01_CORE','OPTIONAL_LOCAL','PUBLIC_MACOS_PREREQUISITE','DEFERRED')

CODEX_SCOPE=('NATIVE_BOUNDED','NATIVE_EXPLICIT_ABSENCE','UNKNOWN')
PRACTICAL=('OBSERVED_BOUNDARY','HISTORICAL_BOUNDED','UNKNOWN')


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
    ecc=list(csv.DictReader((REPORTS/'ecc-parity-progress.csv').open(encoding='utf-8',newline='')))
    assert len(ecc)==1644
    for r,s in zip(rows,planned):
        assert r['name']==s['name'] and r['source_milestone']==s['milestone']
        assert r['phase']==PHASES[s['milestone']] and r['status'] in STATUSES
        assert r['qualification_status'] in QUALIFICATIONS
        assert r['alpha_scope'] in ALPHA_SCOPES
        assert r['codex_inheritance'] in CODEX_SCOPE and r['practical_effectiveness'] in PRACTICAL
        assert r['acceptance_locator']==f"docs/research/unified-capabilities/capability-catalog.json#/{int(r['capability_id'][4:])-1}/acceptance_criteria"
        assert r['implementation_scope'] and r['qualification_scope'] and r['limitations']
        for locator in filter(None,r['evidence_paths'].split(';')):assert (ROOT/locator).is_file(),locator
        if r['status']=='NOT_STARTED':assert r['qualification_status']=='NOT_RUN'
        for platform in PLATFORMS:
            assert r['platform_'+platform+'_status'] in QUALIFICATIONS
            if r['status']=='NOT_STARTED':assert r['platform_'+platform+'_status']=='NOT_RUN'
            if r['platform_'+platform+'_status']=='PASS':
                assert r['acceptance_evidence'] and r['independent_review_evidence']
                assert (ROOT/r['acceptance_evidence']).is_file() and (ROOT/r['independent_review_evidence']).is_file()
        assert r['platform_scope']
        for locator in filter(None,r['platform_evidence_paths'].split(';')):assert (ROOT/locator).is_file(),locator
        associated=[e for e in ecc if r['capability_id'] in e['arexon_capability_ids'].split(';')]
        assert int(r['ecc_source_records'])==len(associated)
        statuses={e['parity_status'] for e in associated}
        expected='FAIL' if 'FAIL' in statuses else 'BLOCKED' if 'BLOCKED' in statuses else 'PARTIAL' if 'PARTIAL' in statuses else 'NOT_RUN'
        assert r['ecc_parity_status'] in ECC_STATUSES and r['ecc_parity_status']==expected
        assert r['ecc_evidence_path']=='docs/reports/ecc-parity-progress.csv'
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
        result[group]={'total':len(items),'implementation':{},'qualification':{},'platform_qualification':{},'ecc_parity':{}}
        for status in STATUSES:
            count=sum(r['status']==status for r in items)
            result[group]['implementation'][status]={'count':count,'percent':percentage(count,len(items))}
        for status in QUALIFICATIONS:
            count=sum(r['qualification_status']==status for r in items)
            result[group]['qualification'][status]={'count':count,'percent':percentage(count,len(items))}
        for platform in PLATFORMS:
            result[group]['platform_qualification'][platform]={}
            for status in QUALIFICATIONS:
                count=sum(r['platform_'+platform+'_status']==status for r in items)
                result[group]['platform_qualification'][platform][status]={'count':count,'percent':percentage(count,len(items))}
        for status in ECC_STATUSES:
            count=sum(r['ecc_parity_status']==status for r in items)
            result[group]['ecc_parity'][status]={'count':count,'percent':percentage(count,len(items))}
    assert [result[p]['total'] for p in PHASES.values()]==[9,8,32,24,2,1,11]
    return result


def render(rows):
    summary=summaries(rows)
    payload={'format_version':'1.1','package_checkpoint':'DAILY_CODEX_LOCAL','product_denominator':87,
             'source_catalog_sha256':hashlib.sha256((BASE/'capability-catalog.csv').read_bytes()).hexdigest(),
             'source_ecc_ledger_sha256':hashlib.sha256((REPORTS/'ecc-parity-progress.csv').read_bytes()).hexdigest(),
             'excluded_source_ids':{'UCF-087':'Approved REMOVE; upstream-exclusive commercial branding distribution is outside the planned product.'},
             'rounding':'Two decimal places, half up; sums may differ from 100.00 by rounding.',
             'scope':'Product capability progress only. Structural validation does not qualify behavior; no weighted completion score.',
             'alpha_scope_counts':{scope:sum(row['alpha_scope']==scope for row in rows) for scope in ALPHA_SCOPES},
             'practical_counts':{scope:sum(row['practical_effectiveness']==scope for row in rows) for scope in PRACTICAL},
             'summary':summary,'capabilities':rows}
    lines=['# Product capability progress','',
           '**Trusted local macOS Alpha candidate. Original full-capability criteria remain tracked separately.**', '',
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
    lines += ['', '## Alpha scope', '',
              '- SM01_CORE covers the bounded installation, guidance, integrity and assurance needed for the local candidate.',
              '- OPTIONAL_LOCAL provides opt-in behavior in the supported local scope.',
              '- PUBLIC_MACOS_PREREQUISITE tracks the outstanding public macOS delivery scope.',
              '- DEFERRED rows can mature after this local candidate.', '',
              '| Scope | Count |', '| --- | ---: |']
    lines.extend(f"| {key} | {count} |" for key, count in payload['alpha_scope_counts'].items())
    lines += ['', 'The CSV and JSON identify native inheritance and observed practical behavior',
              'on separate axes. `OBSERVED_BOUNDARY` refers to an actual supported',
              'slice. `HISTORICAL_BOUNDED` references earlier evidence. `UNKNOWN`',
              'means practical effectiveness lacks sufficient evidence.', '']
    lines += ['', '## Functional qualification (separate axis)','',
              'PASS requires full original criteria in declared scope; positive subset tests',
              'and green CI jobs do not qualify an entire capability. NOT_RUN means the',
              'capability was not functionally qualified; it is not a failure or a pass.',
              'SM-01 admits the tested trusted local macOS assisted subset;',
              'global/native/platform qualification remains PARTIAL/HOLD and FS-P03-B BLOCKED.',
              'Percentages use each phase denominator and independent rounding.', '',
              '| Phase | Total | '+' | '.join(QUALIFICATIONS)+' |',
              '| --- | ---: | '+' | '.join('---:' for _ in QUALIFICATIONS)+' |']
    for phase,g in summary.items():
        lines.append('| '+phase+' | '+str(g['total'])+' | '+' | '.join(f"{g['qualification'][s]['count']} ({g['qualification'][s]['percent']}%)" for s in QUALIFICATIONS)+' |')
    lines += ['', '## Platform qualification (separate axis)','',
              'Each platform status covers only the bounded source/package observations',
              'listed per original ID. No full capability or platform support is claimed.',
              'Windows NTFS state and pinned SQLite 3.55.0 have scoped BP04 evidence.',
              'See the [public verification record](public-status.md#tests-and-performance)',
              'for the integrated hosted gate and remaining platform regressions.', '']
    for platform in PLATFORMS:
        lines += ['### '+platform, '', '| Phase | Total | '+' | '.join(QUALIFICATIONS)+' |',
                  '| --- | ---: | '+' | '.join('---:' for _ in QUALIFICATIONS)+' |']
        for phase,g in summary.items():
            lines.append('| '+phase+' | '+str(g['total'])+' | '+' | '.join(f"{g['platform_qualification'][platform][s]['count']} ({g['platform_qualification'][platform][s]['percent']}%)" for s in QUALIFICATIONS)+' |')
        lines.append('')
    lines += ['## ECC parity (separate axis)', '',
              'The1644-entry [ECC ledger](ecc-parity-progress.csv) is the source of each',
              'capability association count and parity status. Many-to-many source counts',
              'are not additional product features and must not be summed as unique rows.',
              'All87 capability associations currently remain NOT_RUN for parity; zero',
              'qualified routes or accepted exclusions. The Stable1.0 gate is BLOCKED.', '',
              '| Phase | Total | '+' | '.join(ECC_STATUSES)+' |',
              '| --- | ---: | '+' | '.join('---:' for _ in ECC_STATUSES)+' |']
    for phase,g in summary.items():
        lines.append('| '+phase+' | '+str(g['total'])+' | '+' | '.join(f"{g['ecc_parity'][s]['count']} ({g['ecc_parity'][s]['percent']}%)" for s in ECC_STATUSES)+' |')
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
