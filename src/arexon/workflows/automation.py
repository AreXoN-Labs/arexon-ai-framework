"""Explicitly enabled cooperative host automation, never an ambient service.

Callbacks are reviewed host code supplied separately from JSON, not plugins or
sandboxed code. No native hooks, network, messages, credentials, transcript reads
or global rules are activated here. State/exports are caller-managed RAM metadata,
not crash-durable execution or evidence of external effects.
"""
from dataclasses import dataclass
import inspect
import re
import time

from arexon.contracts.validation import ContractError, canonical, identity, require, strict_json
from arexon.performance.accounting import BudgetPool
from arexon.policies.admission import TrustedAdmissionHost, intent_key
from arexon.workflows.engine import Cancellation


def _id(value):
    require(type(value) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}',value),
            'INVALID_INPUT automation identifier')
    return value


def _bound(value,maximum,minimum=1):
    require(type(value) is int and minimum<=value<=maximum,'INVALID_INPUT automation bound')
    return value


def _copy(value):return strict_json(canonical(value))


class _Scope:
    def __init__(self,project_id,scope):
        _id(project_id)
        require(type(scope) is str and re.fullmatch(r'sha256:[0-9a-f]{64}',scope),'INVALID_INPUT scope')
        self._project,self._scope=project_id,scope
    def _access(self,project_id,current_scope):
        _id(project_id)
        require(type(current_scope) is str,'INVALID_INPUT scope')
        require((project_id,current_scope)==(self._project,self._scope),'DENIED automation scope')
    def __reduce__(self):raise TypeError('Automation hosts cannot be serialized')
    def __copy__(self):raise TypeError('Automation hosts cannot be copied')
    def __deepcopy__(self,memo):return self.__copy__()


@dataclass(frozen=True)
class HookResult:
    status:str
    evidence_digest:str|None=None
    def __post_init__(self):
        require(type(self.status) is str and self.status in
            ('PASS','FAILED','DENIED','PENDING','UNKNOWN','CANCELLED'),'INVALID_INPUT hook status')
        require(self.evidence_digest is None or (type(self.evidence_digest) is str
            and re.fullmatch(r'sha256:[0-9a-f]{64}',self.evidence_digest)),'INVALID_INPUT hook evidence')


class _Context:
    def __init__(self,host,units,timeout_ms):
        self._host=host;self._remaining=units;self._deadline=host._now()+timeout_ms*1_000_000
        self._active=True;self._violation=None
    def check(self):
        require(self._active,'DENIED callback context closed')
        if self._host._cancellation.cancelled:self._violation='CANCELLED'
        elif self._host._now()>=self._deadline:self._violation='TIMEOUT'
        if self._violation:raise ContractError(self._violation if self._violation=='CANCELLED' else 'INCOMPLETE')
    def consume(self,units=1):
        self.check()
        try:_bound(units,1_000_000)
        except ContractError:
            self._violation='RESOURCE_LIMIT';raise
        if units>self._remaining:
            self._violation='RESOURCE_LIMIT';raise ContractError('INCOMPLETE')
        self._remaining-=units


