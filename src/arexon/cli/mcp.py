"""Original, dependency-free MCP 2025-11-25 stdio subset over owned pipes.

This explicit legacy revision has initialize/initialized lifecycle semantics. It
is not the stateless 2026 protocol, HTTP, an SDK replacement or native-client
qualification. Registries/scopes/callbacks come from trusted host code, never wire
metadata. The host owns C09 admission, current FILE/tool authority and subprocess
creation. This module does not launch anything, fetch schemas or grant access.
"""
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import math
import os
import re
import select
from threading import Event, RLock, Thread, current_thread
import time

from arexon import __version__
from arexon.cli.host import _schema
from arexon.contracts.validation import canonical, strict_json, check
from arexon.workflows.engine import Cancellation

PROTOCOL_VERSION = '2025-11-25'


class MCPError(ValueError):
    def __init__(self, code, **diagnostics):
        self.code = code
        self.diagnostics = dict(code=code, **diagnostics)
        super().__init__(code)


def _need(value, code='INVALID_INPUT'):
    if not value:
        raise MCPError(code)


def _text(value, maximum=128):
    return type(value) is str and 0 < len(value) <= maximum and not any(ord(c) < 32 for c in value)


def _name(value):
    return _text(value) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}', value) is not None


def _id(value):
    return type(value) is int and abs(value) <= 9007199254740991 or _text(value,128)


def _key(value):
    _need(_id(value), 'INVALID_ID')
    return (type(value).__name__, value)


def _copy(value):
    try:
        return strict_json(canonical(value))
    except (ValueError,TypeError,KeyError,RecursionError):
        raise MCPError('INVALID_INPUT') from None


def _duration(value):
    _need(type(value) in (int,float) and math.isfinite(value) and 0 < value <= 300)
    return value


def _error(identifier, code, message):
    return dict(jsonrpc='2.0', id=identifier, error=dict(code=code, message=message))


@dataclass(frozen=True)
class RegisteredTool:
    name: str
    description: str
    input_schema: dict
    callback: object
    text_output: bool = False
    read_only: bool = False

    def __post_init__(self):
        _need(_name(self.name) and _text(self.description,2048) and callable(self.callback)
              and type(self.text_output) is bool and type(self.read_only) is bool)
        schema = _schema(self.input_schema)
        _need(schema['type'] == 'object', 'UNSUPPORTED_SCHEMA')
        object.__setattr__(self,'input_schema',schema)


@dataclass(frozen=True)
class RegisteredResource:
    uri: str
    name: str
    mime_type: str
    reader: object

    def __post_init__(self):
        _need(_text(self.uri,2048) and ':' in self.uri and _text(self.name) and
              _text(self.mime_type,128) and callable(self.reader))


class RequestContext:
    """Cooperative request cancellation and host-fixed identity, not authentication."""
    def __init__(self, client_id, request_id, method, name, token, deadline):
        self.client_id,self.request_id,self.method,self.name = client_id,request_id,method,name
        self._token,self._deadline = token,deadline
        self.performance = None

    @property
    def cancelled(self):
        return self._token.cancelled or time.monotonic() >= self._deadline

    def check_cancelled(self):
        _need(not self.cancelled,'CANCELLED')


DEFAULT_MAX_WIRE_BYTES = 262144


def _tool_response(text, *, is_error=False, structured=None):
    value = dict(content=[dict(type='text',text=text)],isError=is_error)
    if structured is not None:value['structuredContent']=structured
    return value


def tool_result(value):
    value = _copy(value)
    _need(type(value) is dict, 'INVALID_RESULT')
    return _tool_response(canonical(value).decode(),structured=value)


def _tool_reply(identifier,result,limit,performance=None):
    version = {'io.github.arexon-labs/tool-result-version':'1.0'}
    reply=dict(jsonrpc='2.0',id=identifier,result=result | {'_meta':version})
    if performance is not None:
        reply['result']['_meta']=version | {'io.github.arexon-labs/performance-v1':performance}
        if len(canonical(reply))<=limit:
            return reply
        reply['result']['_meta']=version
    if len(canonical(reply))>limit:
        # Keep the existing payload when optional metadata cannot fit.
        reply['result']=result
        _need(len(canonical(reply))<=limit,'RESPONSE_LIMIT')
    return reply


