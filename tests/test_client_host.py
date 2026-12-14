"""Synthetic registered-host contracts, not actual provider or AppServer calls."""
from pathlib import Path
import sys
import threading
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from arexon.cli.host import HostError,StructuredReply,RegisteredHost,HostBridge,NativeCodexRequests

SCHEMA={'type':'object','properties':{'text':{'type':'string'}},'required':['text'],'additionalProperties':False}
CONTEXT='sha256:'+'1'*64
MODELS=[dict(slug='future/model-x',visibility='list',supported_reasoning_levels=[dict(effort='future-effort',description='observed')],input_modalities=['text'],supported_in_api=True)]
def request(**updates):
 r=dict(request_id='r1',project_id='project',task_id='task',context_digest=CONTEXT,provider='native',model='future/model-x',reasoning='future-effort',prompt='Task',required_capabilities=['input:text'],session_id=None)
 r.update(updates);return r

def reply(r,body=b'{"text":"done"}',**updates):
 v={k:r[k] for k in ('request_id','project_id','task_id','context_digest','model')}
 v.update(session_id='session',chunks=[dict(sequence=0,data=body)],usage=None)
 v.update(updates);return v

class StructuredReplyTests(unittest.TestCase):
 def test_utf8_split_and_untrusted_syntax_only_result(self):
  raw='{"text":"żółć"}'.encode();s=StructuredReply(SCHEMA)
  for i,b in enumerate(raw):s.feed(bytes([b]),sequence=i)
  r=s.finish();self.assertEqual(r['value']['text'],'żółć');self.assertEqual(r['semantic_correctness'],'NOT_EVALUATED');self.assertEqual(r['authority'],'UNTRUSTED_DATA_NO_GRANTS')
  with self.assertRaises(HostError):s.feed(b'',sequence=len(raw))
 def test_duplicate_trailing_truncated_float_and_bad_utf8_rejected(self):
  for raw in (b'{"text":"a","text":"b"}',b'{"text":"a"}{}',b'{"text":',b'{"text":1.2}',b'{"text":"\xff"}'):
   with self.subTest(raw=raw):
    s=StructuredReply(SCHEMA);s.feed(raw,sequence=0)
    with self.assertRaises(HostError):s.finish()
 def test_schema_subset_and_result_validation_fail_closed(self):
  for schema in ({'type':'number'},{'type':'string','pattern':'a+'},{'type':'object','properties':{},'additionalProperties':True},{'$ref':'https://example.test/schema'},{'type':'integer','minimum':0.5}):
   with self.assertRaises(HostError):StructuredReply(schema)
  s=StructuredReply(SCHEMA);s.feed(b'{"wrong":true}',sequence=0)
  with self.assertRaises(HostError):s.finish()
 def test_stream_sequence_chunk_and_memory_limits(self):
  for actions in [[(b'a',1)],[(b'a',0),(b'a',0)],[(b'12345',0)],[(b'a',0),(b'b',1),(b'c',2)]]:
   s=StructuredReply({'type':'string'},max_bytes=4,max_chunks=2)
   with self.assertRaises(HostError):
    for body,sequence in actions:s.feed(body,sequence=sequence)
  with self.assertRaises(HostError):StructuredReply({'type':'array','items':{'type':'string'},'maxItems':True})
 def test_supported_schema_annotations_are_inert_and_schema_is_detached(self):
  schema=dict(SCHEMA,**{'$schema':'https://example.test/no-fetch','$id':'urn:test'})
  s=StructuredReply(schema);schema['required']=[]
  s.feed(b'{"text":"valid"}',sequence=0);self.assertEqual(s.finish()['value'],{'text':'valid'})

