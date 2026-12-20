"""Bounded trusted-host model/client contracts; no transport or model is started.

Only code supplied in RegisteredHost can execute. Requests/results are untrusted
scope data, never C02 grants. The caller owns current project admission, platform
permissions, source acquisition and actual provider/adapter qualification.
NativeCodexRequests creates protocol data and checks supplied wire receipts; it
is not an AppServer transport or proof of context delivery/model execution.
"""
from copy import deepcopy
import hashlib
import re
from threading import RLock
import time

from arexon import __version__
from arexon.cli.models import normalize, select, ModelCatalogError
from arexon.contracts.validation import (ContractError, MAX_INT, canonical,
                                        strict_json, schema_check, check)
from arexon.workflows.engine import Cancellation


class HostError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _need(value, code='INVALID_REQUEST'):
    if not value:
        raise HostError(code)


def _name(value):
    _need(type(value) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}', value) is not None)


def _pin(value):
    _need(type(value) is str and re.fullmatch(r'sha256:[0-9a-f]{64}', value) is not None)


def _bound(value, maximum, minimum=1):
    _need(type(value) is int and minimum <= value <= maximum)
    return value


def _copy(value):
    return strict_json(canonical(value))


def _schema(value):
    """Explicit strict subset of the existing C01 validator, not full JSON Schema.

    No regex, refs, unions, numeric floats, implicit/open types or executable
    keywords. C01 remains the only instance validator/parser. Bounds on both
    schema and instance keep tree validation finite without external resolvers.
    """
    try:
        raw = canonical(value)
        _need(len(raw) <= 16384, 'SCHEMA_LIMIT')
        schema = strict_json(raw)
        todo = [(schema, 0)]
        nodes = 0
        common = {'type','enum','const','title','description','$schema','$id'}
        per_type = {'object':{'properties','required','additionalProperties'},
                    'array':{'items','minItems','maxItems'},
                    'string':{'minLength','maxLength'},
                    'integer':{'minimum','maximum'},'boolean':set(),'null':set()}
        while todo:
            item, depth = todo.pop();nodes += 1
            _need(nodes <= 128 and depth <= 16, 'SCHEMA_LIMIT')
            _need(type(item) is dict and type(item.get('type')) is str and item['type'] in per_type, 'UNSUPPORTED_SCHEMA')
            typ = item['type']
            _need(set(item) <= common | per_type[typ], 'UNSUPPORTED_SCHEMA')
            for field in ('title','description','$schema','$id'):
                _need(field not in item or type(item[field]) is str and len(item[field]) <= 2048, 'UNSUPPORTED_SCHEMA')
            if 'enum' in item:
                _need(type(item['enum']) is list and 1 <= len(item['enum']) <= 64, 'UNSUPPORTED_SCHEMA')
            if typ == 'object':
                properties = item.get('properties')
                required = item.get('required', [])
                _need(type(properties) is dict and len(properties) <= 64 and item.get('additionalProperties') is False, 'UNSUPPORTED_SCHEMA')
                _need(type(required) is list and all(type(k) is str for k in required) and len(required) == len(set(required)) and set(required) <= properties.keys(), 'UNSUPPORTED_SCHEMA')
                _need(all(len(k) <= 128 and k.isprintable() for k in properties), 'UNSUPPORTED_SCHEMA')
                todo.extend((child,depth+1) for child in properties.values())
            elif typ == 'array':
                _need(type(item.get('items')) is dict, 'UNSUPPORTED_SCHEMA')
                todo.append((item['items'],depth+1))
            pairs = {'array':('minItems','maxItems',0,4096),'string':('minLength','maxLength',0,1048576),'integer':('minimum','maximum',-MAX_INT,MAX_INT)}
            if typ in pairs:
                low,high,minimum,maximum = pairs[typ]
                for key in (low,high):
                    _need(key not in item or type(item[key]) is int and minimum <= item[key] <= maximum, 'UNSUPPORTED_SCHEMA')
                _need(item.get(low,minimum) <= item.get(high,maximum), 'UNSUPPORTED_SCHEMA')
        schema_check(schema,{})
        return schema
    except HostError:
        raise
    except (ValueError,TypeError,KeyError,RecursionError):
        raise HostError('UNSUPPORTED_SCHEMA') from None