class MCPServer:
    """One host-scoped connection; at most one trusted callback at a time.

    initialize.clientInfo is descriptive only. allowed_tools/resources and optional
    authorize(method,name,client_id) are fixed host inputs; authorize is rechecked
    before invocation and after its result. A revoked/cancelled callback may already
    have effects: none are automatically undone or retried. Callbacks must cooperate
    with cancellation. Closing a blocked noncooperative callback reports uncertainty.
    """
    def __init__(self, tools, resources, *, client_id, allowed_tools,
                 allowed_resources=(), authorize=None, page_size=32,
                 max_messages=1024, max_wire_bytes=DEFAULT_MAX_WIRE_BYTES, max_call_seconds=60,instructions=None):
        _need(_name(client_id) and type(tools) in (list,tuple) and len(tools) <= 256 and
              type(resources) in (list,tuple) and len(resources) <= 4096)
        _need(all(type(t) is RegisteredTool for t in tools) and all(type(r) is RegisteredResource for r in resources))
        self._tools = {t.name:RegisteredTool(t.name,t.description,deepcopy(t.input_schema),t.callback,t.text_output,t.read_only) for t in tools};self._resources = {r.uri:r for r in resources}
        _need(len(self._tools)==len(tools) and len(self._resources)==len(resources))
        for names,table in ((allowed_tools,self._tools),(allowed_resources,self._resources)):
            _need(type(names) in (list,tuple) and all(type(n) is str and n in table for n in names) and len(names)==len(set(names)))
        _need(authorize is None or callable(authorize))
        _need(type(page_size) is int and 1 <= page_size <= 100 and type(max_messages) is int and 1 <= max_messages <= 4096)
        _need(type(max_wire_bytes) is int and 1024 <= max_wire_bytes <= 1048576)
        _need(instructions is None or type(instructions) is str and 0 < len(instructions.encode('utf-8',errors='strict')) <= 2048 and not any(ord(ch)<32 and ch not in '\n\r\t' for ch in instructions))
        self._instructions=instructions
        self._client = client_id;self._allowed_tools=frozenset(allowed_tools);self._allowed_resources=frozenset(allowed_resources)
        self._authorize = authorize;self._page_size=page_size;self._max_messages=max_messages;self.max_wire_bytes=max_wire_bytes
        self._call_seconds=_duration(max_call_seconds);self._state='NEW';self._seen=set();self._events=[]
        self._active=None;self._worker=None;self._sender=None;self._lock=RLock();self._closed=Event()
        self._callback_calls=0;self._rejected=0;self._protocol_errors=0;self._transport_error=None;self._view_cache={}

    def _allowed(self,method,name):
        _need(name in (self._allowed_tools if method=='tools/call' else self._allowed_resources),'DENIED')
        if self._authorize is not None:
            try:allowed=self._authorize(method,name,self._client)
            except Exception:raise MCPError('DENIED') from None
            _need(allowed is True,'DENIED')

    def _page(self,kind,params):
        _need(set(params) <= {'cursor','_meta'},'INVALID_PARAMS')
        if kind not in self._view_cache:
            if kind=='tools':
                rows=[dict(name=t.name,description=t.description,inputSchema=deepcopy(t.input_schema))
                      | ({'annotations': {'readOnlyHint': True, 'openWorldHint': False}} if t.read_only else {})
                      for t in sorted(self._tools.values(),key=lambda t:t.name) if t.name in self._allowed_tools]
            else:
                rows=[dict(uri=r.uri,name=r.name,mimeType=r.mime_type)
                      for r in sorted(self._resources.values(),key=lambda r:r.uri) if r.uri in self._allowed_resources]
            # Never serialize the whole registry into C01's 1MiB envelope. Each
            # bounded row is length-prefixed, with a separated version/kind domain.
            hasher=hashlib.sha256(b'arexon-mcp-registry-v1\0'+kind.encode()+b'\0')
            for row in rows:
                raw=canonical(row);hasher.update(len(raw).to_bytes(8,'big'));hasher.update(raw)
            self._view_cache[kind]=(rows,hasher.hexdigest())
        rows,pin=self._view_cache[kind];offset=0
        if 'cursor' in params:
            cursor=params['cursor'];_need(type(cursor) is str and re.fullmatch(pin+r':[0-9]+',cursor) is not None,'INVALID_PARAMS')
            part=cursor.split(':')[1];offset=int(part);_need(str(offset)==part and 0 < offset < len(rows),'INVALID_PARAMS')
        end=offset+self._page_size;result={kind:deepcopy(rows[offset:end])}
        if end<len(rows):result['nextCursor']=pin+':'+str(end)
        return result

    def _execute(self,row,params):
        ctx=row['context'];method=row['method'];name=row['name'];identifier=row['id']
        try:
            ctx.check_cancelled();self._allowed(method,name)
            with self._lock:row['state']='RUNNING'
            if method=='tools/call':
                registration=self._tools[name]
                try:check(params.get('arguments',{}),registration.input_schema,registration.input_schema,{})
                except (ValueError,TypeError,KeyError,RecursionError):
                    row['state']='INVALID_ARGUMENTS'
                    result=_tool_response('Invalid supported tool arguments.',is_error=True,
                                          structured=dict(error='INVALID_ARGUMENTS',effects='NOT_INVOKED'))
                    return _tool_reply(identifier,result,self.max_wire_bytes)
                with self._lock:self._callback_calls+=1
                callback_start=time.perf_counter_ns()
                value=registration.callback(deepcopy(params.get('arguments',{})),ctx)
                if ctx.performance is not None:
                    secs,nanos=divmod(time.perf_counter_ns()-callback_start,1000000000)
                    ctx.performance['handler']=dict(secs=secs,nanos=nanos)
                if registration.text_output:
                    _need(type(value) is str, 'INVALID_RESULT')
                    result=_tool_response(value)
                else:
                    result=tool_result(value)
            else:
                with self._lock:self._callback_calls+=1
                value=self._resources[name].reader(ctx)
                _need(type(value) is str,'INVALID_RESULT');value.encode('utf-8',errors='strict')
                result=dict(contents=[dict(uri=name,mimeType=self._resources[name].mime_type,text=value)])
            ctx.check_cancelled();self._allowed(method,name)
            if method=='tools/call':
                reply=_tool_reply(identifier,result,self.max_wire_bytes,ctx.performance)
            else:
                reply=dict(jsonrpc='2.0',id=identifier,result=result)
                _need(len(canonical(reply)) <= self.max_wire_bytes,'RESPONSE_LIMIT')
            with self._lock:row['state']='SUCCEEDED'
            return reply
        except BaseException as error:
            cancelled=ctx.cancelled or isinstance(error,KeyboardInterrupt)
            with self._lock:row['state']='CANCELLED_UNKNOWN_EFFECTS' if cancelled else 'FAILED_UNKNOWN_EFFECTS'
            if cancelled:return None
            code=error.code if type(error) is MCPError and error.code in {'DENIED','RESPONSE_LIMIT','INVALID_RESULT'} else 'CALLBACK_FAILED'
            if method=='tools/call':
                result=_tool_response('Tool execution failed.',is_error=True,structured=dict(error=code,effects='UNKNOWN'))
                return _tool_reply(identifier,result,self.max_wire_bytes)
            return _error(identifier,-32003 if code=='DENIED' else -32603,'Resource operation failed')
        finally:
            with self._lock:
                row['wall_ns']=time.monotonic_ns()-row['start_ns']
                if self._active is row:self._active=None

    def _background(self,row,params):
        reply=self._execute(row,params)
        if reply is not None and not self._closed.is_set():
            try:self._sender(reply)
            except (OSError,MCPError) as error:
                with self._lock:
                    row['delivery']='FAILED'
                    self._transport_error=error.code if type(error) is MCPError else 'TRANSPORT_CLOSED'
                self.close(wait_seconds=0)

    def accept(self,message,*,defer=False):
        """Process one decoded message. defer is only for the owned stdio loop."""
        identifier=None;notification=False
        try:
            message=_copy(message)
            _need(type(message) is dict and set(message) <= {'jsonrpc','id','method','params'} and message.get('jsonrpc')=='2.0' and _text(message.get('method'),128),'INVALID_REQUEST')
            notification='id' not in message
            if not notification:_need(_id(message['id']),'INVALID_REQUEST');identifier=message['id']
            params=message.get('params',{});_need(type(params) is dict,'INVALID_PARAMS')
            method=message['method']
            with self._lock:
                _need(not self._closed.is_set(),'CLOSED')
                if notification:
                    if method=='notifications/initialized':
                        _need(set(params) <= {'_meta'} and self._state=='INITIALIZED','NOT_INITIALIZED');self._state='READY'
                    elif method=='notifications/cancelled':
                        if set(params) <= {'requestId','reason','_meta'} and ('reason' not in params or type(params['reason']) is str) and _id(params.get('requestId')) and self._active is not None and _key(params['requestId'])==_key(self._active['id']):
                            self._active['context']._token.cancel()
                    return None
                _need(len(self._seen)<self._max_messages,'MESSAGE_LIMIT')
                key=_key(identifier)
                if key in self._seen:
                    if self._active is not None and _key(self._active['id'])==key:self._active['context']._token.cancel()
                    raise MCPError('DUPLICATE_ID')
                self._seen.add(key)
                if method=='initialize':
                    _need(self._state=='NEW','DUPLICATE_INITIALIZE')
                    _need(set(params) <= {'protocolVersion','capabilities','clientInfo','_meta'} and _text(params.get('protocolVersion')) and type(params.get('capabilities')) is dict and type(params.get('clientInfo')) is dict,'INVALID_PARAMS')
                    _need(_text(params['clientInfo'].get('name')) and _text(params['clientInfo'].get('version')),'INVALID_PARAMS')
                    self._state='INITIALIZED'
                    result=dict(protocolVersion=PROTOCOL_VERSION,capabilities=dict(tools={},resources={}),serverInfo=dict(name='arexon',version=__version__))
                    if self._instructions is not None:result['instructions']=self._instructions
                    return dict(jsonrpc='2.0',id=identifier,result=result)
                if method=='ping':return dict(jsonrpc='2.0',id=identifier,result={})
                _need(self._state=='READY','NOT_INITIALIZED')
                if method in ('tools/list','resources/list'):
                    reply=dict(jsonrpc='2.0',id=identifier,result=self._page(method.split('/')[0],params))
                    _need(len(canonical(reply))<=self.max_wire_bytes,'RESPONSE_LIMIT')
                    return reply
                _need(method in ('tools/call','resources/read'),'METHOD_NOT_FOUND')
                if method=='tools/call':
                    _need(set(params) <= {'name','arguments','_meta'} and _name(params.get('name')) and type(params.get('arguments',{})) is dict,'INVALID_PARAMS');name=params['name']
                else:
                    _need(set(params) <= {'uri','_meta'} and _text(params.get('uri'),2048),'INVALID_PARAMS');name=params['uri']
                self._allowed(method,name)
                _need(self._active is None and (not defer or self._worker is None or not self._worker.is_alive()),'BUSY')
                if defer:_need(callable(self._sender),'INVALID_INPUT')
                row=dict(id=identifier,method=method,name=name,state='PENDING',start_ns=time.monotonic_ns(),wall_ns=None,
                         context=RequestContext(self._client,identifier,method,name,Cancellation(),time.monotonic()+self._call_seconds))
                self._events.append(row);self._active=row
                if defer:
                    self._worker=Thread(target=self._background,args=(row,deepcopy(params)),daemon=True,name='arexon-mcp-callback');self._worker.start();return None
            return self._execute(row,params)
        except (MCPError,ValueError,TypeError,KeyError,RecursionError) as error:
            with self._lock:self._rejected+=1
            if notification:return None
            code=error.code if type(error) is MCPError else 'INVALID_REQUEST'
            rpc={'INVALID_REQUEST':-32600,'DUPLICATE_ID':-32600,'INVALID_PARAMS':-32602,'METHOD_NOT_FOUND':-32601,'DENIED':-32003,'BUSY':-32001}.get(code,-32000)
            return _error(identifier,rpc,code)

    def close(self,*,wait_seconds=1):
        _need(type(wait_seconds) in (int,float) and 0 <= wait_seconds <= 3)
        with self._lock:
            self._closed.set();self._state='CLOSED';worker=self._worker
            if self._active is not None:self._active['context']._token.cancel()
        if worker is not None and worker is not current_thread():worker.join(timeout=wait_seconds)
        return self.report()

    def report(self):
        with self._lock:
            outstanding=self._active is not None
            return dict(status='FAILED' if self._transport_error is not None else 'CLOSED_PENDING_UNKNOWN' if self._closed.is_set() and outstanding else 'CLOSED' if self._closed.is_set() else self._state,transport_error=self._transport_error,
                protocol_version=PROTOCOL_VERSION,protocol_errors=self._protocol_errors,host_client_id=self._client,client_identity='HOST_FIXED_NOT_WIRE_AUTHENTICATED',
                callbacks=self._callback_calls,rejected=self._rejected,requests_seen=len(self._seen),pending=outstanding,
                operations=[{k:v for k,v in row.items() if k not in ('context','start_ns')} for row in self._events],
                automatic_retries=0,permissions='UNCHANGED_HOST_CALLBACK_SCOPE',actual_model_tokens=None)