class EventHooks(_Scope):
    """Ordered before-action hooks with idempotent operation IDs and no retries.

    PENDING represents externally started work; resolve() is an explicit trusted
    host observation. It is not a coroutine runner or authentication proof.
    WorkflowEngine.run may be wrapped by a registered protected callback.
    BudgetPool accounts declared dispatches; callback resource/time checks are
    cooperative and cannot preempt a callback or undo an already completed effect.
    """
    def __init__(self,project_id,scope,*,clock=None,cancellation=None,
                 max_operations=128,max_dispatches=512):
        super().__init__(project_id,scope)
        _bound(max_operations,512);_bound(max_dispatches,100000)
        require(cancellation is None or type(cancellation) is Cancellation,'INVALID_INPUT cancellation')
        require(clock is None or callable(clock),'INVALID_INPUT clock')
        self._clock=time.monotonic_ns if clock is None else clock;self._last=-1;self._origin=None
        self._cancellation=cancellation or Cancellation()
        self._maximum=max_operations;self._hooks={};self._actions={};self._operations={};self._generation=0
        self._pool=BudgetPool({'requests':max_dispatches},reservation_limit=max_operations)
        self._running=False
    def _now(self):
        try:now=self._clock()
        except Exception:
            self._cancellation.cancel();raise ContractError('UNAVAILABLE') from None
        if type(now) is not int or now<self._last or now<0:
            self._cancellation.cancel();raise ContractError('DRIFT')
        self._last=now
        if self._origin is None:self._origin=now
        elapsed=now-self._origin
        if elapsed>9007199254740991:
            self._cancellation.cancel();raise ContractError('INCOMPLETE')
        return elapsed
    def register_hook(self,hook_id,event,callback,*,critical=False,enabled=False,order=0,
                      timeout_ms=1000,resource_units=1000,project_id,current_scope):
        self._access(project_id,current_scope);_id(hook_id);_id(event)
        require(callable(callback) and not inspect.iscoroutinefunction(callback),'UNSUPPORTED callback adapter')
        require(type(critical) is bool and type(enabled) is bool,'INVALID_INPUT hook flags')
        _bound(order,10000,0);_bound(timeout_ms,600000);_bound(resource_units,1_000_000)
        require(not self._running and hook_id not in self._hooks and len(self._hooks)<128,'CONFLICT hook registration')
        self._hooks[hook_id]=dict(event=event,callback=callback,critical=critical,enabled=enabled,
            order=order,timeout_ms=timeout_ms,resource_units=resource_units)
        self._generation+=1
    def register_action(self,key,callback,*,project_id,current_scope):
        self._access(project_id,current_scope);_id(key)
        require(callable(callback) and not inspect.iscoroutinefunction(callback),'UNSUPPORTED callback adapter')
        require(not self._running and key not in self._actions and len(self._actions)<128,'CONFLICT action registration')
        self._actions[key]=callback;self._generation+=1
    def enable(self,hook_id,enabled,*,project_id,current_scope):
        self._access(project_id,current_scope);_id(hook_id)
        require(type(enabled) is bool,'INVALID_INPUT enabled')
        require(not self._running and hook_id in self._hooks,'CONFLICT hook')
        if self._hooks[hook_id]['enabled']!=enabled:
            self._hooks[hook_id]['enabled']=enabled;self._generation+=1
    def _call(self,callback,payload,units,timeout_ms):
        ctx=None
        try:
            ctx=_Context(self,units,timeout_ms)
            ctx.check();output=callback(ctx,_copy(payload));ctx.check()
            require(type(output) is HookResult,'INVALID_INPUT callback result')
            result=dict(status=output.status,evidence_digest=output.evidence_digest,diagnostic=None)
            if output.status=='PENDING':result['pending_deadline_ns']=ctx._deadline
            return result
        except Exception:
            if inspect.iscoroutine(locals().get('output')):output.close()
            code=(ctx._violation if ctx is not None else None) or ('CANCELLED' if self._cancellation.cancelled else 'CALLBACK_FAILED')
            return dict(status='CANCELLED' if code=='CANCELLED' else 'FAILED',
                        evidence_digest=None,diagnostic=code)
        finally:
            if ctx is not None:ctx._active=False
    def _report(self,record):
        return _copy({key:value for key,value in record.items() if key not in ('used','closed')})
    def _finish(self,record):
        # Seal before bookkeeping so even an interrupted reconciliation cannot
        # make a started callback eligible for redispatch.
        require(not record['closed'],'CONFLICT closed operation')
        record['closed']=True;record['budget_reconciliation']='PENDING'
        try:
            self._pool.reconcile(record['operation_id'],owner=self._project,
                outcome='SUCCEEDED' if record['status']=='SUCCEEDED' else 'CANCELLED' if record['status']=='CANCELLED' else 'FAILED',
                used={'requests':record['used']})
        except BaseException:
            record['budget_reconciliation']='UNKNOWN';raise
        record['budget_reconciliation']='COMPLETE'
    def _expire_pending(self,result):
        if result is None or result['status']!='PENDING':return False
        cancelled=self._cancellation.cancelled
        if cancelled or self._now()>=result['pending_deadline_ns']:
            result.update(status='CANCELLED' if cancelled else 'FAILED',
                diagnostic='CANCELLED' if cancelled else 'ASYNC_TIMEOUT',evidence_digest=None)
            return True
        return False
    def execute(self,operation_id,event,action_key,payload,*,project_id,current_scope):
        self._access(project_id,current_scope)
        for value in (operation_id,event,action_key):_id(value)
        require(type(payload) is dict and len(canonical(payload))<=32768,'INVALID_INPUT hook payload')
        require(action_key in self._actions,'UNSUPPORTED protected callback')
        require(not self._running,'CONFLICT reentrant dispatch')
        binding=identity(dict(event=event,action=action_key,payload=payload,generation=self._generation))
        if operation_id not in self._operations:
            require(len(self._operations)<self._maximum,'INCOMPLETE operation capacity')
            selected=sorted((key for key,hook in self._hooks.items() if hook['event']==event and hook['enabled']),
                            key=lambda key:(self._hooks[key]['order'],key))
            self._pool.reserve(operation_id,owner=self._project,limits={'requests':len(selected)+1})
            self._operations[operation_id]=dict(operation_id=operation_id,binding=binding,event=event,
                action_key=action_key,status='PENDING',hooks=[dict(hook_id=key,critical=self._hooks[key]['critical'],result=None) for key in selected],
                action=None,used=0,closed=False,external_effects='NOT_ATTESTED',enforcement='COOPERATIVE_HOST_CALLBACKS')
        record=self._operations[operation_id]
        require(record['binding']==binding,'DRIFT operation payload or registry')
        if record['closed']:return self._report(record)
        self._running=True
        try:
            for entry in record['hooks']:
                hook=self._hooks[entry['hook_id']]
                if entry['result'] is None:
                    record['used']+=1
                    entry['result']=dict(status='UNKNOWN',evidence_digest=None,
                        diagnostic='STARTED_COMPLETION_UNOBSERVED')
                    entry['result']=self._call(hook['callback'],payload,hook['resource_units'],hook['timeout_ms'])
                self._expire_pending(entry['result'])
                if entry['critical'] and entry['result']['status']!='PASS':
                    state=entry['result']['status']
                    record['status']=state if state in ('PENDING','UNKNOWN','CANCELLED') else 'BLOCKED'
                    break
            else:
                if record['action'] is None:
                    record['used']+=1
                    record['action']=dict(status='UNKNOWN',evidence_digest=None,
                        diagnostic='STARTED_COMPLETION_UNOBSERVED')
                    record['action']=self._call(self._actions[action_key],payload,10000,1000)
                self._expire_pending(record['action'])
                states=[entry['result']['status'] for entry in record['hooks']]+[record['action']['status']]
                record['status']=('FAILED' if record['action']['status'] in ('FAILED','DENIED')
                    else 'PENDING' if 'PENDING' in states else 'UNKNOWN' if 'UNKNOWN' in states
                    else 'CANCELLED' if 'CANCELLED' in states else 'PARTIAL' if any(state!='PASS' for state in states) else 'SUCCEEDED')
            if record['status']!='PENDING':
                self._finish(record)
            return self._report(record)
        except BaseException as error:
            record['status']='CANCELLED' if isinstance(error,KeyboardInterrupt) else 'UNKNOWN'
            record['interruption']='HOST_INTERRUPTED_COMPLETION_UNOBSERVED'
            if not record['closed']:
                try:self._finish(record)
                except BaseException:pass  # Preserve the original real interruption.
            raise
        finally:self._running=False
    def resolve(self,operation_id,hook_id,result,*,project_id,current_scope):
        self._access(project_id,current_scope);_id(operation_id);_id(hook_id)
        require(type(result) is HookResult and result.status!='PENDING','INVALID_INPUT completion observation')
        record=self._operations.get(operation_id)
        require(record is not None and not record['closed'] and not self._running,'CONFLICT pending operation')
        entries=[entry for entry in record['hooks'] if entry['hook_id']==hook_id]
        require(len(entries)==1 and entries[0]['result'] is not None and entries[0]['result']['status']=='PENDING',
                'CONFLICT pending hook')
        require(not self._expire_pending(entries[0]['result']),'INCOMPLETE expired asynchronous observation')
        entries[0]['result']=dict(status=result.status,evidence_digest=result.evidence_digest,diagnostic=None)
    def resolve_action(self,operation_id,result,*,project_id,current_scope):
        self._access(project_id,current_scope);_id(operation_id)
        require(type(result) is HookResult and result.status!='PENDING','INVALID_INPUT completion observation')
        record=self._operations.get(operation_id)
        require(record is not None and not record['closed'] and not self._running
            and record['action'] is not None and record['action']['status']=='PENDING','CONFLICT pending action')
        require(not self._expire_pending(record['action']),'INCOMPLETE expired asynchronous observation')
        record['action']=dict(status=result.status,evidence_digest=result.evidence_digest,diagnostic=None)
    def report(self,*,project_id,current_scope):
        self._access(project_id,current_scope)
        return dict(operations=[self._report(value) for value in self._operations.values()],
                    budgets=self._pool.report(),native_execution='UNSUPPORTED',durable_replay=False)
    def operation_report(self,operation_id,*,project_id,current_scope):
        self._access(project_id,current_scope);_id(operation_id)
        require(operation_id in self._operations,'INVALID_INPUT operation ID')
        return self._report(self._operations[operation_id])
    def describe(self,*,project_id,current_scope):
        self._access(project_id,current_scope)
        return dict(hooks=[dict(hook_id=key,**{field:value for field,value in self._hooks[key].items()
            if field!='callback'}) for key in sorted(self._hooks)],actions=sorted(self._actions),
            failure_policy='CRITICAL_NONPASS_BLOCKS_ACTION;ADVISORY_NONPASS_REPORTED',
            grants_created=0,activation='EXPLICIT_ENABLE_ONLY',enforcement='COOPERATIVE_NOT_OS_ISOLATION')