class StructuredReply:
    """Ordered byte chunks, UTF-8/JSON/schema validation; never semantic truth.

    C01 is integer-only: decimal/exponent/NaN/Infinity tokens are rejected as
    MALFORMED_REPLY, never rounded. UTF-8 code points may cross chunk boundaries.
    "$schema"/"$id" are annotations only; no external resource is resolved.
    """
    def __init__(self, schema, *, max_bytes=65536, max_chunks=256):
        self._schema = _schema(schema)
        self._maximum = _bound(max_bytes,1048576)
        self._chunks = _bound(max_chunks,4096)
        self._data = bytearray();self._sequence = 0;self._state = 'OPEN'

    def feed(self, chunk, *, sequence):
        try:
            _need(self._state == 'OPEN','CLOSED_REPLY')
            _need(type(sequence) is int and sequence == self._sequence,'CHUNK_SEQUENCE')
            _need(type(chunk) is bytes,'INVALID_CHUNK')
            _need(self._sequence < self._chunks and len(self._data)+len(chunk) <= self._maximum,'REPLY_LIMIT')
            self._data.extend(chunk);self._sequence += 1
        except HostError:
            self._state = 'FAILED';self._data.clear()
            raise

    def finish(self):
        _need(self._state == 'OPEN','CLOSED_REPLY')
        try:
            raw = bytes(self._data)
            value = strict_json(raw)
            todo = [value];count = 0
            while todo:
                node = todo.pop();count += 1
                _need(count <= 4096,'REPLY_LIMIT')
                if type(node) is dict:todo.extend(node.values())
                elif type(node) is list:todo.extend(node)
            check(value,self._schema,self._schema,{})
            self._state = 'DONE'
            return dict(value=value,raw_digest='sha256:'+hashlib.sha256(raw).hexdigest(),
                        bytes_received=len(raw),chunks_received=self._sequence,
                        schema_digest='sha256:'+hashlib.sha256(canonical(self._schema)).hexdigest(),
                        syntax='VALID_SUPPORTED_C01_SUBSET',semantic_correctness='NOT_EVALUATED',
                        authority='UNTRUSTED_DATA_NO_GRANTS')
        except HostError:
            self._state = 'FAILED';raise
        except (ValueError,TypeError,KeyError,RecursionError):
            self._state = 'FAILED';raise HostError('MALFORMED_REPLY') from None
        finally:
            self._data.clear()


class RegisteredHost:
    """Host-code registration only. Qualified usage is a host attestation, not auth."""
    def __init__(self, callback, model_rows, *, usage_qualified=False, qualification_evidence=()):
        _need(callable(callback) and type(usage_qualified) is bool)
        _need(type(qualification_evidence) is tuple and len(qualification_evidence) <= 16 and
              all(type(x) is str and 0 < len(x) <= 1024 for x in qualification_evidence))
        _need(not usage_qualified or bool(qualification_evidence),'UNAVAILABLE')
        self._callback = callback
        self._catalog = normalize(model_rows)
        self._usage_qualified = usage_qualified
        self._evidence = qualification_evidence

    def __reduce__(self):
        raise TypeError('Host callback registration is never imported authority')


def _usage(value):
    if value is None:return None
    keys = {'input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens'}
    _need(type(value) is dict and set(value) == keys,'INVALID_USAGE')
    _need(all(v is None or type(v) is int and 0 <= v <= MAX_INT for v in value.values()),'INVALID_USAGE')
    for subset,total in (('cached_input_tokens','input_tokens'),('reasoning_output_tokens','output_tokens')):
        _need(value[subset] is None or value[total] is None or value[subset] <= value[total],'INVALID_USAGE')
    return dict(value)