class _PipeLines:
    def __init__(self,stream,maximum):
        _need(os.name=='posix' and hasattr(os,'fpathconf'),'UNSUPPORTED_PIPE')
        try:self.fd=stream.fileno()
        except (AttributeError,OSError,ValueError):raise MCPError('UNSUPPORTED_PIPE') from None
        self.maximum=maximum;self.buffer=bytearray()

    def read(self,deadline=None,closing=None):
        while True:
            if b'\n' in self.buffer:
                index=self.buffer.index(10)
                _need(index<=self.maximum,'MESSAGE_LIMIT');raw=bytes(self.buffer[:index]);del self.buffer[:index+1];return raw
            _need(len(self.buffer)<=self.maximum,'MESSAGE_LIMIT')
            if closing is not None and closing.is_set():return None
            if deadline is not None and time.monotonic()>=deadline:raise MCPError('TIMEOUT')
            timeout=.05 if deadline is None else min(.05,max(0,deadline-time.monotonic()))
            try:
                ready,_,_=select.select([self.fd],[],[],timeout)
                if not ready:continue
                raw=os.read(self.fd,min(4096,self.maximum+1-len(self.buffer)))
            except (OSError,ValueError):raise MCPError('TRANSPORT_CLOSED') from None
            if not raw:
                _need(not self.buffer,'TRUNCATED_FRAME');return None
            self.buffer.extend(raw)


