"""C01 output construction for the implemented BP01 contract only."""
from datetime import datetime, timezone
import hashlib
import json
import uuid

EXIT_CODES = {'OK': 0, 'INVALID_INPUT': 2, 'DENIED': 3, 'UNSUPPORTED': 4,
              'DRIFT': 5, 'CONFLICT': 5, 'INCOMPLETE': 6, 'FAILED': 7,
              'UNAVAILABLE': 8, 'CANCELLED': 130}
MAX_FRAME_BYTES = 1048576


def canonical(value):
    def numbers(item):
        if type(item) is float or type(item) is int and abs(item)>9007199254740991:
            raise ValueError('Non-integer or out-of-range wire number')
        if isinstance(item,dict):
            for key,child in item.items():
                if type(key) is not str:raise ValueError('Wire keys must be strings')
                numbers(child)
        elif isinstance(item,list):
            for child in item:numbers(child)
    numbers(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')


def digest(raw):
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def header(kind, prefix):
    return {'record_type': kind, 'schema_version': '1.0', 'record_id': prefix + uuid.uuid4().hex,
            'project_id': None, 'revision': 1,
            'created_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')}


def envelope(operation, outcome='OK', *, message=None, remedy=None, runtime=None, records=None):
    value = header('OperationEnvelope', 'op-')
    value.update(schema_version='2.0', operation=operation, outcome=outcome,
                 check_status='PASS' if outcome == 'OK' else 'BLOCKED' if outcome in ('DENIED','UNSUPPORTED','INCOMPLETE','UNAVAILABLE') else 'FAIL',
                 scope='BP01 runtime and owned installation only; project/native features are unqualified',
                 exit_code=EXIT_CODES[outcome], record_refs=[], diagnostics=[], page=None,
                 data_digest=None, records=records or [], next_cursor=None, runtime_observation=runtime)
    if runtime is not None:
        event = header('AuditEvent', 'aud-')
        event.update(operation_id=value['record_id'], event='OBSERVED',
                     actor={'actor_id':'arexon:bp01-runtime','role':'OBSERVER','assurance':'SELF_DECLARED','evidence_ids':[]},
                     subject_ids=[], previous_event_id=None, payload_digest=digest(canonical(runtime)), redaction='METADATA_ONLY')
        value['records'].append(event)
        value['record_refs'].append(event['record_id'])
    if message:
        value['diagnostics'].append({'code': outcome, 'scope': operation, 'message': message,
                                     'remedy': remedy or 'Consult the installed BP01 usage guide.',
                                     'status': value['check_status']})
    # Version 2.0 adds runtime_observation to the digest scope.
    value['data_digest'] = digest(canonical({k:value[k] for k in ('records','page','next_cursor','runtime_observation')}))
    return value


def encode(value):
    raw = canonical(value)
    if len(raw) > MAX_FRAME_BYTES:
        raise ValueError('Output frame exceeds the contract limit')
    return raw + b'\n'
