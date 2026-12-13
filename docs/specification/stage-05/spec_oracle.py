#!/usr/bin/env python3
"""Frozen specification-fixture oracle, not the product validator or a full JSON Schema engine."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).parent
MAX_BYTES = 1048576
MAX_INT = 9007199254740991
KEYWORDS = {'$schema', '$id', 'title', 'description', '$defs', '$ref', 'type', 'properties', 'required',
            'additionalProperties', 'items', 'minItems', 'maxItems', 'minLength', 'maxLength', 'pattern',
            'minimum', 'maximum', 'enum', 'const', 'anyOf', 'oneOf'}


def require(value, message):
    if not value:
        raise ValueError(message)


def strict_json(raw):
    require(isinstance(raw, bytes) and len(raw) <= MAX_BYTES and not raw.startswith(b'\xef\xbb\xbf'), 'INVALID_INPUT bytes/BOM limit')
    text = raw.decode('utf-8', errors='strict')
    depth, in_string, escaped = 0, False, False
    for char in text:
        if in_string:
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char in '{[':
            depth += 1
            require(depth <= 64, 'INVALID_INPUT nesting limit')
        elif char in '}]':
            depth -= 1
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'INVALID_INPUT duplicate key')
            result[key] = value
        return result
    def no_float(_):
        raise ValueError('INVALID_INPUT non-integer numeric token')
    value = json.loads(text, object_pairs_hook=pairs, parse_float=no_float, parse_constant=no_float)
    def walk(item):
        if isinstance(item, str):
            item.encode('utf-8', errors='strict')
        elif type(item) is int:
            require(abs(item) <= MAX_INT, 'INVALID_INPUT integer range')
        elif isinstance(item, dict):
            for k, v in item.items():
                walk(k)
                walk(v)
        elif isinstance(item, list):
            for v in item:
                walk(v)
    walk(value)
    return value


def canonical(value):
    # Input must first satisfy strict JSON and schema/semantic constraints.
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode('utf-8')
    strict_json(raw)
    return raw


def identity(value):
    return 'sha256:' + hashlib.sha256(canonical(value)).hexdigest()


def registry():
    result = {}
    for name in ('contracts.schema.json', 'ports.schema.json', 'reader-manifest.schema.json', 'acceptance-plan.schema.json'):
        value = strict_json((ROOT / 'schemas' / name).read_bytes())
        result[value['$id']] = value
    return result


def schema_check(schema, schemas, root=None):
    root = schema if root is None else root
    require(isinstance(schema, dict) and set(schema) <= KEYWORDS, 'UNSUPPORTED schema keyword')
    if '$ref' in schema:
        resolve(schema['$ref'], root, schemas)
    for key in ('$defs', 'properties'):
        for child in schema.get(key, {}).values():
            schema_check(child, schemas, root)
    if 'items' in schema:
        schema_check(schema['items'], schemas, root)
    for key in ('anyOf', 'oneOf'):
        for child in schema.get(key, []):
            schema_check(child, schemas, root)
    if 'required' in schema:
        require(len(set(schema['required'])) == len(schema['required']) and set(schema['required']) <= set(schema.get('properties', {})), 'INVALID schema required set')
    if schema.get('type') == 'object':
        require(schema.get('additionalProperties') is False, 'UNSUPPORTED open object')


def resolve(ref, root, schemas):
    base, _, pointer = ref.partition('#')
    target = schemas.get(base) if base else root
    require(target is not None and pointer.startswith('/$defs/'), 'UNSUPPORTED nonlocal schema reference')
    for segment in pointer.split('/')[1:]:
        require(isinstance(target, dict) and segment in target, 'INVALID schema reference')
        target = target[segment]
    return target, schemas.get(base, root)


def check(value, schema, root, schemas):
    require(set(schema) <= KEYWORDS, 'UNSUPPORTED schema keyword')
    if '$ref' in schema:
        resolved, other = resolve(schema['$ref'], root, schemas)
        check(value, resolved, other, schemas)
    for key in ('anyOf', 'oneOf'):
        if key in schema:
            passed = 0
            for child in schema[key]:
                try:
                    check(value, child, root, schemas)
                    passed += 1
                except ValueError:
                    pass
            require(passed >= 1 if key == 'anyOf' else passed == 1, 'INVALID_INPUT schema union')
    typ = schema.get('type')
    kinds = {'object': lambda v: type(v) is dict, 'array': lambda v: type(v) is list,
             'string': lambda v: type(v) is str, 'integer': lambda v: type(v) is int,
             'boolean': lambda v: type(v) is bool, 'null': lambda v: v is None}
    if typ:
        require(typ in kinds and kinds[typ](value), 'INVALID_INPUT exact type')
    if 'enum' in schema:
        require(value in schema['enum'], 'INVALID_INPUT enum')
    if 'const' in schema:
        require(value == schema['const'], 'INVALID_INPUT constant')
    if typ == 'object':
        require(set(schema.get('required', [])) <= set(value), 'INVALID_INPUT missing field')
        require(schema.get('additionalProperties') is False and set(value) <= set(schema['properties']), 'INVALID_INPUT unknown field')
        for key, item in value.items():
            check(item, schema['properties'][key], root, schemas)
    if typ == 'array':
        require(schema.get('minItems', 0) <= len(value) <= schema.get('maxItems', MAX_INT), 'INVALID_INPUT array bound')
        for item in value:
            check(item, schema['items'], root, schemas)
    if typ == 'string':
        require(schema.get('minLength', 0) <= len(value) <= schema.get('maxLength', MAX_INT), 'INVALID_INPUT string bound')
        require('pattern' not in schema or re.search(schema['pattern'], value) is not None, 'INVALID_INPUT string pattern')
    if typ == 'integer':
        require(schema.get('minimum', -MAX_INT) <= value <= schema.get('maximum', MAX_INT), 'INVALID_INPUT integer bound')


EXIT_CODES = {'OK': 0, 'INVALID_INPUT': 2, 'DENIED': 3, 'UNSUPPORTED': 4, 'DRIFT': 5,
              'CONFLICT': 5, 'INCOMPLETE': 6, 'FAILED': 7, 'UNAVAILABLE': 8, 'CANCELLED': 130}


def domain_check(record, schemas=None):
    # These are finite specification assertions, not authentication or product enforcement.
    datetime.strptime(record['created_at'], '%Y-%m-%dT%H:%M:%S.%fZ')
    if record.get('expires_at') is not None:
        datetime.strptime(record['expires_at'], '%Y-%m-%dT%H:%M:%S.%fZ')
    kind = record['record_type']
    if kind == 'Project':
        require(record['record_id'] == record['project_id'], 'INVALID_INPUT project identity')
    if kind == 'Source':
        provenance = record['git_provenance']
        if record['source_kind'] == 'GIT_BLOB':
            require(provenance is not None and record['locator'] and record['observation_scope'] == 'IMMUTABLE_GIT_OBJECT', 'INCOMPLETE Git provenance')
            size = 40 if provenance['object_format'] == 'sha1' else 64
            require(all(len(provenance[k]) == size for k in ('commit_oid','tree_oid','blob_oid')), 'INVALID_INPUT Git object format')
            require(record['repository_revision'] == provenance['commit_oid'], 'DRIFT Git revision')
            path = provenance['path']
            require(not path.startswith('/') and '\\' not in path and all(x not in ('','.','..') for x in path.split('/')) and not any(ord(c)<32 for c in path), 'DENIED Git path')
        else:
            require(provenance is None, 'INVALID_INPUT non-Git provenance')
    if kind == 'Instruction':
        require(record['emitted_count'] <= record['page_count'], 'INVALID_INPUT page count')
        require(record['authority_role'] != 'UNRESOLVED' or record['active_coverage'] != 'COMPLETE_IN_SCOPE', 'INCOMPLETE authority scope')
        require(record['client_delivery'] != 'CONFIRMED' or record['program_read'], 'INCOMPLETE delivery observation')
    if kind == 'Permission' and record['record_class'] == 'REQUEST':
        require(record['decision'] == 'PENDING', 'DENIED request cannot declare grant')
    if kind == 'TokenMeasurement':
        native = ('input_tokens', 'output_tokens', 'cached_input_tokens', 'reasoning_output_tokens')
        estimated = ('estimated_input_tokens', 'estimated_output_tokens')
        if record['measurement_kind'] == 'UNAVAILABLE':
            require(all(record[k] is None for k in native + estimated + ('cost_micros',)), 'INVALID_INPUT unavailable is not zero')
        elif record['measurement_kind'] == 'ESTIMATE':
            require(all(record[k] is None for k in native), 'INVALID_INPUT estimate mislabeled native')
        else:
            require(all(record[k] is None for k in estimated), 'INVALID_INPUT native mislabeled estimate')
        for flag, subset, total in (('cache_is_input_subset', 'cached_input_tokens', 'input_tokens'), ('reasoning_is_output_subset', 'reasoning_output_tokens', 'output_tokens')):
            if record[flag] and record[subset] is not None and record[total] is not None:
                require(record[subset] <= record[total], 'INVALID_INPUT subset exceeds total')
        if record['cost_micros'] is not None:
            require(record['currency'] is not None and record['pricing_version'] is not None, 'INCOMPLETE price provenance')
    if kind == 'BudgetReservation' and record['state'] == 'RESERVED' and record['cost_ceiling_micros'] is not None:
        require(record['usage_observability'] == 'COMPLETE_IN_SCOPE' and record['pricing_version'] is not None and record['enforcement'] == 'CORE_REQUEST_ONLY', 'INCOMPLETE hard spend bound')
    if kind == 'Extension':
        paths = [r['path'] for r in record['resources']]
        require(len(paths) == len(set(paths)), 'CONFLICT duplicate resource')
        require(all(not p.startswith('/') and all(x not in ('', '.', '..') for x in p.split('/')) for p in paths), 'DENIED resource path')
    if kind == 'VerificationResult' and record['independence'] != 'UNVERIFIED':
        require(record['author']['actor_id'] != record['reviewer']['actor_id'], 'INCOMPLETE self review')
    if kind == 'OperationEnvelope':
        for child in record['records']:
            validate_record(child, schemas)
        if record['data_digest'] is not None:
            require(record['data_digest'] == identity({k:record[k] for k in ('records','page','next_cursor')}), 'INVALID_INPUT envelope data digest')
        require(record['exit_code'] == EXIT_CODES[record['outcome']], 'INVALID_INPUT exit mismatch')
        require(record['outcome'] != 'OK' or record['check_status'] == 'PASS', 'INVALID_INPUT success scope')
    if kind == 'Workflow':
        graph = {s['step_id']: s['depends_on'] for s in record['steps']}
        require(len(graph) == len(record['steps']), 'CONFLICT duplicate step')
        visiting, done = set(), set()
        def visit(step):
            require(step in graph and step not in visiting, 'CONFLICT workflow cycle or missing step')
            if step in done:
                return
            visiting.add(step)
            for dep in graph[step]:
                visit(dep)
            visiting.remove(step)
            done.add(step)
        for step in graph:
            visit(step)


def validate_record(record, schemas=None):
    schemas = schemas or registry()
    root = schemas['urn:arexon:contracts:1.0']
    require(type(record) is dict, 'INVALID_INPUT record object')
    require(record.get('record_type') in root['$defs'], 'UNSUPPORTED record type')
    check(record, root['$defs'][record['record_type']], root, schemas)
    domain_check(record, schemas)


def check_git_observation(record, raw, expected_entry):
    """Finite fixture binding assertion; expected_entry must be independently admitted in a product."""
    validate_record(record)
    require(record['source_kind'] == 'GIT_BLOB' and record['git_provenance'] == expected_entry, 'DRIFT Git tree entry')
    require(record['byte_length'] == len(raw) and record['digest'] == 'sha256:'+hashlib.sha256(raw).hexdigest(), 'DRIFT Git bytes')
    blob = b'blob '+str(len(raw)).encode()+b'\0'+raw
    require(hashlib.new(expected_entry['object_format'],blob).hexdigest() == expected_entry['blob_oid'], 'DRIFT Git blob hash')


def validate_manifest(manifest, raw, expected_source):
    schemas=registry();root=schemas['urn:arexon:reader-manifest:1.0']
    check(manifest,root['$defs']['ReaderManifest'],root,schemas)
    require(manifest['source_id']==expected_source['record_id'] and manifest['source_revision']==expected_source['revision'] and manifest['source_digest']==expected_source['digest'], 'DRIFT manifest identity')
    require(manifest['source_byte_length']==len(raw) and manifest['source_digest']=='sha256:'+hashlib.sha256(raw).hexdigest(), 'DRIFT manifest source')
    raw.decode('utf-8',errors='strict')
    position=0
    for ordinal,page in enumerate(manifest['pages']):
        require(page['ordinal']==ordinal and page['offset']==position and 0<page['byte_length']<=manifest['page_bytes'], 'INCOMPLETE page coverage')
        end=position+page['byte_length'];chunk=raw[position:end]
        require(len(chunk)==page['byte_length'] and page['chunk_digest']=='sha256:'+hashlib.sha256(chunk).hexdigest(), 'DRIFT page bytes')
        chunk.decode('utf-8',errors='strict');position=end
    require(position==len(raw), 'INCOMPLETE trailing source')


def validate_acceptance(plan, task, subjects, baseline_task=None):
    schemas=registry();root=schemas['urn:arexon:acceptance-plan:1.0']
    check(plan,root['$defs']['AcceptancePlan'],root,schemas)
    baseline_revision=task['acceptance_baseline_revision']
    require(baseline_revision<=task['revision'] and plan['task_id']==task['record_id'] and plan['task_revision']==baseline_revision, 'DRIFT acceptance task')
    baseline_task = task if baseline_revision==task['revision'] else baseline_task
    require(baseline_task is not None and baseline_task['record_id']==task['record_id'] and baseline_task['revision']==baseline_revision, 'INCOMPLETE acceptance baseline')
    lifecycle_fields={'revision','created_at','state'}
    require({k:v for k,v in task.items() if k not in lifecycle_fields}=={k:v for k,v in baseline_task.items() if k not in lifecycle_fields}, 'DRIFT acceptance semantics')
    selected=[]
    for source_id in sorted(task['source_ids']):
        subject=subjects.get(source_id)
        require(subject is not None and subject['record_type']=='Source', 'INCOMPLETE task source')
        selected.append({k:subject[k] for k in ('record_id','revision','digest')})
    require(plan['source_set_digest']==identity(selected), 'DRIFT acceptance source set')
    ids=[c['check_id'] for c in plan['checks']]
    require(len(set(ids))==len(ids) and set(ids)==set(task['acceptance_ids']), 'INCOMPLETE acceptance set')
    for criterion in plan['checks']:
        subject=subjects.get(criterion['subject_id'])
        require(subject is not None and subject['project_id']==task['project_id'] and subject['revision']==criterion['subject_revision'], 'DRIFT acceptance subject')
        if criterion['kind']=='UTF8_LITERAL_PRESENT':
            require(criterion['literal'] is not None and criterion['expected_digest'] is None, 'INVALID_INPUT literal operands')
        else:
            require(criterion['literal'] is None and criterion['expected_digest'] is not None, 'INVALID_INPUT digest operands')
        required_type='Artifact' if criterion['kind']=='ARTIFACT_SHA256_EQUALS' else 'Source'
        require(subject['record_type']==required_type, 'INVALID_INPUT check subject kind')