def _write_pipe(stream,raw,deadline,closing=None):
    try:fd=stream.fileno()
    except (AttributeError,OSError,ValueError):raise MCPError('UNSUPPORTED_PIPE') from None
    offset=0
    while offset<len(raw):
        if closing is not None and closing.is_set():raise MCPError('TRANSPORT_CLOSED')
        if time.monotonic()>=deadline:raise MCPError('TIMEOUT')
        try:
            _,ready,_=select.select([],[fd],[],min(.05,max(0,deadline-time.monotonic())))
            if not ready:continue
            # POSIX readiness reserves space for PIPE_BUF; writes never exceed it.
            width=min(4096,os.fpathconf(fd,'PC_PIPE_BUF'));_need(width>0,'UNSUPPORTED_PIPE')
            count=os.write(fd,raw[offset:offset+width])
            _need(count>0,'TRANSPORT_CLOSED');offset+=count
        except (OSError,ValueError):raise MCPError('TRANSPORT_CLOSED') from None


def serve_stdio(server,binary_input,binary_output):
    """Serve existing owned POSIX pipes, without starting a native app/process.

    EOF closes/cancels pending callbacks. One callback daemon permits the reader to
    receive cancellation while work runs; noncooperative callbacks remain UNKNOWN.
    stdout contains protocol messages only. The caller owns stderr and process exit.
    """
    _need(type(server) is MCPServer)
    lines=_PipeLines(binary_input,server.max_wire_bytes);write_lock=RLock()
    def emit(value):
        raw=canonical(value);_need(len(raw)<=server.max_wire_bytes,'RESPONSE_LIMIT')
        with write_lock:_write_pipe(binary_output,raw+b'\n',time.monotonic()+server._call_seconds,server._closed)
    server._sender=emit;failure=None
    try:
        while not server._closed.is_set():
            raw=lines.read(closing=server._closed)
            if raw is None:break
            try:message=strict_json(raw)
            except (ValueError,TypeError,UnicodeError,RecursionError):
                server._protocol_errors+=1;emit(_error(None,-32700,'Parse error'));continue
            response=server.accept(message,defer=True)
            if response is not None:emit(response)
    except (OSError,MCPError) as error:
        # Never echo invalid bytes, argument values, paths or callback exceptions.
        failure=error.code if type(error) is MCPError else 'TRANSPORT_CLOSED'
    finally:
        report=server.close()
    if failure is not None:report.update(status='FAILED',transport_error=failure)
    return report