class Scheduler(_Scope):
    """Explicit tick-driven one-shot jobs; no threads, service or blind retry."""
    def __init__(self,project_id,scope,hooks,*,max_jobs=128):
        super().__init__(project_id,scope);_bound(max_jobs,256)
        require(type(hooks) is EventHooks,'INVALID_INPUT event host')
        hooks._access(project_id,scope)
        self._hooks=hooks;self._jobs={};self._maximum=max_jobs;self._last=-1
    def add(self,job_id,owner,action_key,due,*,enabled=False,project_id,current_scope):
        self._access(project_id,current_scope)
        for value in (job_id,owner,action_key):_id(value)
        _bound(due,9007199254740991,0);require(type(enabled) is bool,'INVALID_INPUT enabled')
        require(job_id not in self._jobs and len(self._jobs)<self._maximum,'CONFLICT job registration')
        require(action_key in self._hooks._actions,'UNSUPPORTED scheduled callback')
        self._jobs[job_id]=dict(job_id=job_id,owner=owner,action_key=action_key,due=due,enabled=enabled,
            state='SCHEDULED',operation_id='job-'+identity(dict(project=self._project,scope=self._scope,job=job_id))[7:])
    def enable(self,job_id,enabled,*,project_id,current_scope):
        self._access(project_id,current_scope);_id(job_id)
        require(job_id in self._jobs and type(enabled) is bool,'INVALID_INPUT job')
        require(not enabled or self._jobs[job_id]['state']=='SCHEDULED','CONFLICT no automatic replay')
        self._jobs[job_id]['enabled']=enabled
    def tick(self,now,*,project_id,current_scope):
        self._access(project_id,current_scope);_bound(now,9007199254740991,0)
        require(now>=self._last,'DRIFT scheduler clock');self._last=now
        for key in sorted(self._jobs,key=lambda key:(self._jobs[key]['due'],key)):
            job=self._jobs[key]
            if not job['enabled'] or job['state']!='SCHEDULED' or job['due']>now:continue
            self._dispatch(job,project_id,current_scope)
        return self.report(project_id=project_id,current_scope=current_scope)
    def _dispatch(self,job,project_id,current_scope):
        job['state']='UNKNOWN';job['enabled']=False
        try:
            result=self._hooks.execute(job['operation_id'],'before.schedule',job['action_key'],
                dict(job_id=job['job_id'],owner=job['owner']),project_id=project_id,current_scope=current_scope)
        except BaseException:
            try:job['state']=self._hooks.operation_report(job['operation_id'],project_id=project_id,
                current_scope=current_scope)['status']
            except ContractError:pass
            raise
        job['state']='DONE' if result['status']=='SUCCEEDED' else result['status']
    def observe(self,job_id,*,project_id,current_scope):
        """Advance only this live pending operation after explicit observations.

        Completed callbacks remain cached by EventHooks; an unstarted protected
        action may run once after its pending critical hooks are observed PASS.
        Restored UNKNOWN jobs cannot be enabled or resumed through this method.
        """
        self._access(project_id,current_scope);_id(job_id)
        require(job_id in self._jobs,'INVALID_INPUT job')
        job=self._jobs[job_id]
        require(job['state'] in ('PENDING','DONE'),'CONFLICT no pending live operation')
        if job['state']=='PENDING':self._dispatch(job,project_id,current_scope)
        return self.report(project_id=project_id,current_scope=current_scope)
    def cancel(self,job_id,*,project_id,current_scope):
        self._access(project_id,current_scope);_id(job_id)
        require(job_id in self._jobs,'INVALID_INPUT job')
        require(self._jobs[job_id]['state']=='SCHEDULED','CONFLICT started effects cannot be undone')
        self._jobs[job_id].update(enabled=False,state='CANCELLED')
    def report(self,*,project_id,current_scope):
        self._access(project_id,current_scope)
        return dict(jobs=[_copy(self._jobs[key]) for key in sorted(self._jobs)],durable=False,
                    recovery_authority=False,activation='EXPLICIT_TICK_ONLY')
    def snapshot(self,*,project_id,current_scope):
        self._access(project_id,current_scope)
        value=dict(schema='arexon-schedule-metadata-1',project_id=self._project,scope=self._scope,
            jobs=self.report(project_id=project_id,current_scope=current_scope)['jobs'],durable=False)
        return canonical(dict(payload=value,checksum=identity(value)))
    @classmethod
    def from_snapshot(cls,raw,hooks,*,project_id,current_scope):
        value=strict_json(raw)
        require(type(value) is dict and set(value)=={'payload','checksum'} and value['checksum']==identity(value['payload']),
                'DRIFT schedule snapshot')
        payload=value['payload']
        require(type(payload) is dict and set(payload)=={'schema','project_id','scope','jobs','durable'}
            and payload['schema']=='arexon-schedule-metadata-1' and payload['durable'] is False,'INVALID_INPUT schedule metadata')
        require((payload['project_id'],payload['scope'])==(project_id,current_scope),'DENIED schedule scope')
        require(type(payload['jobs']) is list and len(payload['jobs'])<=256,'INVALID_INPUT schedule jobs')
        scheduler=cls(project_id,current_scope,hooks,max_jobs=max(128,len(payload['jobs'])))
        for job in payload['jobs']:
            require(type(job) is dict and set(job)=={'job_id','owner','action_key','due','enabled','state','operation_id'},'INVALID_INPUT schedule job')
            scheduler.add(job['job_id'],job['owner'],job['action_key'],job['due'],project_id=project_id,current_scope=current_scope)
            restored=scheduler._jobs[job['job_id']]
            require(job['operation_id']==restored['operation_id'],'DRIFT schedule operation ID')
            require(type(job['enabled']) is bool and job['state'] in ('SCHEDULED','DONE','PENDING','UNKNOWN','BLOCKED','CANCELLED','PARTIAL','FAILED'),
                    'INVALID_INPUT schedule state')
            # A RAM snapshot cannot establish whether an effect occurred after
            # capture. Retain the identity/owner but never blindly replay it.
            restored['state']='DONE' if job['state']=='DONE' else 'UNKNOWN'
        return scheduler