class HostBridgeTests(unittest.TestCase):
 def bridge(self,callback=None,**kwargs):
  return HostBridge('project',{'native':RegisteredHost(callback or (lambda r,c:reply(r)),MODELS)},**kwargs)
 def test_known_future_model_and_effort_once_without_fallback(self):
  calls=[]
  def cb(r,c):calls.append(r);return reply(r)
  bridge=self.bridge(cb);r=bridge.invoke(request(),reply_schema=SCHEMA)
  self.assertEqual(r['value']['text'],'done');self.assertIsNone(r['native_usage']);self.assertEqual(len(calls),1)
  self.assertEqual(bridge.report()['succeeded'],1)
  self.assertEqual(calls[0]['reasoning'],'future-effort')
 def test_inheritance_and_missing_provider_capability_are_explicit(self):
  bridge=self.bridge()
  r=bridge.invoke(request(model=None,reasoning=None,required_capabilities=[]),reply_schema=SCHEMA)
  self.assertIsNone(r['model']);self.assertEqual(r['selection_mode'],'INHERIT_CURRENT')
  for changes in ({'provider':'missing'},{'model':'unlisted'},{'reasoning':'high'},{'required_capabilities':['tools']}):
   with self.subTest(changes=changes),self.assertRaises(HostError) as caught:bridge.invoke(request(request_id='r'+str(len(bridge.report()['attempts'])),**changes),reply_schema=SCHEMA)
   self.assertEqual(caught.exception.code,'UNAVAILABLE')
  self.assertTrue(all(row['request_id'] is not None and row['task_id']=='task' for row in bridge.report()['attempts']))
 def test_grants_and_foreign_receipts_rejected(self):
  bridge=self.bridge()
  with self.assertRaises(HostError):bridge.invoke(request(permissions='all'),reply_schema=SCHEMA)
  for key,value in [('request_id','foreign'),('project_id','foreign'),('task_id','foreign'),('context_digest','sha256:'+'2'*64),('model','foreign')]:
   with self.subTest(key=key):
    bridge=self.bridge(lambda r,c:reply(r,**{key:value}))
    with self.assertRaises(HostError):bridge.invoke(request(),reply_schema=SCHEMA)
    self.assertEqual(bridge.report()['failed'],1)
 def test_duplicate_request_ids_are_claimed_before_concurrent_dispatch(self):
  entered=threading.Event();release=threading.Event();calls=[];errors=[]
  def cb(r,c):calls.append(1);entered.set();release.wait(2);return reply(r)
  bridge=self.bridge(cb)
  def work():
   try:bridge.invoke(request(),reply_schema=SCHEMA)
   except BaseException as e:errors.append(type(e).__name__)
  t=threading.Thread(target=work);t.start();self.addCleanup(t.join,2)
  self.assertTrue(entered.wait(2))
  try:
   with self.assertRaises(HostError):bridge.invoke(request(),reply_schema=SCHEMA)
  finally:release.set();t.join(2)
  self.assertEqual(calls,[1]);self.assertEqual(errors,[]);self.assertEqual(len(bridge.report()['attempts']),2)
 def test_cooperative_cancel_and_callback_failure_preserve_counts(self):
  def cb(r,c):bridge.cancel(r['request_id']);return reply(r)
  bridge=self.bridge(cb)
  with self.assertRaises(HostError) as caught:bridge.invoke(request(),reply_schema=SCHEMA)
  self.assertEqual(caught.exception.code,'CANCELLED');self.assertEqual(bridge.report()['cancelled'],1)
  def bad(r,c):raise RuntimeError('private exception')
  bridge=self.bridge(bad)
  with self.assertRaises(HostError):bridge.invoke(request(),reply_schema=SCHEMA)
  self.assertNotIn('private exception',str(bridge.report()))
 def test_usage_requires_explicit_qualified_adapter_and_bounds(self):
  usage=dict(input_tokens=10,cached_input_tokens=4,output_tokens=3,reasoning_output_tokens=1)
  bridge=self.bridge(lambda r,c:reply(r,usage=usage))
  self.assertIsNone(bridge.invoke(request(),reply_schema=SCHEMA)['native_usage'])
  adapter=RegisteredHost(lambda r,c:reply(r,usage=usage),MODELS,usage_qualified=True,qualification_evidence=('host-reviewed-adapter',))
  bridge=HostBridge('project',{'native':adapter},max_attempts=1)
  self.assertEqual(bridge.invoke(request(),reply_schema=SCHEMA)['native_usage'],usage)
  with self.assertRaises(HostError):bridge.invoke(request(request_id='r2'),reply_schema=SCHEMA)
 def test_session_reuse_needs_exact_known_provider_and_model(self):
  bridge=self.bridge();bridge.invoke(request(),reply_schema=SCHEMA)
  self.assertEqual(bridge.invoke(request(request_id='r2',session_id='session',prompt='Follow-up within the same task'),reply_schema=SCHEMA)['session_id'],'session')
  with self.assertRaises(HostError):bridge.invoke(request(request_id='r3',session_id='foreign'),reply_schema=SCHEMA)
 def test_existing_session_cannot_change_task_context_reasoning_or_capabilities(self):
  import copy
  for changes in ({'task_id':'another-task'}, {'context_digest':'sha256:'+'2'*64},
                  {'reasoning':'other-effort'}, {'required_capabilities':[]}):
   calls=[];models=copy.deepcopy(MODELS)
   models[0]['supported_reasoning_levels'].append(dict(effort='other-effort',description='observed'))
   def cb(r,c):calls.append(r['request_id']);return reply(r)
   bridge=HostBridge('project',{'native':RegisteredHost(cb,models)})
   bridge.invoke(request(),reply_schema=SCHEMA)
   with self.subTest(changes=changes):
    with self.assertRaises(HostError) as caught:
     bridge.invoke(request(request_id='r2',session_id='session',**changes),reply_schema=SCHEMA)
    self.assertEqual(caught.exception.code,'FOREIGN_SESSION')
    self.assertEqual(calls,['r1'])
 def test_context_change_requires_an_explicit_fresh_session(self):
  def cb(r,c):return reply(r,session_id='session-'+r['request_id'])
  bridge=self.bridge(cb);first=bridge.invoke(request(),reply_schema=SCHEMA)
  second=bridge.invoke(request(request_id='r2',task_id='next-task',context_digest='sha256:'+'2'*64,session_id=None),reply_schema=SCHEMA)
  self.assertNotEqual(first['session_id'],second['session_id'])
  self.assertEqual(bridge.report()['callback_calls'],2)
 def test_callback_cannot_mutate_original_binding(self):
  def cb(r,c):r['context_digest']='sha256:'+'2'*64;return reply(r)
  bridge=self.bridge(cb)
  with self.assertRaises(HostError):bridge.invoke(request(),reply_schema=SCHEMA)
 def test_host_interruption_records_terminal_failure_before_rethrow(self):
  def cb(r,c):raise KeyboardInterrupt('private')
  bridge=self.bridge(cb)
  with self.assertRaises(KeyboardInterrupt):bridge.invoke(request(),reply_schema=SCHEMA)
  self.assertEqual(bridge.report()['cancelled'],1);self.assertEqual(bridge.report()['active'],0)
 def test_busy_rejection_cannot_release_another_calls_session(self):
  entered=threading.Event();release=threading.Event();errors=[]
  def cb(r,c):
   if r['request_id']=='r2':entered.set();release.wait(2)
   return reply(r)
  bridge=self.bridge(cb);bridge.invoke(request(),reply_schema=SCHEMA)
  def work():
   try:bridge.invoke(request(request_id='r2',session_id='session'),reply_schema=SCHEMA)
   except BaseException as e:errors.append(type(e).__name__)
  t=threading.Thread(target=work);t.start();self.addCleanup(t.join,2);self.assertTrue(entered.wait(2))
  try:
   for key in ('r3','r4'):
    with self.assertRaises(HostError):bridge.invoke(request(request_id=key,session_id='session'),reply_schema=SCHEMA)
  finally:release.set();t.join(2)
  self.assertEqual(errors,[])
 def test_invalid_shapes_fail_without_dispatch_or_hidden_retries(self):
  calls=[];bridge=self.bridge(lambda r,c:(calls.append(1),reply(r))[1])
  for changes in ({'model':True},{'reasoning':[]},{'required_capabilities':'tools'},{'project_id':'foreign'}):
   with self.assertRaises(HostError):bridge.invoke(request(**changes),reply_schema=SCHEMA)
  self.assertEqual(calls,[]);self.assertEqual(bridge.report()['attempted'],4);self.assertEqual(bridge.report()['failed'],4)
 def test_failed_reply_keeps_digest_and_completed_work_cannot_be_cancelled(self):
  bridge=self.bridge(lambda r,c:reply(r,body=b'{"text":'))
  with self.assertRaises(HostError):bridge.invoke(request(),reply_schema=SCHEMA)
  self.assertEqual(bridge.report()['attempts'][0]['bytes_received'],8)
  self.assertTrue(bridge.report()['attempts'][0]['raw_digest'].startswith('sha256:'))
  bridge=self.bridge();bridge.invoke(request(),reply_schema=SCHEMA)
  with self.assertRaises(HostError):bridge.cancel('r1')