class MCPStdioClient:
    """Synchronous legacy client over host-created owned POSIX pipes.

    One request at a time; timeout sends cancellation (except initialize), seals the
    connection and never retries an uncertain call. No process launch, network or
    discovered-tool activation occurs. Host allowlists govern call/read admission.
    """
    def __init__(self,binary_input,binary_output,*,allowed_tools=(),allowed_resources=(),timeout_seconds=30,max_wire_bytes=DEFAULT_MAX_WIRE_BYTES,max_requests=1024):
        _need(type(allowed_tools) in (list,tuple) and len(allowed_tools)<=256 and all(_name(n) for n in allowed_tools) and len(set(allowed_tools))==len(allowed_tools))
        _need(type(allowed_resources) in (list,tuple) and len(allowed_resources)<=4096 and all(_text(n,2048) for n in allowed_resources) and len(set(allowed_resources))==len(allowed_resources))
        _need(type(max_wire_bytes) is int and 1024 <= max_wire_bytes <= 1048576 and type(max_requests) is int and 1 <= max_requests <= 4096)
        self._lines=_PipeLines(binary_input,max_wire_bytes);self._output=binary_output;self._maximum=max_wire_bytes;self._requests=max_requests;self._timeout=_duration(timeout_seconds)
        self._allowed_tools=frozenset(allowed_tools);self._allowed_resources=frozenset(allowed_resources);self._next=0;self._sent=0;self._ready=False;self._closed=False;self._lock=RLock();self._write_lock=RLock();self._events=[];self._cancelled=Event()

    def _send(self,value):
        raw=canonical(value);_need(len(raw)<=self._maximum,'MESSAGE_LIMIT')
        try:
            with self._write_lock:_write_pipe(self._output,raw+b'\n',time.monotonic()+self._timeout)
        except (OSError,ValueError):raise MCPError('TRANSPORT_CLOSED') from None

    def _request(self,method,params):
        with self._lock:
            _need(not self._closed,'CLOSED');_need(self._next<self._requests,'REQUEST_LIMIT')
            _need(method=='initialize' or self._ready,'NOT_INITIALIZED')
            self._next+=1;identifier=self._next;self._cancelled.clear()
            row=dict(id=identifier,method=method,state='SENT');self._events.append(row);start=time.monotonic_ns()
            try:
                self._send(dict(jsonrpc='2.0',id=identifier,method=method,params=_copy(params)));self._sent+=1
                deadline=time.monotonic()+self._timeout;notifications=0
                while True:
                    raw=self._lines.read(deadline,closing=self._cancelled)
                    _need(raw is not None,'CANCELLED' if self._cancelled.is_set() else 'TRANSPORT_CLOSED')
                    _need(not self._cancelled.is_set(),'CANCELLED')
                    value=strict_json(raw)
                    _need(type(value) is dict and value.get('jsonrpc')=='2.0','INVALID_RESPONSE')
                    if 'method' in value:
                        if 'id' in value:
                            _need(_id(value['id']),'INVALID_RESPONSE');self._send(_error(value['id'],-32601,'Unsupported server request'))
                        notifications+=1;_need(notifications<=256,'MESSAGE_LIMIT');continue
                    _need(set(value) in ({'jsonrpc','id','result'},{'jsonrpc','id','error'}) and _key(value['id'])==_key(identifier),'FOREIGN_RESPONSE')
                    if 'error' in value:
                        error=value['error'];_need(type(error) is dict and set(error)<={'code','message','data'} and type(error.get('code')) is int and type(error.get('message')) is str,'INVALID_RESPONSE')
                        row['state']='REMOTE_ERROR';raise MCPError('REMOTE_ERROR',remote_code=error['code'])
                    _need(type(value['result']) is dict,'INVALID_RESPONSE');row['state']='RECEIVED';return _copy(value['result'])
            except (MCPError,ValueError,TypeError,KeyError,RecursionError) as error:
                code=error.code if type(error) is MCPError else 'INVALID_RESPONSE';row['state']=code
                if code!='REMOTE_ERROR':
                    if method!='initialize':
                        try:self._send(dict(jsonrpc='2.0',method='notifications/cancelled',params=dict(requestId=identifier,reason='Client stopped waiting')))
                        except (MCPError,OSError):pass
                    self._closed=True
                if type(error) is MCPError:raise
                raise MCPError('INVALID_RESPONSE') from None
            finally:row['wall_ns']=time.monotonic_ns()-start

    def _result_need(self,value,code='INVALID_RESPONSE'):
        if not value:
            self._closed=True
            if self._events:self._events[-1]['state']=code
            raise MCPError(code)

    def initialize(self):
        _need(not self._ready and self._next==0,'DUPLICATE_INITIALIZE')
        value=self._request('initialize',dict(protocolVersion=PROTOCOL_VERSION,capabilities={},clientInfo=dict(name='arexon',version=__version__)))
        try:
            self._result_need(value.get('protocolVersion')==PROTOCOL_VERSION,'UNSUPPORTED_PROTOCOL')
            self._result_need(type(value.get('capabilities')) is dict and type(value.get('serverInfo')) is dict and _text(value['serverInfo'].get('name')) and _text(value['serverInfo'].get('version')),'INVALID_RESPONSE')
            self._send(dict(jsonrpc='2.0',method='notifications/initialized'));self._ready=True;return value
        except MCPError:self._closed=True;raise

    def ping(self):return self._request('ping',{})

    def list_tools(self,*,cursor=None):
        result=self._request('tools/list',{} if cursor is None else dict(cursor=cursor))
        self._result_need(type(result.get('tools')) is list,'INVALID_RESPONSE')
        for tool in result['tools']:
            self._result_need(type(tool) is dict and _name(tool.get('name')) and type(tool.get('inputSchema')) is dict,'INVALID_RESPONSE')
            try:_schema(tool['inputSchema'])
            except ValueError:self._result_need(False,'UNSUPPORTED_SCHEMA')
        return result

    def list_resources(self,*,cursor=None):
        result=self._request('resources/list',{} if cursor is None else dict(cursor=cursor))
        self._result_need(type(result.get('resources')) is list,'INVALID_RESPONSE')
        for resource in result['resources']:
            self._result_need(type(resource) is dict and _text(resource.get('uri'),2048) and _text(resource.get('name')),'INVALID_RESPONSE')
        return result

    def call_tool(self,name,arguments):
        _need(name in self._allowed_tools,'DENIED')
        result=self._request('tools/call',dict(name=name,arguments=_copy(arguments)))
        self._result_need(type(result.get('content')) is list and type(result.get('isError',False)) is bool,'INVALID_RESPONSE')
        for block in result['content']:self._result_need(type(block) is dict and block.get('type')=='text' and type(block.get('text')) is str,'UNSUPPORTED_CONTENT')
        self._result_need('structuredContent' not in result or type(result['structuredContent']) is dict,'INVALID_RESPONSE')
        return result

    def read_resource(self,uri):
        _need(uri in self._allowed_resources,'DENIED')
        result=self._request('resources/read',dict(uri=uri));self._result_need(type(result.get('contents')) is list and len(result['contents'])==1,'INVALID_RESPONSE')
        content=result['contents'][0];self._result_need(type(content) is dict and content.get('uri')==uri and type(content.get('text')) is str,'FOREIGN_RESPONSE')
        return result

    def cancel(self):
        # Writes use a separate lock so the host can cancel a waiting request.
        if self._events and self._events[-1]['state']=='SENT' and self._events[-1]['method']!='initialize':
            self._cancelled.set();self._send(dict(jsonrpc='2.0',method='notifications/cancelled',params=dict(requestId=self._events[-1]['id'])))

    def close(self):
        self.cancel();self._closed=True

    def report(self):
        return dict(protocol_version=PROTOCOL_VERSION,ready=self._ready,closed=self._closed,requests_sent=self._sent,requests_created=self._next,operations=deepcopy(self._events),automatic_retries=0,process_launcher='NOT_PROVIDED',native_client_qualification='NOT_RUN',actual_model_tokens=None)
