"""Codex local session/App Server observations; no model, launch or access grants.

Stdlib only. Keep latest cumulative counters; cached input and reasoning output
are subsets. Local records are observed telemetry, not billing or child coverage.
"""
import hashlib
import json
import re
import time

MAX=9007199254740991
COUNTS=('input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens','total_tokens')

def strict(raw):
 if type(raw) is not bytes or len(raw)>2097152:raise ValueError('Bounded JSON bytes required')
 def unique(pairs):
  out={}
  for k,v in pairs:
   if k in out:raise ValueError('Duplicate field')
   out[k]=v
  return out
 def invalid(v):raise ValueError('Non-JSON constant')
 try:return json.loads(raw,object_pairs_hook=unique,parse_constant=invalid)
 except RecursionError as error:raise ValueError('JSON nesting exceeds decoder limits') from error

def pin(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()

def counts(v):
 if type(v) is not dict or not set(COUNTS)<=set(v):raise ValueError('Incomplete counters')
 out={k:v[k] for k in COUNTS}
 if any(type(n) is not int or not 0<=n<=MAX for n in out.values()):raise ValueError('Invalid counter')
 if out['total_tokens']!=out['input_tokens']+out['output_tokens']:raise ValueError('Inconsistent total')
 if 'cache_write_input_tokens' in v:
  n=v['cache_write_input_tokens']
  if type(n) is not int or not 0<=n<=MAX:raise ValueError('Invalid cache write counter')
  out['cache_write_input_tokens']=n
 if out['cached_input_tokens']>out['input_tokens'] or out['reasoning_output_tokens']>out['output_tokens']:raise ValueError('Invalid subsets')
 return out


class JobTurn:
 def __init__(self,prompt_sha256,project_root):
  if type(prompt_sha256) is not str or re.fullmatch(r'[0-9a-f]{64}',prompt_sha256) is None:
   raise ValueError('Job prompt digest required')
  if type(project_root) is not str or not project_root:
   raise ValueError('Job project root required')
  self.prompt_sha256=prompt_sha256
  self.root=project_root
  self.active=None
  self.instructions=[]
  self.turn_cwd=None
  self.conflicting_cwd=False
  self.match=None
  self.match_root=False
  self.terminal=None
  self.ambiguous=False

 def record(self,kind,payload,raw):
  turn=payload.get('turn_id')
  if type(turn) is not str or re.fullmatch(r'[A-Za-z0-9._:-]{1,128}',turn) is None:return
  event=payload.get('type') if kind=='event_msg' else None
  if event in ('task_started','turn_started'):
   if turn==self.match:self.ambiguous=True
   self.active=turn
   self.instructions=[]
   self.turn_cwd=None
   self.conflicting_cwd=False
  elif kind=='turn_context' and turn==self.active:
   cwd=payload.get('cwd')
   if type(cwd) is not str or self.turn_cwd is not None and cwd!=self.turn_cwd:
    self.conflicting_cwd=True
   self.turn_cwd=cwd
   if turn==self.match:self.match_root=(cwd==self.root and not self.conflicting_cwd)
  elif event in ('task_complete','task_completed','turn_complete','turn_completed','turn_aborted'):
   if turn==self.match:
    if self.terminal is not None:self.ambiguous=True
    elif turn==self.active and self.turn_cwd==self.root and not self.conflicting_cwd:
     status='ABORTED' if event=='turn_aborted' else 'COMPLETED'
     self.terminal=(status,hashlib.sha256(raw).hexdigest(),self.instructions.copy())
   if turn==self.active:self.active=None

 def user_item(self,payload):
  parts=payload.get('content')
  if self.active is None or type(parts) is not list:return
  if 'turn_id' in payload and payload['turn_id']!=self.active:return
  key='internal_chat_message_metadata_passthrough'
  if key not in payload:
   if len(parts)==1 and type(parts[0]) is dict and parts[0].get('type')=='input_text':
    text=parts[0].get('text')
    if type(text) is str:self.prompt(hashlib.sha256(text.encode()).hexdigest(),payload)
   return
  meta=payload[key]
  if type(meta) is not dict or meta.get('turn_id')!=self.active:return
  kinds=meta.get('content_item_kinds');details=meta.get('content_item_metadata')
  if type(kinds) is not list or type(details) is not list or len(parts)!=len(kinds) or len(parts)!=len(details):
   return
  for part,kind,detail in zip(parts,kinds,details):
   if type(part) is not dict or part.get('type')!='input_text' or type(detail) is not dict:continue
   text=part.get('text');provenance=detail.get('provenance')
   if type(text) is not str or type(provenance) is not dict:continue
   role=provenance.get('type')
   if kind=='agents_md.instructions' and role=='agents_md':
    if len(self.instructions)>=64:raise ValueError('Native instruction frame limit')
    raw=text.encode()
    self.instructions.append(dict(sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
   elif len(parts)==1 and kind=='user.text' and role=='user':
    self.prompt(hashlib.sha256(text.encode()).hexdigest(),payload)

 def prompt(self,digest,payload):
  if digest!=self.prompt_sha256 or self.active is None:return
  if 'turn_id' in payload and payload['turn_id']!=self.active:
   self.ambiguous=True
   return
  if self.match is not None and self.match!=self.active:self.ambiguous=True
  self.match=self.active
  self.match_root=(self.turn_cwd==self.root and not self.conflicting_cwd)

 def receipt(self,report,complete):
  identity=report['session_identity']
  bound=(complete and report['status']=='OBSERVED' and report['session_role']=='root'
         and identity['cwd']==self.root and not self.ambiguous and self.match_root)
  status,terminal,instructions=self.terminal if bound and self.terminal else ('UNKNOWN',None,None)
  return dict(status=status,turn_id=self.match if terminal else None,observed_prompt=bound,
              terminal_event_sha256=terminal,prompt_sha256=self.prompt_sha256,
              native_instruction_observation=dict(frames=instructions or None,effective_source_coverage='UNKNOWN'),
              scope='Native turn lifecycle only; process exit and task correctness are unverified')

_MEMORY_OPERATIONS = frozenset(('search','search_relevant','recall','recall_many','remember','forget'))
_PERFORMANCE_META = 'io.github.arexon-labs/performance-v1'


def _metric(value):
 return value if type(value) is int and 0<=value<=MAX else None


def _duration_ms(value):
 if type(value) is not dict:
  return None
 secs,nanos=_metric(value.get('secs')),_metric(value.get('nanos'))
 return _metric(secs*1000+nanos//1000000) if secs is not None and nanos is not None and nanos<1000000000 else None


def _mcp_measurement(item, turn, success):
 result=item.get('result')
 content=result.get('content') if type(result) is dict else None
 text_bytes=None
 if success and all(type(part) is dict and part.get('type')=='text'
                    and type(part.get('text')) is str for part in content):
  try:text_bytes=sum(len(part['text'].encode('utf-8')) for part in content)
  except UnicodeEncodeError:pass
 metadata=result.get('_meta') if type(result) is dict else None
 metadata=metadata.get(_PERFORMANCE_META) if success and type(metadata) is dict else None
 metadata=metadata if type(metadata) is dict else {}
 mode=metadata.get('mode')
 if mode not in ('LIGHT','SMART','DEEP'):
  mode=None
  if item.get('tool')=='arexon_support' and text_bytes and len(content)==1:
   match=re.match(r'AreXoN Lite (LIGHT|SMART|DEEP) · optional skills:',content[0]['text'])
   if match:
    mode=match[1]
 arguments=item.get('arguments')
 operation=arguments.get('operation') if type(arguments) is dict and item.get('tool') in ('arexon_memory','arexon_memory_read') else None
 memory=metadata.get('memory') if item.get('tool') in ('arexon_memory','arexon_memory_read') else None
 memory=memory if type(memory) is dict else {}
 if operation is None:operation=memory.get('operation')
 operation=operation if type(operation) is str and operation in _MEMORY_OPERATIONS else None
 def resource_ids(field):
  values=metadata.get(field)
  return values if type(values) is list and len(values)<=128 and all(
      type(key) is str and re.fullmatch(r'[A-Za-z0-9._:-]{1,128}',key) for key in values) else None
 return dict(turn=turn, tool=item['tool'], outcome='success' if success else
             'failed' if item.get('status')=='failed' or type(result) is dict and result.get('isError') is True else 'unknown',
             mcp_wall_ms=_duration_ms(item.get('duration')), text_bytes=text_bytes,
             framework_handler_ms=_duration_ms(metadata.get('handler')),
             context_preparation_ms=_duration_ms(metadata.get('context_preparation')),
             mode=mode, selected_resources=resource_ids('selected_resources'),
             shortlisted_resources=resource_ids('shortlisted_resources'),
             selected_resource_count=_metric(metadata.get('selected_resource_count')),memory_operation=operation,
             memory_wall_ms=_duration_ms(memory.get('elapsed')),memory_matches=_metric(memory.get('matches')),
             memory_stale=_metric(memory.get('stale')),
             memory_cache_hit=memory.get('cache_hit') if type(memory.get('cache_hit')) is bool else None)


class DailyUsage:
 """Attribute adjacent native cumulative samples only within one UTC date."""
 def __init__(self):
  self.previous_stamp=None
  self.high_water_stamp=None
  self.days={}
  self.unattributed=0

 def accept(self, previous, current, stamp):
  from datetime import date,timedelta
  day_ns=86400*10**9
  delta={key:current[key]-(previous[key] if previous is not None else 0) for key in COUNTS}
  prior=self.previous_stamp
  forward=stamp is not None and (self.high_water_stamp is None or stamp>=self.high_water_stamp)
  self.previous_stamp=stamp if forward else None
  if forward:
   self.high_water_stamp=stamp
  if not any(delta.values()):
   return
  if (prior is None or not forward or stamp//day_ns!=prior//day_ns
          or delta['total_tokens']!=delta['input_tokens']+delta['output_tokens']
          or delta['cached_input_tokens']>delta['input_tokens']
          or delta['reasoning_output_tokens']>delta['output_tokens']):
   self.unattributed+=delta['total_tokens'];return
  day=(date(1970,1,1)+timedelta(days=stamp//day_ns)).isoformat()
  if len(self.days)>=366 and day not in self.days:
   self.unattributed+=delta['total_tokens'];return
  totals=self.days.setdefault(day,dict.fromkeys(COUNTS,0))
  for key in COUNTS:
   totals[key]+=delta[key]


class SessionMonitor:
 def __init__(self,thread_id,*,metrics_only=False,job_turn=None):
  if type(thread_id) is not str or re.fullmatch(r'[A-Za-z0-9._:-]{1,128}',thread_id) is None:raise ValueError('Invalid thread identity')
  self.job_turn=job_turn
  self.job_header=False
  self.thread=thread_id;self.metrics_only=metrics_only;self.start=time.monotonic_ns();self.usage=None;self.settings={};self.context_info=None
  self.samples=0;self.events=0;self.tests=[];self.errors=[];self.corrections=[];self.invalid=False;self.meta=False;self.completed=False
  self.session_role=None;self.session_kind=None;self.origin=None
  self.task_metrics={};self.task_conflicts=set();self.native_mcp_metrics={};self.conflicting_mcp=set()
  self.all_mcp_durations={};self.all_mcp_conflicts=set();self.mcp_bound_exceeded=False
  self.tool_calls=set();self.observed_memory_calls=set();self.review_requests=set()
  self.support_skills={};self.mcp_calls=set();self.native_memory_calls=set()
  self.completed_items_observed=False;self.mcp_success_ids=set();self.mcp_success_times={};self.mcp_failure_ids=set()
  self.mcp_started_ids=set();self.mcp_request_ids=set()
  self.memory_recall_scopes={}
  self.gateway_read_bytes={}
  self.daily_usage=DailyUsage() if metrics_only else None
  self.completed_turns=set();self.completed_turn_ms={};self.anonymous_completion=False;self.conflicting_duration=False
  self.first_pin=None;self.last_pin=None;self.models=set();self.turns=set();self.first_time=None;self.last_time=None;self.prompt_pins=set();self.instruction_pins=set();self.setting_pins=[];self.efforts=set();self.session_identity=None;self.children=set();self.own_start=None;self.own_started=False;self.last_ordinal=None
 def accept(self,raw):
  if self.invalid:raise ValueError('Invalidated telemetry')
  try:
   v=strict(raw)
   if type(v) is not dict:raise ValueError('Invalid event')
   self.events+=1
   if self.events>200000:raise ValueError('Event limit')
   kind=v.get('type');p=v.get('payload',{})
   if self.own_start is not None:
    ordinal=v.get('ordinal')
    if type(ordinal) is not int or ordinal<0 or (self.last_ordinal is not None and ordinal<=self.last_ordinal):raise ValueError('Invalid native ordinal')
    self.last_ordinal=ordinal
    if ordinal<self.own_start:return
    if ordinal==self.own_start:self.own_started=True
    if not self.own_started:raise ValueError('Missing own-history boundary')
   stamp=v.get('timestamp');ns=None
   if type(stamp) is str:
    from datetime import datetime,timezone
    parsed=datetime.fromisoformat(stamp.replace('Z','+00:00'))
    if parsed.tzinfo is None:raise ValueError('Timestamp timezone required')
    dt=parsed-datetime(1970,1,1,tzinfo=timezone.utc);ns=(dt.days*86400+dt.seconds)*1000000000+dt.microseconds*1000
    self.first_time=ns if self.first_time is None else min(self.first_time,ns);self.last_time=ns if self.last_time is None else max(self.last_time,ns)
   if v.get('method')=='thread/tokenUsage/updated':
    a=v.get('params')
    if type(a) is not dict:raise ValueError('Invalid native usage parameters')
    if a.get('threadId')!=self.thread:raise ValueError('Foreign session')
    usage=a.get('tokenUsage')
    total=usage.get('total') if type(usage) is dict else None
    if type(total) is not dict:raise ValueError('Invalid native usage total')
    p={'type':'token_count','info':{'total_token_usage':{snake:total[camel] for snake,camel in zip(COUNTS,('inputTokens','cachedInputTokens','outputTokens','reasoningOutputTokens','totalTokens'))}}};kind='event_msg'
   if type(p) is not dict:return
   if self.job_header:self.job_turn.record(kind,p,raw)
   if not self.metrics_only and kind=='event_msg' and p.get('type')=='user_message' and type(p.get('message')) is str:
    if len(self.prompt_pins)>=64:raise ValueError('Prompt limit')
    digest=self._prompt(p['message'])
    if self.job_header:self.job_turn.prompt(digest,p)
   if not self.metrics_only and kind=='response_item' and p.get('type')=='message' and p.get('role')=='user':
    content=p.get('content',[])
    if self.job_header:self.job_turn.user_item(p)
    for part in content:
     if type(part) is dict and type(part.get('text')) is str:
      if len(self.prompt_pins)>=64:raise ValueError('Prompt limit')
      self._prompt(part['text'])
      if 'AREXON-INSTRUCTION-ACQUISITION:BEGIN' in part['text']:self.instruction_pins.add(hashlib.sha256(part['text'].encode()).hexdigest())
   if kind=='response_item' and p.get('type') in ('function_call','custom_tool_call','mcp_tool_call'):
    call_id=p.get('call_id')
    if type(call_id) is str and 0<len(call_id)<=256:
     self.tool_calls.add(call_id)
     name=p.get('name')
     if name in ('mcp__arexon_lite__arexon_support','mcp__arexon_lite__arexon_memory','mcp__arexon_lite__arexon_memory_read'):
      self.mcp_request_ids.add(call_id)
     if type(name) is str and (name in ('arexon_memory','arexon_memory_read') or name.endswith(('__arexon_memory','__arexon_memory_read'))):
      self.observed_memory_calls.add(call_id)
     if type(name) is str and (name=='spawn_agent' or name.endswith('__spawn_agent')):
      arguments=p.get('arguments')
      if type(arguments) is str and len(arguments)<=8192:
       try: role=json.loads(arguments)
       except (ValueError, RecursionError): role=None
       if type(role) is dict and role.get('agent_type') in ('arexon_reviewer','reviewer'):
        self.review_requests.add(call_id)
   if (not self.metrics_only and kind=='response_item'
       and p.get('type') in ('function_call_output','custom_tool_call_output')
       and len(self.gateway_read_bytes)<32):
    self._observe_gateway_output(p)
   if kind=='event_msg' and p.get('type')=='item_started':
    item=p.get('item')
    if type(item) is dict and item.get('type')=='McpToolCall' and item.get('server')=='arexon_lite':
     item_id=item.get('id')
     if type(item_id) is str and 0<len(item_id)<=256:self.mcp_started_ids.add(item_id)
   if kind=='event_msg' and p.get('type')=='item_completed':
    item=p.get('item',{})
    if type(item) is dict and type(item.get('type')) is str:
     self.completed_items_observed=True
    if self.metrics_only and type(item) is dict and item.get('type')=='McpToolCall':
     server,item_id=item.get('server'),item.get('id')
     if type(server) is str and 0<len(server)<=256 and type(item_id) is str and 0<len(item_id)<=256:
      key=(server,item_id)
      if len(self.all_mcp_durations)<1024 or key in self.all_mcp_durations:
       elapsed=_duration_ms(item.get('duration'))
       previous=self.all_mcp_durations.get(key)
       if previous is None or elapsed is not None:
        self.all_mcp_durations[key]=elapsed
       if previous is not None and elapsed is not None and previous!=elapsed:
        self.all_mcp_conflicts.add(key)
      else:
       self.mcp_bound_exceeded=True
     else:
      self.mcp_bound_exceeded=True
    if type(item) is dict and item.get('type')=='McpToolCall' and item.get('server')=='arexon_lite':
     item_id=item.get('id'); tool=item.get('tool')
     if type(item_id) is str and 0<len(item_id)<=256:
      self.mcp_calls.add(item_id)
      if tool in ('arexon_memory','arexon_memory_read'): self.native_memory_calls.add(item_id)
      result=item.get('result')
      status=item.get('status')
      error=result.get('isError',False) if type(result) is dict else None
      if status=='failed' or error is True:
       self.mcp_failure_ids.add(item_id)
      success=status=='completed' and error is False and type(result.get('content')) is list
      if success:
       self.mcp_success_ids.add(item_id)
       if ns is not None and tool in ('arexon_support','arexon_memory','arexon_memory_read'):
        self.mcp_success_times[item_id]=max(ns,self.mcp_success_times.get(item_id,ns))
      if self.metrics_only and tool in ('arexon_support','arexon_memory','arexon_memory_read') and (len(self.native_mcp_metrics)<128 or item_id in self.native_mcp_metrics):
       turn=p.get('turn_id')
       turn=turn if type(turn) is str and 0<len(turn)<=256 else None
       measurement=_mcp_measurement(item,turn,success)
       arguments=item.get('arguments')
       operation=measurement['memory_operation']
       if success and operation in ('recall','recall_many') and type(arguments) is dict:
        entries=arguments.get('entry_ids') if operation=='recall_many' else [arguments.get('entry_id')]
        sources=arguments.get('sources')
        if (type(entries) is list and 0<len(entries)<=8 and type(sources) is list and 0<len(sources)<=64
                and all(type(value) is str and 0<len(value)<=1024 for value in entries+sources)):
         self.memory_recall_scopes[item_id]=pin((sorted(entries),sorted(sources)))
       previous=self.native_mcp_metrics.get(item_id)
       if previous is None or previous['outcome']=='unknown' and measurement['outcome']!='unknown':
        self.native_mcp_metrics[item_id]=measurement
       elif measurement['outcome']!='unknown' and previous!=measurement:
        self.conflicting_mcp.add(item_id)
      if tool=='arexon_support' and success:
       content=result.get('content')
       if type(content) is list and len(content)==1 and type(content[0]) is dict:
        text=content[0].get('text')
        if type(text) is str:
         match=re.fullmatch(r'AreXoN Lite (?:LIGHT|SMART|DEEP) · optional skills: (none|[a-z0-9,-]+(?: [a-z0-9,-]+)*)',text.partition('\n')[0])
         if match:
          skills=set() if match[1]=='none' else set(match[1].split(', '))
          if self.support_skills.setdefault(item_id,skills)!=skills:self.support_skills[item_id]=None
    if type(item) is dict and item.get('type')=='SubAgentActivity' and item.get('kind')=='started':
     child=item.get('agent_thread_id')
     if type(child) is not str or re.fullmatch(r'[A-Za-z0-9._:-]{1,128}',child) is None or child==self.thread:raise ValueError('Invalid native child identity')
     if len(self.children)>=256 and child not in self.children:raise ValueError('Child limit')
     self.children.add(child)
   if kind=='session_meta':
    if p.get('id')!=self.thread:raise ValueError('Foreign session')
    parent = p.get('parent_thread_id')
    source = p.get('source')
    role = ('child' if p.get('thread_source') in ('guardian_review','subagent') or isinstance(parent,str) or isinstance(source,dict) and 'subagent' in source
            else 'root' if 'parent_thread_id' in p and parent is None or
                p.get('thread_source')=='user' and isinstance(source,str) and source in ('exec','cli','vscode','appServer')
            else None)
    if self.meta and self.session_role != role:raise ValueError('Session role changed')
    self.session_role=role
    origin=source if type(source) is str and source in ('exec','cli','vscode','appServer') else None
    if not self.meta:self.origin=origin
    elif self.origin!=origin:self.origin=None
    identity={k:p.get(k) for k in ('id','cwd','parent_thread_id')}
    if any(v is not None and type(v) is not str for v in identity.values()):raise ValueError('Invalid session identity')
    if self.session_identity is not None and self.session_identity!=identity:raise ValueError('Session identity changed')
    if not self.meta and p.get('subagent_history_start_ordinal') is not None:
     boundary=p['subagent_history_start_ordinal']
     if type(boundary) is not int or not 1<=boundary<=MAX or p.get('history_mode')!='paginated' or type(p.get('parent_thread_id')) is not str or v.get('ordinal')!=0:raise ValueError('Unsupported native fork boundary')
     self.own_start=boundary;self.last_ordinal=0
    self.session_identity=identity;self.meta=True
    self.session_kind=('codex-auto-review' if p.get('thread_source')=='guardian_review'
                       else 'subagent' if role=='child' else 'main' if role=='root' else None)
    if (self.job_turn is not None and self.events==1 and role=='root'
        and identity['cwd']==self.job_turn.root):
     self.job_header=True
    for key in ('cli_version','originator','model_provider'):
     if key in p:self.settings[key]=p[key]
    if not self.metrics_only and p.get('base_instructions') is not None:self.settings['base_instructions_sha256']=pin(p['base_instructions'])
   elif kind=='turn_context':
    if not self.metrics_only:
     for key in ('model','effort','approval_policy','approvals_reviewer','permission_profile','sandbox_policy','file_system_sandbox_policy','cwd'):
      if key in p:self.settings[key]=p[key]
     for key in ('developer_instructions','instructions','base_instructions'):
      if key in p:self.settings[key+'_sha256']=pin(p[key])
    if type(p.get('model')) is str:self.models.add(p['model'])
    if type(p.get('effort')) is str:self.efforts.add(p['effort'])
    if not self.metrics_only:
     if len(self.setting_pins)>=1024:raise ValueError('Setting history limit')
     self.setting_pins.append(pin(self.settings))
     if type(p.get('turn_id')) is str:self.turns.add(p['turn_id'])
   elif kind=='event_msg' and p.get('type')=='token_count':
    info=p.get('info')
    if info is not None:
     if type(info) is not dict:raise ValueError('Invalid usage')
     current=counts(info.get('total_token_usage'))
     if self.usage is not None and (set(current)!=set(self.usage) or any(current[k]<self.usage[k] for k in current)):raise ValueError('Usage reset/schema changed; interval cannot be combined')
     if self.daily_usage is not None and self.session_role=='root':self.daily_usage.accept(self.usage,current,ns)
     self.usage=current;self.samples+=1;self.last_pin=hashlib.sha256(raw).hexdigest()
     if self.first_pin is None:self.first_pin=self.last_pin
   elif kind=='event_msg' and p.get('type') in ('task_started','turn_started'):self.completed=False
   elif kind=='event_msg' and p.get('type') in ('task_complete','task_completed','turn_complete','turn_completed'):
    self.completed=True
    turn=p.get('turn_id');duration=p.get('duration_ms')
    if type(turn) is str and 0<len(turn)<=256:
     if len(self.completed_turns)>=1024 and turn not in self.completed_turns:raise ValueError('Completed turn limit')
     self.completed_turns.add(turn)
     if type(duration) is int and 0<=duration<=MAX:
      previous=self.completed_turn_ms.setdefault(turn,duration)
      if previous!=duration:self.conflicting_duration=True
    else:self.anonymous_completion=True
   if self.metrics_only and kind=='event_msg' and p.get('type') in (
       'task_complete','task_completed','turn_complete','turn_completed','turn_aborted'):
    turn=p.get('turn_id')
    if type(turn) is str and 0<len(turn)<=256:
     outcome='aborted' if p['type']=='turn_aborted' else 'error' if p.get('error') is not None else 'completed'
     metric=dict(turn=turn,outcome=outcome,task_wall_ms=_metric(p.get('duration_ms')),
                 first_token_ms=_metric(p.get('time_to_first_token_ms')))
     previous=self.task_metrics.pop(turn,None)
     if previous:
      if previous['outcome']!=outcome:metric['outcome']='unknown'
      for field in ('task_wall_ms','first_token_ms'):
       marker=(turn,field)
       if previous[field] is not None and metric[field] is not None and previous[field]!=metric[field]:
        self.task_conflicts.add(marker)
       if marker in self.task_conflicts:metric[field]=None
       elif metric[field] is None:metric[field]=previous[field]
     self.task_metrics[turn]=metric
     if len(self.task_metrics)>128:
      retired=next(iter(self.task_metrics))
      del self.task_metrics[retired]
      self.task_conflicts.discard((retired,'task_wall_ms'))
      self.task_conflicts.discard((retired,'first_token_ms'))
  except BaseException:
   self.invalid=True;raise
 def _prompt(self,text):
  digest=hashlib.sha256(text.encode()).hexdigest()
  self.prompt_pins.add(digest)
  return digest
 def context(self,*,skills,agents,instructions,context_bytes):
  if type(skills) is not list or type(agents) is not list or not all(type(v) is str for v in skills+agents):raise ValueError('Invalid selection')
  if any(type(v) is not int or not 0<=v<=MAX for v in (instructions,context_bytes)):raise ValueError('Invalid context count')
  self.context_info=dict(skills=sorted(set(skills)),agents=sorted(set(agents)),instructions=instructions,bytes=context_bytes,agent_execution='NOT_INFERRED_FROM_GUIDANCE')
 def test_result(self,label,exit_code):
  if type(label) is not str or len(label)>128 or type(exit_code) is not int:raise ValueError('Invalid result')
  if len(self.tests)>=1000:raise ValueError('Result limit')
  self.tests.append(dict(label=label,exit_code=exit_code,scope='Caller-observed process result; not inferred from model prose'))
 def error(self,label):self._label(self.errors,label)
 def correction(self,label):self._label(self.corrections,label)
 def _label(self,target,label):
  if type(label) is not str or not 0<len(label)<=128 or len(target)>=1000:raise ValueError('Invalid observation')
  target.append(label)
 def _observe_gateway_output(self,payload):
  call=payload.get('call_id')
  if type(call) is not str or call not in self.tool_calls or call in self.gateway_read_bytes:
   return
  output=payload.get('output',payload.get('content'))
  parts=[output] if type(output) is str else (
      [part.get('text') for part in output[:32] if type(part) is dict] if type(output) is list else [])
  for text in parts:
   if type(text) is not str or 'name: arexon-specialist-and-memory' not in text or len(text)>2097152:
    continue
   text=text.replace('\\n','\n').replace('\\r','\r')
   pattern=(r'---\nname: arexon-specialist-and-memory\n[^\0]{1,2048}?'
            r'<!-- AreXoN managed skill [a-f0-9]{64} -->\n')
   found=re.search(pattern,text)
   if found is not None:
    self.gateway_read_bytes[call]=len(found.group().encode())
    return

 def report(self):
  if self.mcp_success_ids-self.mcp_failure_ids:
   arexon_use='SUCCESS_OBSERVED'
  elif self.mcp_started_ids-self.mcp_calls or self.mcp_request_ids and not self.mcp_calls:
   arexon_use='OUTCOME_UNKNOWN'
  elif self.mcp_calls and self.mcp_failure_ids-self.mcp_success_ids == self.mcp_calls:
   arexon_use='FAILURE_OBSERVED'
  elif self.mcp_calls:
   arexon_use='OUTCOME_UNKNOWN'
  else:
   arexon_use='NO_CALL_OBSERVED' if self.completed_items_observed else 'UNKNOWN'
  last_success=max((stamp for item_id,stamp in self.mcp_success_times.items()
                    if item_id not in self.mcp_failure_ids),default=None)
  selected_skills=[skills for item_id,skills in self.support_skills.items()
                   if skills is not None and item_id not in self.mcp_failure_ids]
  known_success=self.mcp_success_ids-self.mcp_failure_ids
  known_failure=self.mcp_failure_ids-self.mcp_success_ids
  unresolved=self.mcp_calls-known_success-known_failure
  comparable_recalls=[scope for key,scope in self.memory_recall_scopes.items() if key in known_success and key not in self.conflicting_mcp]
  return dict(thread_id=self.thread,status='INVALIDATED' if self.invalid else 'INCOMPLETE_OWN_HISTORY' if self.own_start is not None and not self.own_started else 'OBSERVED' if self.meta else 'UNCONFIRMED_SESSION',usage=None if self.invalid else self.usage,
   history_scope='CANONICAL_HEADER_AND_OWN_ORDINAL_RANGE' if self.own_start is not None else 'DECLARED_SESSION_RECORDS',own_history_start_ordinal=self.own_start,session_identity=self.session_identity,session_role=self.session_role,session_kind=self.session_kind,observed_child_ids=sorted(self.children),usage_scope='CODEX_REPORTED_SESSION_TOTAL',usage_samples=self.samples,completed_tasks=None if self.anonymous_completion else len(self.completed_turns) or None,
   completed_task_wall_ms=sum(self.completed_turn_ms.values()) if not (self.anonymous_completion or self.conflicting_duration) and self.completed_turns and self.completed_turns==self.completed_turn_ms.keys() else None,usage_source='Owner-local Codex session event records; no provider cryptographic/billing attestation',
   observed_operations=dict(tool_calls=len(self.tool_calls) or None,
                            memory_calls=len(self.native_memory_calls or self.observed_memory_calls) or None,
                            arexon_mcp_calls=len(self.mcp_calls) or None,arexon_use=arexon_use,
                            arexon_mcp_requests=len(self.mcp_request_ids) or None,
                            arexon_mcp_started=len(self.mcp_started_ids) or None,
                            arexon_mcp_succeeded=len(known_success) if known_success or self.mcp_calls and not unresolved else None,
                            arexon_mcp_failed=len(known_failure) if known_failure or self.mcp_calls and not unresolved else None,
                            arexon_mcp_unresolved=len(unresolved) if self.mcp_calls else None,
                            memory_repeat_reads=len(comparable_recalls)-len(set(comparable_recalls)) if comparable_recalls else None,
                            last_arexon_success_epoch_us=None if last_success is None else last_success//1000,
                            arexon_selected_skills=sorted(set().union(*selected_skills)) if selected_skills else None,
                            review_requests=len(self.review_requests) or None),
   usage_days=self.daily_usage.days if self.daily_usage is not None else {},
   unattributed_tokens=self.daily_usage.unattributed if self.daily_usage is not None and self.usage is not None and self.session_role=='root' else None,
   native_origin=self.origin, task_observations=list(self.task_metrics.values()),
   native_mcp_completions=None if not self.metrics_only or self.mcp_bound_exceeded or not self.completed_items_observed else len(self.all_mcp_durations),
   native_mcp_wall_ms=None if (self.mcp_bound_exceeded or self.all_mcp_conflicts or not self.all_mcp_durations
                              or None in self.all_mcp_durations.values()) else sum(self.all_mcp_durations.values()),
   mcp_observations=[row for key,row in self.native_mcp_metrics.items() if key not in self.conflicting_mcp],
   hybrid_observation=None if self.metrics_only else dict(
    owned_gateway_output_events=len(self.gateway_read_bytes) or None,
    owned_gateway_output_bytes=sum(self.gateway_read_bytes.values()) if self.gateway_read_bytes else None,
    skill_availability=None,native_selection=None,native_fallback=None,
    scope='Known gateway content in completed tool output; not proof of native selection or use'),
   mcp_observation_complete=self.metrics_only and self.mcp_calls==self.native_mcp_metrics.keys() and not self.conflicting_mcp
                            and not (self.mcp_started_ids-self.mcp_calls),
   cache_accounting='cached_input subset of input; reasoning subset of output; neither added to totals',child_usage='UNKNOWN',model_history=sorted(self.models),
   settings=self.settings,setting_history_sha256=list(self.setting_pins),effort_history=sorted(self.efforts),settings_scope='Observed session_meta/turn_context records; no guarantee of provider-side reroute reporting',user_prompt_sha256=sorted(self.prompt_pins),instruction_message_sha256=sorted(self.instruction_pins),completed_event_observed=self.completed,context=self.context_info,monitor_wall_ns=time.monotonic_ns()-self.start,
   session_record_wall_ns=None if self.first_time is None else self.last_time-self.first_time,first_record_epoch_us=None if self.first_time is None else self.first_time//1000,last_record_epoch_us=None if self.last_time is None else self.last_time//1000,
   timing_scope='Monitor interval and separately recorded session timestamp span; span may include idle time and is not pure inference',errors=len(self.errors),error_labels=self.errors,
   error_correction_scope='Explicitly recorded observations; absence is not proof of zero native errors/corrections',corrections=len(self.corrections),correction_labels=self.corrections,test_results=self.tests,events=self.events,first_usage_sha256=self.first_pin,last_usage_sha256=self.last_pin)

def appserver_requests(*,cwd,model,effort,prompt,model_catalog=None):
 if any(type(v) is not str or not v for v in (cwd,model,prompt)):raise ValueError('Invalid request')
 if model_catalog is None:
  if effort not in ('low','medium','high','xhigh'):raise ValueError('Native catalog required for additional reasoning levels')
 else:
  from arexon.cli.models import select
  select(model_catalog,model_id=model,reasoning=effort)
 return dict(initialize={'id':0,'method':'initialize','params':{'clientInfo':{'name':'arexon-local','version':'0.1.0'},'capabilities':{}}},
  initialized={'method':'initialized','params':{}},start={'id':1,'method':'thread/start','params':{'cwd':cwd,'model':model}},
  turn_params={'effort':effort,'input':[{'type':'text','text':prompt}]},
  scope='Bind actual returned threadId before turn/start; inherit platform settings and mandatory instructions; no transport or server launched')

def observe_file(path,thread_id,*,context=None,max_bytes=32*1024*1024,
                 job_prompt_sha256=None,job_project_root=None):
 from pathlib import Path
 import os
 if type(max_bytes) is not int or not 1<=max_bytes<=32*1024*1024:raise ValueError('Snapshot byte bound')
 job_turn=None if job_prompt_sha256 is None and job_project_root is None else JobTurn(job_prompt_sha256,job_project_root)
 fd=os.open(Path(path),os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
 return _observe_descriptor(fd,thread_id,context=context,max_bytes=max_bytes,job_turn=job_turn)


def _open_beneath(root,relative):
 """Hold each directory fd; no pathname check/open window for ancestors."""
 import os
 from pathlib import Path
 root=Path(root).absolute();relative=Path(relative)
 if relative.is_absolute() or not relative.parts or any(p in ('.','..') for p in relative.parts):raise ValueError('Log path escape')
 flags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
 current=os.open('/',flags)
 try:
  for part in root.parts[1:]+relative.parts[:-1]:
   child=os.open(part,flags,dir_fd=current)
   os.close(current);current=child
  return os.open(relative.parts[-1],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=current)
 finally:os.close(current)


def read_native_header(fd,max_bytes=2097152):
 import os
 # Admit the native scope before any buffered or read-ahead body access.
 header=bytearray()
 while len(header)<max_bytes:
  byte=os.read(fd,1)
  if not byte:break
  header.extend(byte)
  if byte==b'\n':return bytes(header)
 raise ValueError('Incomplete canonical header')


def _observe_descriptor(fd,thread_id,*,context=None,max_bytes=32*1024*1024,reserve=None,admit_header=None,metrics_only=False,job_turn=None):
 from pathlib import Path
 import stat,os
 try:
  if type(max_bytes) is not int or not 1<=max_bytes<=32*1024*1024:raise ValueError('Snapshot byte bound')
  observer=SessionMonitor(thread_id,metrics_only=metrics_only,job_turn=job_turn);digest=hashlib.sha256();complete=True
  info=os.fstat(fd)
  if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_size>max_bytes:raise ValueError('Invalid session log')
  if reserve is not None:reserve(info.st_size)
  remaining=info.st_size
  if admit_header is not None:
   header=read_native_header(fd,min(remaining,2097152))
   remaining-=len(header)
   admit_header(strict(header));digest.update(header);observer.accept(header)
  with os.fdopen(fd,'rb',closefd=False) as stream:
   while remaining:
    raw=stream.readline(min(2097153,remaining))
    if not raw:raise ValueError('Session truncated')
    remaining-=len(raw);digest.update(raw)
    if not raw.endswith(b'\n'):
     complete=False;break
    observer.accept(raw)
  after=os.fstat(fd)
  if after.st_size<info.st_size:raise ValueError('Session truncated')
 finally:os.close(fd)
 if context is not None:observer.context(**context)
 report=observer.report();report['log_sha256']=digest.hexdigest();report['log_size_bytes']=info.st_size
 report['complete_snapshot']=complete
 report['snapshot_scope']='Bounded same-opened initial-size snapshot; later growth excluded, partial tail is not a completed record'
 if not complete:report['status']='INCOMPLETE'
 if job_turn is not None:report['job_turn']=job_turn.receipt(report,complete)
 return report


class ArchiveLimit(ValueError):
 pass


class ArchiveUnavailable(ValueError):
 pass


class _ArchiveInput:
 def __init__(self, stream, remaining):
  self.stream=stream
  self.remaining=remaining

 def read(self, size=-1):
  size=self.remaining if size<0 else min(size,self.remaining)
  data=self.stream.read(size)
  self.remaining-=len(data)
  return data

 def seekable(self):
  return False


def observe_archive_descriptor(fd, thread_id, *, admit_header, reserve, max_bytes=32*1024*1024):
 """Read an immutable, size-bounded Zstandard snapshot without materializing it."""
 import os
 import stat

 with os.fdopen(fd,'rb') as physical:
  try:
   from compression import zstd
  except ImportError as error:
   raise ArchiveUnavailable('Standard Zstandard reader unavailable') from error
  info=os.fstat(physical.fileno())
  if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1:
   raise ValueError('Invalid session log')
  if info.st_size>max_bytes:
   raise ArchiveLimit('Compressed session exceeds its source byte limit')
  reserve(info.st_size)
  source=_ArchiveInput(physical,info.st_size)
  observer=SessionMonitor(thread_id,metrics_only=True)
  complete=True
  used=0
  try:
   with zstd.ZstdFile(source,options={zstd.DecompressionParameter.window_log_max:23}) as stream:
    header=stream.readline(min(2097153,max_bytes+1))
    if not header.endswith(b'\n'):
     raise ValueError('Incomplete canonical header')
    admit_header(strict(header))
    observer.accept(header)
    used=len(header)
    while True:
     raw=stream.readline(min(2097153,max_bytes-used+1))
     if not raw:
      break
     used+=len(raw)
     if used>max_bytes:
      raise ArchiveLimit('Decompressed session exceeds its byte limit')
     if not raw.endswith(b'\n'):
      complete=False
      break
     observer.accept(raw)
  except (zstd.ZstdError,EOFError) as error:
   raise ValueError('Invalid or incomplete compressed session') from error
  after=os.fstat(physical.fileno())
  if (after.st_size,after.st_mtime_ns,after.st_ctime_ns)!=(info.st_size,info.st_mtime_ns,info.st_ctime_ns):
   raise ValueError('Session changed during capture')
 report=observer.report()
 report['complete_snapshot']=complete
 report['decoded_log_bytes']=used
 if not complete:
  report['status']='INCOMPLETE'
 return report



def compare_settings(reports):
 """Finite observed settings parity; never proof that treatments/tasks match."""
 required=('model','effort','approval_policy','sandbox_policy','cwd','base_instructions_sha256')
 if type(reports) is not list or len(reports)<2:raise ValueError('At least two reports required')
 problems=[];first=reports[0].get('settings',{})
 for i,r in enumerate(reports):
  settings=r.get('settings',{})
  if r.get('status')!='OBSERVED' or not r.get('completed_event_observed'):problems.append(str(i)+': incomplete session')
  if any(k not in settings or settings[k] is None for k in required):problems.append(str(i)+': missing required observed settings')
  if settings!=first:problems.append(str(i)+': settings differ')
  if len(set(r.get('setting_history_sha256',[])))!=1 or len(r.get('model_history',[]))!=1 or len(r.get('effort_history',[]))!=1:problems.append(str(i)+': settings changed or history missing')
  if not r.get('instruction_message_sha256'):problems.append(str(i)+': mandatory instruction observation missing')
  if r.get('instruction_message_sha256')!=reports[0].get('instruction_message_sha256'):problems.append(str(i)+': instruction observations differ')
 return dict(status='PARTIAL' if problems else 'PASS_OBSERVED_SETTINGS_ONLY',issues=problems,
  scope='Exact observed settings/common-instruction hashes only; task/treatment/child-cost/benchmark equality not inferred')


def observe_tree(parent_log,root_thread,*,log_root,project_root,max_nodes=32):
 """Read only native-started descendants in a caller-approved log root/project.

 Native event linkage and matching child metadata are corroboration, not signature
 or permissions. Per-session totals may overlap; never manufacture a grand total.
 Only metadata/counters leave the parser. No raw transcript or failure text export.
 """
 from pathlib import Path
 root=Path(log_root).absolute();project=str(Path(project_root).absolute())
 if type(max_nodes) is not int or not 1<=max_nodes<=128:raise ValueError('Tree bound')
 if root.is_symlink() or not root.is_dir():raise ValueError('Owned log root required')
 def admitted(path):
  path=Path(path).absolute()
  relative=path.relative_to(root)
  if any(part in ('.','..') for part in relative.parts):raise ValueError('Log path escape')
  current=root
  for part in relative.parts:
   current=current/part
   if current.is_symlink():raise ValueError('Symlink log path')
  return path
 sessions={};unavailable={};attempted=0;discovered=1;discovery_dropped=0;pending=[(root_thread,admitted(parent_log),None)];queued={root_thread};total_bytes=0
 while pending:
  thread,path,parent=pending.pop(0)
  if attempted>=max_nodes:unavailable[thread]='NODE_LIMIT';continue
  attempted+=1
  try:
   remaining=128*1024*1024-total_bytes
   if remaining<=0:raise ValueError('Tree byte bound')
   relative=Path(path).absolute().relative_to(root)
   fd=_open_beneath(root,relative)
   def reserve(size):
    nonlocal total_bytes
    if size>128*1024*1024-total_bytes:raise ValueError('Tree byte bound')
    total_bytes+=size
   def header(row):
    if type(row) is not dict:raise ValueError('Invalid canonical header')
    p=row.get('payload',{}) if type(row) is dict else {}
    if row.get('type')!='session_meta' or type(p) is not dict or p.get('id')!=thread or p.get('cwd')!=project or (parent is not None and p.get('parent_thread_id')!=parent):raise ValueError('Canonical header scope mismatch')
   report=_observe_descriptor(fd,thread,max_bytes=min(32*1024*1024,remaining),reserve=reserve,admit_header=header)
   if total_bytes>128*1024*1024:raise ValueError('Tree byte bound')
   ident=report.get('session_identity') or {}
   if ident.get('cwd')!=project or (parent is not None and ident.get('parent_thread_id')!=parent):raise ValueError('Project or parent mismatch')
   if report.get('status')!='OBSERVED':raise ValueError('Incomplete node')
   # Export counters and narrow identity only; no private permission/config paths.
   sessions[thread]=dict(parent_id=parent,usage=report['usage'],complete=report['completed_event_observed'],model_history=report['model_history'],effort_history=report['effort_history'],log_sha256=report['log_sha256'],observed_child_ids=report['observed_child_ids'],scope='NATIVE_REPORTED_SESSION_TOTAL_NOT_BILLING')
   for child in report['observed_child_ids']:
    discovered+=1
    if discovered>1024:discovery_dropped+=1;continue
    if attempted+len(pending)>=max_nodes:unavailable[child]='NODE_LIMIT';continue
    if child in queued:unavailable[child]='DUPLICATE_OR_CYCLE';continue
    queued.add(child)
    if re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',child) is None:unavailable[child]='UNSUPPORTED_NATIVE_ID';continue
    # Filename lookup only for this native-started ID; unrelated content not read.
    candidates=list(root.glob('*'+child+'.jsonl'))+list(root.glob('????/??/??/*'+child+'.jsonl'))
    if len(candidates)!=1:unavailable[child]='MISSING_OR_AMBIGUOUS_LOG';continue
    pending.append((child,candidates[0],thread))
  except (ValueError,OSError):
   if parent is None:raise ValueError('Root session not admitted') from None
   unavailable[thread]='CHILD_NOT_ADMITTED'
 complete=not unavailable and not discovery_dropped and all(n['complete'] and n['usage'] is not None for n in sessions.values())
 status='PARTIAL_UNKNOWN_OVERLAP' if len(sessions)>1 and complete else 'OBSERVED_SINGLE_SESSION' if complete else 'INCOMPLETE'
 return dict(root_thread_id=root_thread,status=status,sessions=sessions,unavailable=unavailable,aggregate_usage=None,
  aggregation='UNKNOWN_PARENT_CHILD_OVERLAP; direct counters preserved, no sum or token estimate',billing='UNKNOWN',source='Owner-local native logs, not cryptographic attribution',byte_accounting='Initial descriptor snapshot reservations including rejected parsing; not actual read volume',log_snapshot_bytes=total_bytes,attempted_nodes=attempted,discovered_nodes=min(discovered,1024),discovery_dropped=discovery_dropped)