class NotificationOutbox(_Scope):
    """Metadata-only connector seam, no transport or message body.

    Admission tickets check semantic intent only, never platform publication grants.
    A separately authorized host connector receives digest metadata. Its return is
    not delivery: explicit acknowledgement records remain host observations.
    """
    def __init__(self,project_id,scope,*,connector=None,enabled=False,max_items=128):
        super().__init__(project_id,scope);_bound(max_items,256)
        require(connector is None or (callable(connector) and not inspect.iscoroutinefunction(connector)),
                'UNSUPPORTED connector adapter')
        require(type(enabled) is bool,'INVALID_INPUT connector opt-in')
        self._connector,self._enabled,self._maximum=connector,enabled,max_items
        self._items={};self._keys={}
    def prepare(self,notification_id,descriptor,*,intent,admission,ticket,project_id,current_scope):
        self._access(project_id,current_scope);_id(notification_id);canonical(descriptor)
        require(type(descriptor) is dict and set(descriptor)=={'target_id','message_digest','idempotency_key'},'INVALID_INPUT notification metadata')
        _id(descriptor['target_id']);_id(descriptor['idempotency_key'])
        require(type(descriptor['message_digest']) is str and re.fullmatch(r'sha256:[0-9a-f]{64}',descriptor['message_digest']),
                'INVALID_INPUT notification digest')
        require(type(admission) is TrustedAdmissionHost,'DENIED admission issuer')
        intent_key(intent)
        require(intent['project_id']==self._project and intent['action']=='publication.send'
            and intent['resource_id']==descriptor['target_id'] and intent['payload_digest']==identity(descriptor),
            'DENIED notification intent')
        admission.check_approval(ticket,intent)
        binding=identity(dict(descriptor=descriptor,intent=intent));key=descriptor['idempotency_key']
        if key in self._keys:
            previous=self._items[self._keys[key]]
            require(previous['binding']==binding,'CONFLICT idempotency key payload')
            return _copy(previous)
        require(notification_id not in self._items and len(self._items)<self._maximum,'CONFLICT notification capacity')
        self._items[notification_id]=dict(notification_id=notification_id,descriptor=_copy(descriptor),binding=binding,
            intent_digest=identity(intent),attempted=False,transport_ack='NOT_RUN',delivery='UNKNOWN',error=None)
        self._keys[key]=notification_id
        return _copy(self._items[notification_id])
    def dispatch(self,notification_id,*,intent,admission,ticket,project_id,current_scope):
        self._access(project_id,current_scope);_id(notification_id)
        require(notification_id in self._items,'INVALID_INPUT notification ID')
        record=self._items[notification_id]
        require(type(admission) is TrustedAdmissionHost and identity(intent)==record['intent_digest'],'DENIED notification binding')
        admission.check_approval(ticket,intent)
        require(self._enabled and self._connector is not None,'UNSUPPORTED connector disabled')
        if record['attempted']:return _copy(record)
        record['attempted']=True;record['transport_ack']='UNKNOWN'
        try:
            output=self._connector(_copy(record['descriptor']))
            if inspect.iscoroutine(output):output.close();record['error']='ASYNC_CONNECTOR_UNSUPPORTED'
        except Exception:record['error']='CONNECTOR_FAILED_DELIVERY_UNKNOWN'
        return _copy(record)
    def acknowledge(self,notification_id,*,accepted,receipt_digest,project_id,current_scope):
        self._access(project_id,current_scope);_id(notification_id)
        require(notification_id in self._items and self._items[notification_id]['attempted'],'CONFLICT unattempted notification')
        require(type(accepted) is bool and type(receipt_digest) is str
            and re.fullmatch(r'sha256:[0-9a-f]{64}',receipt_digest),'INVALID_INPUT acknowledgement')
        record=self._items[notification_id];ack='ACKNOWLEDGED' if accepted else 'REJECTED'
        require(record['transport_ack'] in ('UNKNOWN',ack),'CONFLICT acknowledgement')
        require('receipt_digest' not in record or record['receipt_digest']==receipt_digest,'CONFLICT acknowledgement identity')
        record.update(transport_ack=ack,receipt_digest=receipt_digest)
        return _copy(record)
    def report(self,*,project_id,current_scope):
        self._access(project_id,current_scope)
        return dict(items=[_copy(value) for value in self._items.values()],transport='HOST_CALLBACK_ONLY',
                    actual_delivery='NOT_QUALIFIED',host_publication_grants_created=0)