class NativeRequestTests(unittest.TestCase):
 def setup_native(self):
  thread={'type':'object','properties':{'id':{'type':'string'},'model':{'type':'string'}},'required':['id','model'],'additionalProperties':False}
  turn={'type':'object','properties':{'id':{'type':'string'}},'required':['id'],'additionalProperties':False}
  schemas={'initialize':{'type':'object','properties':{'userAgent':{'type':'string'}},'required':['userAgent'],'additionalProperties':False},'model/list':{'type':'object','properties':{'data':{'type':'array','items':{'type':'string'}}},'required':['data'],'additionalProperties':False},'thread/start':{'type':'object','properties':{'thread':thread},'required':['thread'],'additionalProperties':False},'thread/read':{'type':'object','properties':{'thread':thread},'required':['thread'],'additionalProperties':False},'turn/start':{'type':'object','properties':{'turn':turn},'required':['turn'],'additionalProperties':False},'turn/interrupt':{'type':'object','properties':{},'additionalProperties':False}}
  return NativeCodexRequests('project',CONTEXT,model_rows=MODELS,model='future/model-x',reasoning='future-effort',response_schemas=schemas)
 def test_real_native_method_shapes_inherit_permissions_and_bind_ids(self):
  n=self.setup_native();init=n.initialize();self.assertEqual(init['method'],'initialize');n.receive({'id':init['id'],'result':{'userAgent':'fixture'}})
  self.assertEqual(n.initialized(),{'method':'initialized','params':{}})
  req=n.thread_start();self.assertEqual(set(req['params']),{'model'})
  rec=n.receive({'id':req['id'],'result':{'thread':{'id':'thread','model':'future/model-x'}}});self.assertEqual(rec['project_id'],'project')
  turn=n.turn_start('thread','Task');self.assertEqual(set(turn['params']),{'threadId','input','effort'})
  n.receive({'id':turn['id'],'result':{'turn':{'id':'turn'}}})
  stop=n.interrupt('thread','turn');self.assertEqual(stop['params'],{'threadId':'thread','turnId':'turn'})
  self.assertEqual(n.receive({'id':stop['id'],'result':{}})['execution'],'ACKNOWLEDGED_NOT_COMPLETION_PROOF')
 def test_foreign_malformed_duplicate_and_unavailable_receipts(self):
  n=self.setup_native()
  with self.assertRaises(HostError):n.turn_start('foreign','Task')
  with self.assertRaises(HostError):n.receive({'id':999,'result':{}})
  init=n.initialize()
  with self.assertRaises(HostError):n.receive({'id':init['id'],'result':{'userAgent':'x'},'permissions':'all'})
  n=self.setup_native();init=n.initialize();n.receive({'id':init['id'],'result':{'userAgent':'x'}});n.initialized();req=n.thread_start()
  with self.assertRaises(HostError):n.receive({'id':req['id'],'result':{'thread':{'id':'thread','model':'foreign'}}})
  n=self.setup_native();init=n.initialize();n.receive({'id':init['id'],'result':{'userAgent':'x'}})
  with self.assertRaises(HostError):n.receive({'id':init['id'],'result':{'userAgent':'x'}})
 def test_native_wire_hash_and_initialization_boundaries_are_explicit(self):
  import hashlib,json
  n=self.setup_native()
  with self.assertRaises(HostError):n.thread_start()
  with self.assertRaises(HostError):n.initialized()
  req=n.initialize();raw=json.dumps({'id':req['id'],'result':{'userAgent':'fixture'}},indent=2).encode()
  r=n.receive(raw);self.assertEqual(r['raw_digest'],'sha256:'+hashlib.sha256(raw).hexdigest());self.assertEqual(r['raw_digest_scope'],'EXACT_SUPPLIED_BYTES')
  n.initialized();models=n.model_list(limit=2);self.assertEqual(models['params'],{'limit':2})
  n.receive({'id':models['id'],'result':{'data':['future/model-x']}})
  self.assertEqual(n.report()['accepted_receipts'],2)
  with self.assertRaises(HostError):n.receive({'id':999,'result':{}})
  self.assertEqual(n.report()['failed_receipts'],1)

if __name__=='__main__':unittest.main()