def _session_scope(request):
    # Prompt text may evolve within one task. It cannot stand in for the exact
    # admitted task/context/model/settings scope of a history-bearing session.
    return (request['project_id'],request['task_id'],request['context_digest'],
            request['provider'],request['model'],request['reasoning'],
            tuple(sorted(request['required_capabilities'])))


class HostBridge:
    """One explicit registered callback per invocation; no retry or fallback.

    Callback signature is (detached_request_dict, cooperative_cancellation).
    It may run only with the host's existing permissions; no preemption is claimed.
    Return a closed correlated response with ordered chunks. Native usage remains
    unknown unless a separately host-qualified adapter supplies valid counters.
    """
    def __init__(self, project_id, providers, *, max_attempts=128, max_request_bytes=65536,
                 max_reply_bytes=65536,max_chunks=256):
        _name(project_id)
        _need(type(providers) is dict and len(providers) <= 32)
        for name,adapter in providers.items():
            _name(name);_need(type(adapter) is RegisteredHost,'UNREGISTERED_HOST')
        self._project = project_id;self._providers = dict(providers)
        self._maximum = _bound(max_attempts,1024)
        self._request_bytes = _bound(max_request_bytes,1048576)
        self._reply_bytes = _bound(max_reply_bytes,1048576)
        self._chunks = _bound(max_chunks,4096)
        self._lock = RLock();self._history = [];self._claimed = {};self._sessions = {};self._active_sessions = set()
        self._totals = dict(attempted=0,succeeded=0,failed=0,cancelled=0,rejected=0,callback_calls=0)

    def _request(self, request):
        try:
            raw = canonical(request);_need(len(raw) <= self._request_bytes,'REQUEST_LIMIT')
            value = strict_json(raw)
            fields = {'request_id','project_id','task_id','context_digest','provider','model','reasoning','prompt','required_capabilities','session_id'}
            _need(type(value) is dict and set(value) == fields)
            for key in ('request_id','project_id','task_id','provider'):_name(value[key])
            _pin(value['context_digest']);_need(value['project_id'] == self._project,'FOREIGN_PROJECT')
            _need(type(value['prompt']) is str and bool(value['prompt'].strip()))
            for key in ('model','reasoning'):
                _need(value[key] is None or type(value[key]) is str and 0 < len(value[key]) <= 256)
            _need(type(value['required_capabilities']) is list and len(value['required_capabilities']) <= 128 and
                  all(type(x) is str and 0 < len(x) <= 256 for x in value['required_capabilities']))
            if value['session_id'] is not None:_name(value['session_id'])
            return value
        except HostError:raise
        except (ValueError,TypeError,KeyError,RecursionError):raise HostError('INVALID_REQUEST') from None

    def invoke(self, request, *, reply_schema):
        started = time.monotonic_ns()
        with self._lock:
            self._totals['attempted'] += 1
            if len(self._history) >= self._maximum:
                self._totals['failed'] += 1;self._totals['rejected'] += 1
                raise HostError('ATTEMPT_LIMIT')
            row = dict(attempt=self._totals['attempted'],request_id=None,state='VALIDATING',error=None)
            self._history.append(row)
        token = Cancellation();session = None;session_acquired = False
        try:
            value = self._request(request)
            with self._lock:
                # Attribute validation/unavailability failures to the same exact
                # task/context without pretending that a callback was dispatched.
                row.update(request_id=value['request_id'],project_id=self._project,
                           task_id=value['task_id'],context_digest=value['context_digest'],
                           provider=value['provider'],model=value['model'])
            stream = StructuredReply(reply_schema,max_bytes=self._reply_bytes,max_chunks=self._chunks)
            adapter = self._providers.get(value['provider'])
            _need(adapter is not None,'UNAVAILABLE')
            try:
                selection = select(adapter._catalog,model_id=value['model'],reasoning=value['reasoning'],required_capabilities=value['required_capabilities'])
            except ModelCatalogError:
                raise HostError('UNAVAILABLE') from None
            with self._lock:
                _need(value['request_id'] not in self._claimed,'DUPLICATE_REQUEST')
                self._claimed[value['request_id']] = token
                session = value['session_id']
                if session is not None:
                    _need(self._sessions.get(session) == _session_scope(value),'FOREIGN_SESSION')
                    _need(session not in self._active_sessions,'SESSION_BUSY')
                    self._active_sessions.add(session)
                    session_acquired = True
                row.update(request_id=value['request_id'],project_id=self._project,task_id=value['task_id'],context_digest=value['context_digest'],provider=value['provider'],model=value['model'],state='RUNNING')
                self._totals['callback_calls'] += 1
            outgoing = deepcopy(value)
            outgoing['output_schema'] = deepcopy(stream._schema)
            response = adapter._callback(outgoing,token)
            _need(not token.cancelled,'CANCELLED')
            _need(type(response) is dict and set(response) == {'request_id','project_id','task_id','context_digest','model','session_id','chunks','usage'},'INVALID_RESPONSE')
            for key in ('request_id','project_id','task_id','context_digest','model'):
                _need(type(response[key]) is type(value[key]) and response[key] == value[key],'FOREIGN_RESPONSE')
            _name(response['session_id'])
            if session is not None:_need(response['session_id'] == session,'FOREIGN_SESSION')
            chunks = response['chunks']
            _need(type(chunks) is list and len(chunks) <= self._chunks,'REPLY_LIMIT')
            for chunk in chunks:
                _need(type(chunk) is dict and set(chunk) == {'sequence','data'},'INVALID_CHUNK')
                stream.feed(chunk['data'],sequence=chunk['sequence'])
            with self._lock:
                row.update(raw_digest='sha256:'+hashlib.sha256(stream._data).hexdigest(),
                           bytes_received=len(stream._data),chunks_received=stream._sequence)
            result = stream.finish();usage = _usage(response['usage'])
            with self._lock:
                _need(not token.cancelled,'CANCELLED')
                returned = response['session_id']
                if session is None:_need(returned not in self._sessions,'SESSION_CONFLICT')
                self._sessions[returned] = _session_scope(value)
                row.update(state='SUCCEEDED',raw_digest=result['raw_digest'],bytes_received=result['bytes_received'])
                self._totals['succeeded'] += 1
            result.update(project_id=self._project,task_id=value['task_id'],request_id=value['request_id'],context_digest=value['context_digest'],model=value['model'],selection_mode=selection['mode'],session_id=returned,
                          native_usage=usage if adapter._usage_qualified else None,
                          usage_assurance='HOST_DECLARED_QUALIFIED_ADAPTER' if adapter._usage_qualified else 'UNKNOWN_UNQUALIFIED_ADAPTER',
                          usage_evidence=list(adapter._evidence) if adapter._usage_qualified else [],
                          invocation_scope='REGISTERED_CALLBACK_ONLY_NOT_AUTOMATIC_NATIVE_QUALIFICATION')
            return result
        except BaseException as error:
            cancelled = isinstance(error,KeyboardInterrupt) or type(error) is HostError and error.code == 'CANCELLED'
            safe = {'INVALID_REQUEST','FOREIGN_PROJECT','REQUEST_LIMIT','UNAVAILABLE','DUPLICATE_REQUEST','FOREIGN_SESSION','SESSION_BUSY','FOREIGN_RESPONSE','INVALID_RESPONSE','INVALID_CHUNK','CHUNK_SEQUENCE','REPLY_LIMIT','MALFORMED_REPLY','UNSUPPORTED_SCHEMA','SCHEMA_LIMIT','INVALID_USAGE','CLOSED_REPLY','SESSION_CONFLICT','CANCELLED'}
            code = error.code if type(error) is HostError and error.code in safe else 'CALLBACK_FAILED'
            with self._lock:
                row.update(state='CANCELLED' if cancelled else 'FAILED',error='CANCELLED' if cancelled else code)
                self._totals['cancelled' if cancelled else 'failed'] += 1
            if not isinstance(error,Exception):raise
            raise HostError('CANCELLED' if cancelled else code) from None
        finally:
            with self._lock:
                row['wall_ns'] = time.monotonic_ns()-started
                if session_acquired:self._active_sessions.discard(session)

    def cancel(self, request_id):
        _name(request_id)
        with self._lock:
            token = self._claimed.get(request_id)
            _need(token is not None,'UNAVAILABLE')
            _need(any(row['request_id'] == request_id and row['state'] == 'RUNNING' for row in self._history),'UNAVAILABLE')
            token.cancel()
        return dict(request_id=request_id,status='COOPERATIVE_CANCEL_REQUESTED',native_interrupt='NOT_RUN')

    def report(self):
        with self._lock:
            return dict(self._totals,active=sum(r['state'] in ('VALIDATING','RUNNING') for r in self._history),attempts=deepcopy(self._history),
                        retry_policy='NONE',fallback='NONE',native_execution='ADAPTER_SPECIFIC_NOT_INFERRED',native_usage='UNKNOWN_UNLESS_SEPARATELY_QUALIFIED')