class SyntheticObserver(_Scope):
    """Opt-in synthetic workflow metadata to human-review pattern candidates only."""
    def __init__(self,project_id,scope,*,max_events=256):
        super().__init__(project_id,scope);_bound(max_events,512)
        self._maximum=max_events;self._tasks=set();self._events={}
    def consent(self,tasks,*,enabled,project_id,current_scope):
        self._access(project_id,current_scope)
        require(type(tasks) is list and len(tasks)<=128 and type(enabled) is bool,'INVALID_INPUT observation opt-in')
        for task in tasks:_id(task)
        require(len(set(tasks))==len(tasks),'CONFLICT duplicate observation task')
        if enabled:
            require(len(self._tasks.union(tasks))<=128,'INCOMPLETE observation task bound')
            self._tasks.update(tasks)
        else:self._tasks.difference_update(tasks)
    def observe(self,event_id,metadata,*,project_id,current_scope):
        self._access(project_id,current_scope);_id(event_id);canonical(metadata)
        require(type(metadata) is dict and set(metadata)=={'project_id','task_id','operation','outcome','source_digest','synthetic','private'},
                'INVALID_INPUT synthetic metadata only')
        require(metadata['synthetic'] is True and metadata['private'] is False,'DENIED private or real observation')
        _id(metadata['project_id']);_id(metadata['task_id']);_id(metadata['operation'])
        require(metadata['project_id']==self._project and metadata['task_id'] in self._tasks,'DENIED observation scope')
        require(metadata['outcome'] in ('SUCCEEDED','FAILED','CANCELLED','UNKNOWN'),'INVALID_INPUT observation outcome')
        require(type(metadata['source_digest']) is str and re.fullmatch(r'sha256:[0-9a-f]{64}',metadata['source_digest']),
                'INVALID_INPUT observation source')
        value=_copy(metadata)
        if event_id in self._events:require(self._events[event_id]==value,'CONFLICT observation identity')
        else:
            require(len(self._events)<self._maximum,'INCOMPLETE observation capacity');self._events[event_id]=value
    def forget(self,task_id,*,project_id,current_scope):
        self._access(project_id,current_scope);_id(task_id);self._tasks.discard(task_id)
        removed=[key for key,value in self._events.items() if value['task_id']==task_id]
        for key in removed:self._events.pop(key)
        return len(removed)
    def candidates(self,*,project_id,current_scope):
        self._access(project_id,current_scope);groups={}
        for value in self._events.values():
            pattern={key:value[key] for key in ('operation','outcome','source_digest')};key=identity(pattern)
            groups.setdefault(key,dict(pattern=pattern,count=0));groups[key]['count']+=1
        return [_copy(dict(candidate_id=key,**value,status='HUMAN_REVIEW_REQUIRED',
            promotion='UNSUPPORTED',learned_quality='NOT_MEASURED')) for key,value in sorted(groups.items()) if value['count']>=2]
