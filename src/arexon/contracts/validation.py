#!/usr/bin/env python3
"""C01 strict product validator for the frozen AreXoN subset, not full JSON Schema.

Promoted from the project-owned Stage05 oracle with runtime bounds and ingress guards.
No external schema fetch, custom keyword, callback or executable validation.
"""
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


class ContractError(ValueError):
    def __init__(self, code="INVALID_INPUT"):
        self.code = code
        super().__init__(code)


def require(value, message):
    if not value:
        code = message.split()[0]
        raise ContractError(code if code in EXIT_CODES else "INVALID_INPUT")


def _strict_json(raw):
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


def _canonical(value):
    # Strict round-trip also rejects arbitrary Python objects, cycles and floats.
    def walk(item, depth=0):
        require(depth <= 64, 'INVALID_INPUT depth')
        require(type(item) in (dict,list,str,int,bool,type(None)), 'INVALID_INPUT Python type')
        if type(item) is dict:
            for k,v in item.items():
                require(type(k) is str, 'INVALID_INPUT key')
                walk(v, depth+1)
        elif type(item) is list:
            for v in item:walk(v, depth+1)
    walk(value)
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode('utf-8')
    strict_json(raw)
    return raw


def identity(value):
    return 'sha256:' + hashlib.sha256(canonical(value)).hexdigest()


from functools import lru_cache


@lru_cache(maxsize=1)
def registry():
    result = {}
    for name in ('contracts.schema.json', 'ports.schema.json', 'reader-manifest.schema.json', 'acceptance-plan.schema.json', 'output-v2.schema.json', 'output-v3.schema.json'):
        value = strict_json((ROOT / name).read_bytes())
        result[value['$id']] = value
    for value in result.values():schema_check(value,result)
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


def check(value, schema, root, schemas, _depth=0):
    require(_depth <= 96, "INVALID_INPUT schema depth")
    require(set(schema) <= KEYWORDS, 'UNSUPPORTED schema keyword')
    if '$ref' in schema:
        resolved, other = resolve(schema['$ref'], root, schemas)
        check(value, resolved, other, schemas, _depth+1)
    for key in ('anyOf', 'oneOf'):
        if key in schema:
            passed = 0
            for child in schema[key]:
                try:
                    check(value, child, root, schemas, _depth+1)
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
        require(any(type(value) is type(v) and value == v for v in schema['enum']), 'INVALID_INPUT enum')
    if 'const' in schema:
        require(type(value) is type(schema['const']) and value == schema['const'], 'INVALID_INPUT constant')
    if typ == 'object':
        require(set(schema.get('required', [])) <= set(value), 'INVALID_INPUT missing field')
        require(schema.get('additionalProperties') is False and set(value) <= set(schema['properties']), 'INVALID_INPUT unknown field')
        for key, item in value.items():
            check(item, schema['properties'][key], root, schemas, _depth+1)
    if typ == 'array':
        require(schema.get('minItems', 0) <= len(value) <= schema.get('maxItems', MAX_INT), 'INVALID_INPUT array bound')
        for item in value:
            check(item, schema['items'], root, schemas, _depth+1)
    if typ == 'string':
        require(schema.get('minLength', 0) <= len(value) <= schema.get('maxLength', MAX_INT), 'INVALID_INPUT string bound')
        require('pattern' not in schema or re.fullmatch(schema['pattern'], value) is not None, 'INVALID_INPUT string pattern')
    if typ == 'integer':
        require(schema.get('minimum', -MAX_INT) <= value <= schema.get('maximum', MAX_INT), 'INVALID_INPUT integer bound')


EXIT_CODES = {'OK': 0, 'INVALID_INPUT': 2, 'DENIED': 3, 'UNSUPPORTED': 4, 'DRIFT': 5,
              'CONFLICT': 5, 'INCOMPLETE': 6, 'FAILED': 7, 'UNAVAILABLE': 8, 'CANCELLED': 130}


def domain_check(record, schemas=None):
    # Domain validity never authenticates imported claims or creates capabilities.
    utc(record['created_at'])
    if record.get('expires_at') is not None:
        utc(record['expires_at'])
    kind = record['record_type']
    typed_refs = {'source_ids':'src','instruction_source_ids':'src','provenance_source_ids':'src',
                  'required_instruction_ids':'ins','skill_ids':'skl','evidence_ids':'evi'}
    for key,prefix in typed_refs.items():
        if key in record:
            require(all(re.fullmatch(prefix+r'-[0-9a-f]{32}', value) is not None for value in record[key]), 'INVALID_INPUT typed reference')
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
            keys = ('records','page','next_cursor','runtime_observation') if record['schema_version'] == '2.0' else ('records','page','next_cursor')
            if record['schema_version']=='3.0':keys=('records','page','next_cursor','runtime_observation','state_observation')
            require(record['data_digest'] == identity({k:record[k] for k in keys}), 'INVALID_INPUT envelope data digest')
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
    schemas = registry() if schemas is None else schemas
    canonical(record)  # Bound direct Python ingress too, before recursive schema checks.
    root = schemas['urn:arexon:contracts:1.0']
    require(type(record) is dict, 'INVALID_INPUT record object')
    require(record.get('record_type') in root['$defs'], 'UNSUPPORTED record type')
    if record.get('record_type') == 'OperationEnvelope' and record.get('schema_version') == '2.0':
        root = schemas['urn:arexon:bp01:output:2.0']
    if record.get('record_type') == 'OperationEnvelope' and record.get('schema_version') == '3.0':
        root = schemas['urn:arexon:bp04:output:3.0']
    check(record, root['$defs'][record['record_type']], root, schemas)
    domain_check(record, schemas)



def utc(value):
    require(type(value) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{6}Z", value) is not None, 'INVALID_INPUT UTC')
    try:
        datetime.strptime(value, '%Y-%m-%dT%H:%M:%S.%fZ')
    except (ValueError, OverflowError):
        raise ContractError() from None


def strict_json(raw):
    try:
        return _strict_json(raw)
    except (ValueError, TypeError, UnicodeError, RecursionError, OverflowError):
        raise ContractError() from None


def canonical(value):
    try:
        return _canonical(value)
    except (ValueError, TypeError, UnicodeError, RecursionError, OverflowError):
        raise ContractError() from None


def validate_port(port, request):
    canonical(request)
    schemas = registry()
    root = schemas['urn:arexon:ports:1.0']
    require(type(port) is str and port in root['$defs'], 'UNSUPPORTED port')
    check(request, root['$defs'][port], root, schemas)
    for value in request.values():
        if type(value) is dict and 'record_type' in value:
            validate_record(value, schemas)
            if value['project_id'] is not None:
                require(value['project_id'] == request['project_id'], 'DENIED project scope')
    return request


def validate_bytes(record, raw):
    """Bind supplied exact bytes to a typed Source/Artifact, without claiming their origin.

    Callers must acquire bytes through the qualified same-handle reader when provenance
    matters. A matching digest does not authenticate a publisher or authorize an effect.
    """
    validate_record(record)
    require(record['record_type'] in ('Source','Artifact'), 'INVALID_INPUT byte record')
    require(type(raw) is bytes and len(raw)<=268435456, 'INVALID_INPUT raw bytes')
    require(record['byte_length']==len(raw) and record['digest']=='sha256:'+hashlib.sha256(raw).hexdigest(), 'DRIFT byte identity')
    return record