class NativeCodexRequests:
    """Typed protocol data + supplied-schema receipt checks, no live transport.

    Response schemas are trusted host inputs for the exact native version/surface,
    validated only in the declared C01 subset. No schema here certifies an actual
    server. Project/context pins correlate local requests; they are not proof that
    native model instructions were delivered, authorized or used.
    """
    METHODS = frozenset(('initialize','model/list','thread/start','turn/start','thread/read','turn/interrupt'))
    def __init__(self,project_id,context_digest,*,model_rows,model=None,reasoning=None,response_schemas,max_requests=128,max_reply_bytes=65536):
        _name(project_id);_pin(context_digest)
        self._project,self._context = project_id,context_digest
        catalog = normalize(model_rows)
        try:select(catalog,model_id=model,reasoning=reasoning)
        except ModelCatalogError:raise HostError('UNAVAILABLE') from None
        _need(type(response_schemas) is dict and set(response_schemas) <= self.METHODS)
        self._schemas = {key:_schema(value) for key,value in response_schemas.items()}
        self._model,self._reasoning = model,reasoning
        self._maximum = _bound(max_requests,1024)
        self._reply_bytes = _bound(max_reply_bytes,1048576)
        self._next = 0;self._pending = {};self._threads = {};self._turns = {};self._lock = RLock()
        self._initialize_sent = False;self._initialized = False;self._ready = False
        self._received = self._accepted = self._failed = 0

    def _make(self,method,params):
        with self._lock:
            _need(method in self._schemas,'UNAVAILABLE')
            _need(self._next < self._maximum,'REQUEST_LIMIT')
            _need(method == 'initialize' or self._ready,'NOT_INITIALIZED')
            value = dict(id=self._next,method=method,params=_copy(params));self._next += 1
            self._pending[value['id']] = deepcopy(value)
            return value

    def initialize(self):
        with self._lock:
            _need(not self._initialize_sent,'DUPLICATE_REQUEST')
            value = self._make('initialize',{'clientInfo':{'name':'arexon','version':__version__}})
            self._initialize_sent = True
            return value

    def initialized(self):
        with self._lock:
            _need(self._initialized and not self._ready,'NOT_INITIALIZED')
            self._ready = True
            return dict(method='initialized',params={})

    def model_list(self,*,cursor=None,limit=20):
        _bound(limit,100)
        _need(cursor is None or type(cursor) is str and len(cursor) <= 2048)
        params = dict(limit=limit)
        if cursor is not None:params['cursor'] = cursor
        return self._make('model/list',params)

    def thread_start(self):
        return self._make('thread/start',{} if self._model is None else {'model':self._model})

    def _thread(self,thread_id):
        _name(thread_id)
        with self._lock:_need(thread_id in self._threads,'FOREIGN_SESSION')

    def turn_start(self,thread_id,prompt):
        self._thread(thread_id)
        _need(type(prompt) is str and 0 < len(prompt.encode()) <= 65536)
        params = dict(threadId=thread_id,input=[dict(type='text',text=prompt)])
        if self._reasoning is not None:params['effort'] = self._reasoning
        return self._make('turn/start',params)

    def read(self,thread_id):
        self._thread(thread_id)
        return self._make('thread/read',dict(threadId=thread_id,includeTurns=True))

    def interrupt(self,thread_id,turn_id):
        self._thread(thread_id);_name(turn_id)
        with self._lock:_need(self._turns.get(turn_id) == thread_id,'FOREIGN_SESSION')
        return self._make('turn/interrupt',dict(threadId=thread_id,turnId=turn_id))

    def receive(self,response):
        with self._lock:self._received += 1
        try:
            supplied_bytes = type(response) is bytes
            wire = response if supplied_bytes else canonical(response)
            response = strict_json(wire)
            _need(type(response) is dict and set(response) in ({'id','result'},{'id','error'}),'INVALID_RESPONSE')
            _need(type(response['id']) is int,'INVALID_RESPONSE')
            with self._lock:
                request = self._pending.pop(response['id'],None)
                _need(request is not None,'FOREIGN_RESPONSE')
                method = request['method'];params = request['params']
                if 'error' in response:
                    error = response['error']
                    _need(type(error) is dict and set(error) == {'code','message'} and type(error['code']) is int and type(error['message']) is str,'INVALID_RESPONSE')
                    raise HostError('NATIVE_ERROR')
                result = response['result']
                stream = StructuredReply(self._schemas[method],max_bytes=self._reply_bytes);stream.feed(canonical(result),sequence=0);validated = stream.finish()
                thread_id = turn_id = None
                if method in ('thread/start','thread/read'):
                    _need(type(result) is dict and type(result.get('thread')) is dict,'INVALID_RESPONSE')
                    thread = result['thread'];thread_id = thread.get('id');_name(thread_id)
                    observed_model = result.get('model',thread.get('model'))
                    if self._model is not None:_need(observed_model == self._model,'FOREIGN_RESPONSE')
                    if method == 'thread/start':
                        _need(thread_id not in self._threads,'SESSION_CONFLICT');self._threads[thread_id] = self._model
                    else:_need(thread_id == params['threadId'],'FOREIGN_RESPONSE')
                elif method == 'turn/start':
                    _need(type(result) is dict and type(result.get('turn')) is dict,'INVALID_RESPONSE')
                    turn_id = result['turn'].get('id');_name(turn_id);thread_id = params['threadId']
                    for observation in (result,result['turn']):
                        if 'threadId' in observation:_need(observation['threadId'] == thread_id,'FOREIGN_RESPONSE')
                    _need(turn_id not in self._turns,'SESSION_CONFLICT');self._turns[turn_id] = thread_id
                elif method == 'turn/interrupt':thread_id,turn_id = params['threadId'],params['turnId']
                elif method == 'initialize':self._initialized = True
                self._accepted += 1
                return dict(request_id=request['id'],method=method,project_id=self._project,context_digest=self._context,
                            expected_model=self._model,thread_id=thread_id,turn_id=turn_id,
                            raw_digest='sha256:'+hashlib.sha256(wire).hexdigest(),result_digest=validated['raw_digest'],
                            raw_digest_scope='EXACT_SUPPLIED_BYTES' if supplied_bytes else 'CANONICAL_SUPPLIED_OBJECT_NOT_RAW_TRANSPORT',
                            value=result,authority='UNTRUSTED_DATA_NO_GRANTS',
                            wire_schema='VALID_SUPPLIED_C01_SUBSET',execution='ACKNOWLEDGED_NOT_COMPLETION_PROOF',
                            native_usage=None,context_delivery='NOT_PROVEN',transport='NOT_IMPLEMENTED_BY_THIS_CLASS')
        except HostError:
            with self._lock:self._failed += 1
            raise
        except (ValueError,TypeError,KeyError,RecursionError):
            with self._lock:self._failed += 1
            raise HostError('INVALID_RESPONSE') from None

    def report(self):
        with self._lock:
            return dict(requests_created=self._next,receipt_attempts=self._received,
                        accepted_receipts=self._accepted,failed_receipts=self._failed,
                        pending_requests=len(self._pending),ready=self._ready,
                        transport='NOT_RUN_BY_THIS_CLASS',native_usage=None)
