#!/usr/bin/env python3
"""Validate research traceability and frozen specification fixtures; not product qualification."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
from spec_oracle import canonical, registry, schema_check, validate_record, validate_manifest, validate_acceptance, require

ROOT = Path(__file__).parent
REPO = ROOT.parents[2]


def rows(name):
    with (ROOT / name).open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()


def validate():
    manifest = json.loads((ROOT / 'input-manifest.json').read_text())
    base = manifest['accepted_base']
    tree = subprocess.check_output(['git', 'ls-tree', '-r', '-z', base], cwd=REPO).split(b'\0')
    entries = {}
    for item in filter(None, tree):
        meta, path = item.split(b'\t'); mode, kind, blob = meta.decode().split()
        require(kind == 'blob', 'unsupported accepted tree object')
        entries[path.decode()] = (mode, blob)
    require(set(entries) == {r['path'] for r in manifest['files']}, 'input path completeness')
    for record in manifest['files']:
        require(entries[record['path']] == (record['mode'], record['git_blob']), 'input Git identity')
        raw = subprocess.check_output(['git', 'cat-file', 'blob', record['git_blob']], cwd=REPO)
        require(len(raw) == record['bytes'] and hashlib.sha256(raw).hexdigest() == record['sha256'], 'input digest')
    def accepted(path):
        return subprocess.check_output(['git', 'show', base + ':' + path], cwd=REPO).decode()
    arch = 'docs/architecture/system-design/'
    source = list(csv.DictReader(accepted(arch+'requirements-traceability.csv').splitlines()))
    targets = rows('requirements-traceability.csv')
    require(len(targets) == 88 and len({r['capability_id'] for r in targets}) == 88, 'requirement cardinality')
    source_by = {r['capability_id']:r for r in source}
    for row in targets:
        original = source_by[row['capability_id']]
        require(row['accepted_architecture_record_sha256'] == digest(original), 'requirement source hash')
        for target_key, source_key in [('component','owner_component'),('decision','decision'),('cohort','milestone'),('interfaces','interfaces'),('original_acceptance','acceptance_criteria'),('inherited_qualification','inherited_qualification')]:
            require(row[target_key] == original[source_key], 'changed accepted requirement field')
        require(row['implementation'] == 'NOT_RUN' and row['qualification'] == 'PARTIAL', 'qualification inflation')
    for name, count in [('dependency',334),('innovation',28),('package',21)]:
        trace = rows(name+'-traceability.csv')
        original = list(csv.DictReader(accepted(trace[0]['source_file']).splitlines()))
        require(len(trace) == len(original) == count, 'supplemental completeness')
        require(sorted(r['accepted_record_sha256'] for r in trace) == sorted(digest(r) for r in original), 'supplemental exact rows')
    ports = rows('port-contracts.csv')
    original_ports = json.loads(accepted(arch+'interfaces.json'))
    if isinstance(original_ports,dict): original_ports = original_ports['interfaces']
    require(len(ports) == len(original_ports) == 22, 'port cardinality')
    require(sorted(r['accepted_record_sha256'] for r in ports) == sorted(digest(r) for r in original_ports), 'port source identities')
    adrs = rows('adr-adoption.csv')
    orig_adrs = json.loads(accepted(arch+'adr-register.json'))
    if isinstance(orig_adrs,dict): orig_adrs = orig_adrs['decisions']
    require(len(adrs) == len(orig_adrs) == 18, 'ADR cardinality')
    require(sorted(r['accepted_record_sha256'] for r in adrs) == sorted(digest(r) for r in orig_adrs), 'ADR source identities')
    schemas = registry()
    actions = [r['action_id'] for r in json.loads((ROOT/'action-policy.json').read_text())['actions']]
    require(schemas['urn:arexon:contracts:1.0']['$defs']['Permission']['properties']['action']['enum'] == actions, 'action/schema mismatch')
    for schema in schemas.values(): schema_check(schema, schemas)
    records = rows('contract-register.csv')
    fixtures = json.loads((ROOT/'fixtures/valid-records.json').read_text())
    if isinstance(fixtures,dict): fixtures = list(fixtures.values())
    require(len(records) == len(fixtures) == 24, 'record cardinality')
    require(len({r['record_type'] for r in fixtures}) == 24, 'fixture uniqueness')
    for record in fixtures: validate_record(record, schemas)
    fixture_by = {r['record_type']:r for r in fixtures}
    validate_manifest(json.loads((ROOT/'fixtures/reader-manifest.json').read_text()), (ROOT/'fixtures/source.txt').read_bytes(), fixture_by['Source'])
    validate_acceptance(json.loads((ROOT/'fixtures/acceptance-plan.json').read_text()), fixture_by['Task'], {fixture_by['Source']['record_id']:fixture_by['Source']})
    port_schema = schemas['urn:arexon:ports:1.0']['$defs']
    require(set(port_schema) == {r['interface_id'] for r in ports}, 'typed ports coverage')
    for row in ports:
        require(all(row[k] for k in ('authorization','read_set','write_set','commit_point','retry_idempotency','cancellation','deadline','error_contract')), 'effect contract missing')
    backlog = rows('implementation-backlog.csv'); completed = set(); ids = []
    for row in backlog:
        deps = set(filter(None,row['depends_on'].split(';')))
        require(deps <= completed, 'backlog dependency cycle/order')
        completed.add(row['package_id'])
        ids.extend(filter(None,row['candidate_completion_ids'].split(';')))
        require(row['status'] == 'PLANNED_NOT_STARTED', 'implementation claim')
    cohorts = {r['capability_id'] for r in targets if r['cohort'] in ('Foundation','MVP')}
    require(len(backlog) == 8 and len(ids) == len(set(ids)) == 17 and set(ids) == cohorts, 'exact 9+8 backlog closure')
    completion = {cid:row['package_id'] for row in backlog for cid in filter(None,row['candidate_completion_ids'].split(';'))}
    known_contracts = {r['record_type'] for r in records}
    known_ports = {r['interface_id'] for r in ports}
    for row in targets:
        require(set(filter(None,row['contract_types'].split(';'))) <= known_contracts, 'unknown record link')
        require(set(filter(None,row['interfaces'].split(';'))) <= known_ports, 'unknown port link')
        if row['capability_id'] in completion:
            package = completion[row['capability_id']]
            require(row['candidate_completion_package'] == package, 'wrong completion package')
            for dep in filter(None,source_by[row['capability_id']]['source_dependencies'].split(';')):
                require(dep in completion and completion[dep] <= package, 'candidate prerequisite not ready')
        else:
            require(row['candidate_completion_package'] in ('FUTURE_EXTENSION','EXCLUDED'), 'unaccounted future requirement')
    require({r['record_type'] for r in fixtures} == known_contracts, 'record/fixture/register mismatch')
    require(len(rows('cli-commands.csv')) == 13, 'CLI scope')
    profiles = json.loads((ROOT/'execution-profiles.json').read_text())
    require([p['profile'] for p in profiles] == ['ECO','BALANCED','QUALITY','DEEP AUDIT'], 'profile identity')
    require(all(p['mandatory_security_tests_review']=='UNCHANGED' and p['required_review_budgeted_separately'] for p in profiles), 'guard weakening')
    tests = rows('test-plan.csv')
    require(len(tests)==19 and all(r['status']=='NOT_RUN' for r in tests), 'future test status')
    return {'status':'PASS','scope':'Specification traceability and finite fixtures only; product NOT_RUN',
            'accepted_base':base,'accepted_files':len(entries),'record_contracts':24,'typed_ports':22,
            'requirements':88,'dependencies':334,'innovation_lenses':28,'package_families':21,
            'adrs':18,'implementation_packages':8,'foundation_mvp_candidates':17,'planned_test_suites':19}


if __name__ == '__main__':
    print(json.dumps(validate(), indent=2))
