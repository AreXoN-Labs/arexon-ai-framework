#!/usr/bin/env python3
"""Validate architecture research registers against accepted Git objects; no runtime qualification."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess

BASE = 'd895ffa49f9241dfe69c4b35665703df87e4f204'
SOURCE = 'docs/research/unified-capabilities/'
CSV = ('requirements-traceability.csv', 'dependency-allocation.csv', 'innovation-allocation.csv',
       'package-allocation.csv', 'compatibility-allocation.csv', 'foundation-mvp-plan.csv',
       'acceptance-test-plan.csv', 'owner-area-allocation.csv', 'owner-scope-register.csv',
       'evidence-register.csv')
JSON = ('input-manifest.json', 'components.json', 'interfaces.json', 'adr-register.json', 'summary.json')


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()


def collect(repo):
    files, content = [], {}
    entries = subprocess.check_output(['git', 'ls-tree', '-rz', '--full-tree', BASE], cwd=repo)
    for entry in entries.split(b'\0'):
        if not entry:
            continue
        meta, rawpath = entry.split(b'\t')
        mode, kind, oid = meta.decode().split()
        path = rawpath.decode()
        require(kind == 'blob', 'Unsupported accepted Git object')
        data = subprocess.check_output(['git', 'show', BASE + ':' + path], cwd=repo)
        require(hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest() == oid, 'Git blob mismatch')
        files.append(dict(path=path, git_blob=oid, sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), mode=mode))
        content[path] = data
    def readcsv(name):
        return list(csv.DictReader(io.StringIO(content[SOURCE + name].decode(), newline='')))
    source = {'files': files, 'catalog': json.loads(content[SOURCE + 'capability-catalog.json']),
              'dependencies': readcsv('dependency-analysis.csv'), 'innovations': readcsv('arexon-innovation-candidates.csv'),
              'packages': readcsv('skill-agent-package-proposal.csv'), 'compatibility': readcsv('compatibility-matrix.csv')}
    return source


def load(root):
    csv.field_size_limit(16 * 1024 * 1024)
    data = {n: json.loads((root / n).read_text()) for n in JSON}
    for name in CSV:
        with (root / name).open(newline='') as handle:
            data[name] = list(csv.DictReader(handle))
    return data


def unique(rows, key, label):
    index = {r[key]: r for r in rows}
    require(len(index) == len(rows), 'Duplicate ' + label)
    return index


def validate(data, source):
    manifest, summary = data['input-manifest.json'], data['summary.json']
    require(manifest['accepted_base'] == BASE and summary['accepted_base'] == BASE, 'Wrong accepted revision')
    require(manifest['files'] == source['files'], 'Accepted input identity mismatch')
    require(manifest['file_count'] == len(source['files']) and manifest['bytes'] == sum(f['bytes'] for f in source['files']), 'Input denominator mismatch')
    components = unique(data['components.json'], 'component_id', 'component')
    ports = unique(data['interfaces.json'], 'interface_id', 'interface')
    adrs = unique(data['adr-register.json'], 'adr_id', 'ADR')
    evidence = unique(data['evidence-register.csv'], 'evidence_id', 'evidence')
    catalog = {c['capability_id']: c for c in source['catalog']}
    trace = unique(data['requirements-traceability.csv'], 'capability_id', 'target')
    require(set(trace) == set(catalog), 'Target allocation omission')
    for row in trace.values():
        cap = catalog[row['capability_id']]
        require(row['accepted_revision'] == BASE and row['accepted_record_sha256'] == digest(cap), 'Target source identity mismatch')
        for dest, key in (('decision', 'decision'), ('milestone', 'milestone'),
                          ('inherited_qualification', 'qualification'), ('target_execution', 'target_execution'),
                          ('required_permissions', 'required_permissions')):
            require(row[dest] == cap[key], 'Inherited target contract changed')
        require(json.loads(row['acceptance_criteria']) == cap['acceptance_criteria'], 'Acceptance criteria lost')
        require(row['source_dependencies'].split(';') == cap['dependencies'] if cap['dependencies'] else row['source_dependencies'] == '', 'Accepted prerequisites changed')
        require(row['owner_component'] in components, 'Unknown target owner')
        expected_owners = sorted({trace[dep]['owner_component'] for dep in cap['dependencies']} - {row['owner_component']})
        require(row['prerequisite_owner_components'] == ';'.join(expected_owners), 'Prerequisite owner allocation mismatch')
        require(row['architecture_disposition'] in ('CORE_CONTRACT', 'OPTIONAL_INTEGRATION', 'FUTURE_EXTENSION', 'EXCLUDED'), 'Unknown architecture disposition')
        require((row['architecture_disposition'] == 'EXCLUDED') == (cap['decision'] == 'REMOVE'), 'Unjustified architecture exclusion')
        require(row['design_qualification'] == 'PARTIAL' and row['design_status'] == 'PROPOSED', 'Design qualification promoted')
        require(bool(row['rationale'].strip()), 'Missing allocation rationale')
        require(all(p in ports and ports[p]['owner'] == row['owner_component'] for p in row['interfaces'].split(';')), 'Target interface owner mismatch')
        require(all(a in adrs for a in row['adrs'].split(';')), 'Unknown target ADR')
    for row in ports.values():
        require(row['owner'] in components, 'Unknown interface owner')
        require(set(row['consumers']) <= set(components), 'Unknown interface consumer')
        require(row['execution'] == 'NOT_RUN' and row['qualification'] == 'PARTIAL', 'Interface runtime promoted')
    graph = {cid: c['static_imports'] for cid, c in components.items()}
    active, done = set(), set()
    def visit(cid):
        require(cid not in active, 'Component import cycle')
        if cid in done:
            return
        active.add(cid)
        for dep in graph[cid]:
            require(dep in components, 'Unknown static component import')
            visit(dep)
        active.remove(cid)
        done.add(cid)
    for cid in components:
        visit(cid)
    for c in components.values():
        require(c['runtime'] == 'NOT_RUN' and c['design_status'] == 'PROPOSED' and c['qualification'] == 'PARTIAL', 'Component runtime promoted')
    deps = data['dependency-allocation.csv']
    actual = {(r['capability_id'], r['requires']): r for r in deps}
    expected = {(r['capability_id'], r['requires']): r for r in source['dependencies']}
    require(len(actual) == len(deps) and set(actual) == set(expected), 'Dependency allocation omission')
    for pair, row in actual.items():
        require(row['accepted_record_sha256'] == digest(expected[pair]), 'Dependency source identity mismatch')
        require(row['consumer_component'] == trace[pair[0]]['owner_component'] and row['prerequisite_component'] == trace[pair[1]]['owner_component'], 'Dependency owner mismatch')
        require(row['source_status'] == expected[pair]['status'], 'Dependency qualification changed')
    for file, key, sourcekey, rows in (
        ('innovation-allocation.csv', 'research_area', 'research_area', source['innovations']),
        ('package-allocation.csv', 'package_id', 'package_id', source['packages'])):
        mapped = unique(data[file], key, key)
        require(set(mapped) == {r[sourcekey] for r in rows}, 'Supplemental allocation omission')
        for src in rows:
            row = mapped[src[sourcekey]]
            require(row['accepted_record_sha256'] == digest(src), 'Supplemental source identity mismatch')
            require(row['execution'] == 'NOT_RUN', 'Supplemental runtime promoted')
            if key == 'package_id':
                require(row['source_status'] == src['status'] and row['activation'] == 'ON_DEMAND_ONLY', 'Package scope or activation changed')
            else:
                require(row['source_capability_ids'] == src['capability_ids'], 'Innovation requirements lost')
    compat = data['compatibility-allocation.csv']
    require(len(compat) == len(source['compatibility']) and {r['accepted_record_sha256'] for r in compat} == {digest(r) for r in source['compatibility']}, 'Compatibility allocation omission')
    for row in compat:
        require(digest(json.loads(row['source_record'])) == row['accepted_record_sha256'], 'Compatibility source boundary changed')
        require(row['compatibility'] == 'NOT_RUN', 'Native compatibility promoted')
    plan = data['foundation-mvp-plan.csv']
    chosen = {cid: cap for cid, cap in catalog.items() if cap['milestone'] in ('Foundation', 'MVP')}
    require(len(plan) == len(chosen) and {r['capability_id'] for r in plan} == set(chosen), 'Foundation or MVP omitted')
    seen = set()
    for i, row in enumerate(plan, 1):
        cap = chosen[row['capability_id']]
        require(int(row['order']) == i and set(cap['dependencies']) <= seen, 'Invalid implementation prerequisite order')
        require(row['cohort'] == cap['milestone'] and row['owner'] == trace[row['capability_id']]['owner_component'], 'Foundation MVP contract mismatch')
        require(row['acceptance'] == cap['acceptance_criteria'][0] and row['execution'] == 'NOT_RUN', 'Foundation MVP acceptance promoted or lost')
        seen.add(row['capability_id'])
    tests = unique(data['acceptance-test-plan.csv'], 'capability_id', 'acceptance test target')
    require(set(tests) == set(catalog), 'Acceptance plan omission')
    for cid, row in tests.items():
        require(row['positive'] == catalog[cid]['acceptance_criteria'][0] and row['status'] == 'NOT_RUN', 'Acceptance test falsely qualified')
        require(row['test_case_id'] == trace[cid]['test_case_id'], 'Acceptance locator mismatch')
    for adr in adrs.values():
        require(adr['status'] == 'PROPOSED' and set(adr['evidence_ids']) <= set(evidence), 'ADR scope or evidence invalid')
    require(len(unique(data['owner-area-allocation.csv'], 'area', 'owner area')) == 30, 'Owner area omission')
    require({int(r['section']) for r in data['owner-scope-register.csv']} == set(range(1, 19)), 'Owner scope omission')
    expected_counts = dict(input_files=len(source['files']), components=len(components), interfaces=len(ports),
                           architecture_adrs=len(adrs), catalog_entries=len(catalog), requirement_dependencies=len(deps),
                           innovation_lenses=len(source['innovations']), package_families=len(source['packages']), compatibility_cells=len(compat))
    for key, count in expected_counts.items():
        require(summary[key] == count, 'Summary count mismatch')
    require(summary['overall'] == 'PARTIAL' and all(summary[k] == 'NOT_RUN' for k in ('architecture_approved', 'production_implementation', 'runtime_qualification', 'benchmarks')), 'Architecture or runtime status promoted')
    return dict(status='PASS', scope='Frozen public inputs, complete typed allocations, retained target criteria/statuses and declared planning consistency',
                counts=expected_counts, semantic_design='PARTIAL', runtime='NOT_RUN', limitation='Structural consistency cannot prove architecture semantics, security, feasibility, durability, rights or efficiency.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument('--data-dir', type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    try:
        result = validate(load(args.data_dir), collect(args.repo))
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, 'Architecture validation FAIL: ' + str(error) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
