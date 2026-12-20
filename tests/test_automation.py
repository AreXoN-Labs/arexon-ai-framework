"""Pure explicitly enabled host automation; no messages/services/native hooks."""
from pathlib import Path
from contextlib import ExitStack
import copy
import json
import pickle
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from arexon.workflows.automation import EventHooks, HookResult, Scheduler, NotificationOutbox, SyntheticObserver
from arexon.contracts.validation import ContractError, identity, canonical, strict_json
from arexon.workflows.engine import Cancellation
from arexon.policies.admission import TrustedAdmissionHost, scoped_intent, intent_key

SCOPE=identity('automation-scope')
ACCESS=dict(project_id='demo',current_scope=SCOPE)


class AutomationTests(unittest.TestCase):
    def setUp(self):self.now=1000;self.calls=[];self.hooks=EventHooks('demo',SCOPE,clock=lambda:self.now)
    def reject(self,fn,code):
        with self.assertRaises(ContractError) as caught:fn()
        self.assertEqual(caught.exception.code,code)
    def action(self,ctx,payload):self.calls.append('action');ctx.consume();return HookResult('PASS')
    def test_hooks_are_disabled_until_explicitly_enabled(self):
        self.hooks.register_hook('guard','before.task',lambda c,p:self.calls.append('guard') or HookResult('PASS'),critical=True,**ACCESS)
        self.hooks.register_action('work',self.action,**ACCESS)
        result=self.hooks.execute('op','before.task','work',{},**ACCESS)
        self.assertEqual(result['status'],'SUCCEEDED');self.assertEqual(self.calls,['action'])
    def test_critical_failure_blocks_action_and_operation_id_is_not_blindly_retried(self):
        self.hooks.register_hook('guard','before.task',lambda c,p:HookResult('FAILED'),critical=True,enabled=True,**ACCESS)
        self.hooks.register_action('work',self.action,**ACCESS)
        first=self.hooks.execute('op','before.task','work',{},**ACCESS)
        self.assertEqual(first['status'],'BLOCKED');self.assertEqual(self.calls,[])
        self.assertEqual(self.hooks.execute('op','before.task','work',{},**ACCESS),first)

    def test_registry_describes_opt_in_order_limits_and_failure_policy_without_code(self):
        self.hooks.register_hook('guard','before.task',lambda c,p:HookResult('PASS'),critical=True,timeout_ms=20,resource_units=5,**ACCESS)
        data=self.hooks.describe(**ACCESS)
        self.assertEqual(data['hooks'][0]['enabled'],False)
        self.assertEqual(data['hooks'][0]['timeout_ms'],20)
        self.assertNotIn('callback',data['hooks'][0])
        self.assertEqual(data['grants_created'],0)
        self.hooks.enable('guard',True,**ACCESS)
        self.assertTrue(self.hooks.describe(**ACCESS)['hooks'][0]['enabled'])

    def test_deterministic_order_and_advisory_failures_preserve_diagnostics(self):
        for key,order,status in (('b',2,'PASS'),('a',1,'FAILED'),('c',1,'PASS')):
            self.hooks.register_hook(key,'before.task',lambda c,p,k=key,s=status:self.calls.append(k) or HookResult(s),
                order=order,enabled=True,**ACCESS)
        self.hooks.register_action('work',self.action,**ACCESS)
        result=self.hooks.execute('op','before.task','work',{},**ACCESS)
        self.assertEqual(self.calls,['a','c','b','action'])
        self.assertEqual(result['status'],'PARTIAL')
        self.assertEqual(result['hooks'][0]['result']['status'],'FAILED')

    def test_pending_critical_hook_requires_explicit_observation_and_never_reruns(self):
        self.hooks.register_hook('guard','before.task',lambda c,p:self.calls.append('guard') or HookResult('PENDING'),
            critical=True,enabled=True,**ACCESS)
        self.hooks.register_action('work',self.action,**ACCESS)
        self.assertEqual(self.hooks.execute('op','before.task','work',{},**ACCESS)['status'],'PENDING')
        self.assertEqual(self.hooks.execute('op','before.task','work',{},**ACCESS)['status'],'PENDING')
        self.assertEqual(self.calls,['guard'])
        self.hooks.resolve('op','guard',HookResult('PASS',identity('observed')),**ACCESS)
        self.assertEqual(self.hooks.execute('op','before.task','work',{},**ACCESS)['status'],'SUCCEEDED')
        self.assertEqual(self.calls,['guard','action'])
        self.hooks.execute('op','before.task','work',{},**ACCESS)
        self.assertEqual(self.calls,['guard','action'])

    def test_pending_protected_action_does_not_repeat_and_ack_is_explicit(self):
        self.hooks.register_action('work',lambda c,p:self.calls.append('action') or HookResult('PENDING'),**ACCESS)
        self.assertEqual(self.hooks.execute('op','before.task','work',{},**ACCESS)['status'],'PENDING')
        self.hooks.execute('op','before.task','work',{},**ACCESS)
        self.hooks.resolve_action('op',HookResult('PASS',identity('host-observation')),**ACCESS)
        self.assertEqual(self.hooks.execute('op','before.task','work',{},**ACCESS)['status'],'SUCCEEDED')
        self.assertEqual(self.calls,['action'])

    def test_callback_failure_redacts_raw_exception_and_blocks_protected_action(self):
        def broken(ctx,payload):raise RuntimeError('synthetic-sensitive-error')
        self.hooks.register_hook('guard','before.task',broken,critical=True,enabled=True,**ACCESS)
        self.hooks.register_action('work',self.action,**ACCESS)
        result=self.hooks.execute('op','before.task','work',{},**ACCESS)
        self.assertEqual(result['status'],'BLOCKED');self.assertEqual(self.calls,[])
        self.assertNotIn('synthetic-sensitive-error',json.dumps(result))
        self.assertEqual(result['hooks'][0]['result']['diagnostic'],'CALLBACK_FAILED')

    def test_time_and_resource_violations_block_even_when_callback_swallows_exception(self):
        def excessive(ctx,payload):
            try:ctx.consume(2)
            except ContractError:pass
            return HookResult('PASS')
        self.hooks.register_hook('resource','before.task',excessive,critical=True,enabled=True,resource_units=1,**ACCESS)
        self.hooks.register_action('work',self.action,**ACCESS)
        result=self.hooks.execute('resource','before.task','work',{},**ACCESS)
        self.assertEqual(result['hooks'][0]['result']['diagnostic'],'RESOURCE_LIMIT')
        self.assertEqual(self.calls,[])
        other=EventHooks('demo',SCOPE,clock=lambda:self.now)
        def late(ctx,payload):self.now+=1_000_000;return HookResult('PASS')
        other.register_hook('late','before.task',late,critical=True,enabled=True,timeout_ms=1,**ACCESS)
        other.register_action('work',self.action,**ACCESS)
        result=other.execute('late','before.task','work',{},**ACCESS)
        self.assertEqual(result['status'],'BLOCKED')
        self.assertEqual(result['hooks'][0]['result']['diagnostic'],'TIMEOUT')

    def test_cooperative_cancel_and_unknown_are_not_pass_or_automatic_retries(self):
        cancellation=Cancellation();hooks=EventHooks('demo',SCOPE,cancellation=cancellation,clock=lambda:self.now)
        hooks.register_hook('cancel','before.task',lambda c,p:cancellation.cancel() or HookResult('PASS'),critical=True,enabled=True,**ACCESS)
        hooks.register_action('work',self.action,**ACCESS)
        self.assertEqual(hooks.execute('op','before.task','work',{},**ACCESS)['status'],'CANCELLED')
        self.assertEqual(self.calls,[])
        other=EventHooks('demo',SCOPE)
        other.register_action('work',lambda c,p:self.calls.append('unknown') or HookResult('UNKNOWN'),**ACCESS)
        self.assertEqual(other.execute('op','before.task','work',{},**ACCESS)['status'],'UNKNOWN')
        other.execute('op','before.task','work',{},**ACCESS)
        self.assertEqual(self.calls,['unknown'])

    def test_payload_registry_and_project_scope_drift_cannot_reuse_decisions(self):
        self.hooks.register_action('work',self.action,**ACCESS)
        self.hooks.execute('op','before.task','work',{'value':1},**ACCESS)
        self.reject(lambda:self.hooks.execute('op','before.task','work',{'value':2},**ACCESS),'DRIFT')
        self.hooks.register_hook('new','before.task',lambda c,p:HookResult('PASS'),**ACCESS)
        self.reject(lambda:self.hooks.execute('op','before.task','work',{'value':1},**ACCESS),'DRIFT')
        for access in (dict(project_id='other',current_scope=SCOPE),dict(project_id='demo',current_scope=identity('other'))):
            self.reject(lambda:self.hooks.execute('new','before.task','work',{},**access),'DENIED')
        self.assertEqual(self.calls,['action'])

    def test_resource_reservations_operation_limits_invalid_results_and_async_code(self):
        hooks=EventHooks('demo',SCOPE,max_operations=1,max_dispatches=1)
        hooks.register_action('work',lambda c,p:{'status':'PASS'},**ACCESS)
        self.assertEqual(hooks.execute('op','before.task','work',{},**ACCESS)['status'],'FAILED')
        self.reject(lambda:hooks.execute('other','before.task','work',{},**ACCESS),'INCOMPLETE')
        async def unsupported(ctx,payload):return HookResult('PASS')
        self.reject(lambda:self.hooks.register_action('async',unsupported,**ACCESS),'UNSUPPORTED')
        self.reject(lambda:self.hooks.register_action('json','module:callable',**ACCESS),'UNSUPPORTED')

    def test_closed_callback_context_and_detached_result_cannot_mutate_live_state(self):
        retained=[]
        def callback(ctx,payload):retained.append(ctx);payload['changed']=True;return HookResult('PASS')
        self.hooks.register_action('work',callback,**ACCESS)
        payload={'original':True}
        result=self.hooks.execute('op','before.task','work',payload,**ACCESS)
        self.assertEqual(payload,{'original':True})
        result['action']['status']='FAILED'
        self.assertEqual(self.hooks.execute('op','before.task','work',payload,**ACCESS)['status'],'SUCCEEDED')
        self.reject(lambda:retained[0].consume(),'DENIED')

    def test_scheduler_opt_in_due_order_and_stable_operation_ids_do_not_duplicate(self):
        self.hooks.register_action('work',self.action,**ACCESS)
        scheduler=Scheduler('demo',SCOPE,self.hooks)
        scheduler.add('later','owner','work',10,enabled=True,**ACCESS)
        scheduler.add('first','owner','work',5,**ACCESS)
        scheduler.tick(5,**ACCESS);self.assertEqual(self.calls,[])
        scheduler.enable('first',True,**ACCESS)
        report=scheduler.tick(10,**ACCESS)
        self.assertEqual(self.calls,['action','action'])
        scheduler.tick(10,**ACCESS);self.assertEqual(self.calls,['action','action'])
        self.assertTrue(all(job['state']=='DONE' for job in report['jobs']))
        self.reject(lambda:scheduler.enable('first',True,**ACCESS),'CONFLICT')
        self.reject(lambda:scheduler.tick(9,**ACCESS),'DRIFT')

    def test_scheduler_unknown_and_snapshot_reload_never_replay_or_auto_enable(self):
        self.hooks.register_action('work',lambda c,p:self.calls.append('attempt') or HookResult('UNKNOWN'),**ACCESS)
        scheduler=Scheduler('demo',SCOPE,self.hooks)
        scheduler.add('unknown','owner','work',0,enabled=True,**ACCESS)
        scheduler.add('future','owner','work',99,enabled=True,**ACCESS)
        scheduler.tick(1,**ACCESS);scheduler.tick(2,**ACCESS)
        self.assertEqual(self.calls,['attempt'])
        raw=scheduler.snapshot(**ACCESS)
        restored=Scheduler.from_snapshot(raw,self.hooks,**ACCESS)
        report=restored.tick(100,**ACCESS)
        self.assertTrue(all(not job['enabled'] for job in report['jobs']))
        self.assertTrue(all(job['state']=='UNKNOWN' for job in report['jobs']))
        self.assertFalse(report['durable']);self.assertFalse(report['recovery_authority'])
        self.reject(lambda:restored.enable('future',True,**ACCESS),'CONFLICT')
        self.reject(lambda:restored.observe('future',**ACCESS),'CONFLICT')
        self.assertEqual(self.calls,['attempt'])
        changed=strict_json(raw);changed['payload']['jobs'][0]['owner']='changed'
        self.reject(lambda:Scheduler.from_snapshot(canonical(changed),self.hooks,**ACCESS),'DRIFT')
        self.reject(lambda:Scheduler.from_snapshot(raw,self.hooks,project_id='other',current_scope=SCOPE),'DENIED')

    def test_scheduler_cancel_unstarted_work_does_not_claim_undo_of_completed_effect(self):
        self.hooks.register_action('work',self.action,**ACCESS)
        scheduler=Scheduler('demo',SCOPE,self.hooks)
        scheduler.add('cancelled','owner','work',0,enabled=True,**ACCESS)
        scheduler.add('done','owner','work',0,enabled=True,**ACCESS)
        scheduler.cancel('cancelled',**ACCESS)
        report=scheduler.tick(0,**ACCESS)
        self.assertEqual(self.calls,['action'])
        self.assertEqual([job['state'] for job in report['jobs']],['CANCELLED','DONE'])
        self.reject(lambda:scheduler.cancel('done',**ACCESS),'CONFLICT')

    def test_bad_clock_fails_closed_and_async_pending_cannot_be_forged_complete(self):
        self.hooks.register_action('work',self.action,**ACCESS)
        self.hooks.execute('first','before.task','work',{},**ACCESS)
        self.now-=1
        result=self.hooks.execute('second','before.task','work',{},**ACCESS)
        self.assertEqual(result['status'],'CANCELLED')
        self.assertEqual(self.calls,['action'])
        self.reject(lambda:self.hooks.resolve_action('second',HookResult('PASS'),**ACCESS),'CONFLICT')

    def test_advisory_pending_does_not_repeat_protected_callback_after_observation(self):
        self.hooks.register_hook('pending','before.task',lambda c,p:HookResult('PENDING'),enabled=True,**ACCESS)
        self.hooks.register_action('work',self.action,**ACCESS)
        result=self.hooks.execute('op','before.task','work',{},**ACCESS)
        self.assertEqual(result['status'],'PENDING');self.assertEqual(self.calls,['action'])
        self.hooks.resolve('op','pending',HookResult('PASS',identity('observed')),**ACCESS)
        self.assertEqual(self.hooks.execute('op','before.task','work',{},**ACCESS)['status'],'SUCCEEDED')
        self.assertEqual(self.calls,['action'])

    def test_consumption_invalidity_is_sticky_and_reentrant_dispatch_fails_closed(self):
        def malformed(ctx,payload):
            try:ctx.consume(True)
            except ContractError:pass
            return HookResult('PASS')
        self.hooks.register_hook('malformed','before.task',malformed,critical=True,enabled=True,**ACCESS)
        self.hooks.register_action('work',self.action,**ACCESS)
        self.assertEqual(self.hooks.execute('op','before.task','work',{},**ACCESS)['status'],'BLOCKED')
        self.assertEqual(self.calls,[])
        other=EventHooks('demo',SCOPE)
        other.register_action('recursive',lambda c,p:other.execute('nested','before.task','recursive',{},**ACCESS),**ACCESS)
        self.assertEqual(other.execute('outer','before.task','recursive',{},**ACCESS)['status'],'FAILED')

    def test_async_completion_after_deadline_cannot_authorize_protected_action(self):
        self.hooks.register_hook('pending','before.task',lambda c,p:HookResult('PENDING'),
            critical=True,enabled=True,timeout_ms=1,**ACCESS)
        self.hooks.register_action('work',self.action,**ACCESS)
        self.hooks.execute('op','before.task','work',{},**ACCESS)
        self.now+=1_000_000
        self.reject(lambda:self.hooks.resolve('op','pending',HookResult('PASS'),**ACCESS),'INCOMPLETE')
        result=self.hooks.execute('op','before.task','work',{},**ACCESS)
        self.assertEqual(result['status'],'BLOCKED')
        self.assertEqual(result['hooks'][0]['result']['diagnostic'],'ASYNC_TIMEOUT')
        self.assertEqual(self.calls,[])

    def test_cancelling_external_pending_work_stops_dispatch_without_claiming_undo(self):
        signal=Cancellation();hooks=EventHooks('demo',SCOPE,cancellation=signal,clock=lambda:self.now)
        hooks.register_hook('pending','before.task',lambda c,p:HookResult('PENDING'),critical=True,enabled=True,**ACCESS)
        hooks.register_action('work',self.action,**ACCESS)
        hooks.execute('op','before.task','work',{},**ACCESS);signal.cancel()
        result=hooks.execute('op','before.task','work',{},**ACCESS)
        self.assertEqual(result['status'],'CANCELLED')
        self.assertEqual(result['external_effects'],'NOT_ATTESTED');self.assertEqual(self.calls,[])

    def test_notification_changed_payload_cannot_reuse_key_and_expiry_prevents_attempt(self):
        outbox,descriptor,args,admission,issuer=self.notification_fixture(lambda p:self.calls.append('send'))
        outbox.prepare('one',descriptor,**args)
        changed=dict(descriptor,message_digest=identity('other-message'))
        intent=dict(args['intent'],payload_digest=identity(changed))
        fresh=TrustedAdmissionHost(project_id='demo',actor_id='operator',config_digest=intent['config_digest'],
            policy_digest=intent['policy_digest'],issuer=issuer,host_ceiling=[intent_key(intent)],clock=lambda:self.now)
        ticket=fresh.approve(intent,issuer=issuer,human_identity='operator',assurance='DECLARED')
        self.reject(lambda:outbox.prepare('other',changed,intent=intent,admission=fresh,ticket=ticket,**ACCESS),'CONFLICT')
        self.now+=30_000_000_000
        self.reject(lambda:outbox.dispatch('one',**args),'DENIED')
        self.assertEqual(self.calls,[])

    def test_real_baseexceptions_never_redispatch_started_hook_or_action(self):
        for error_type in (KeyboardInterrupt,SystemExit,GeneratorExit):
            for boundary in ('hook','action'):
                with self.subTest(error=error_type.__name__,boundary=boundary):
                    calls=[];hooks=EventHooks('demo',SCOPE);original=error_type('synthetic-interrupt')
                    def interrupt(ctx,payload):calls.append('started');raise original
                    if boundary=='hook':
                        hooks.register_hook('guard','before.task',interrupt,critical=True,enabled=True,**ACCESS)
                        hooks.register_action('work',lambda c,p:calls.append('protected') or HookResult('PASS'),**ACCESS)
                    else:hooks.register_action('work',interrupt,**ACCESS)
                    with self.assertRaises(error_type) as caught:hooks.execute('op','before.task','work',{},**ACCESS)
                    self.assertIs(caught.exception,original)
                    result=hooks.execute('op','before.task','work',{},**ACCESS)
                    self.assertIn(result['status'],('CANCELLED','UNKNOWN'))
                    self.assertEqual(calls,['started'])
                    self.assertNotIn('synthetic-interrupt',json.dumps(result))
                    self.assertEqual(result['budget_reconciliation'],'COMPLETE')
                    budget=hooks.report(**ACCESS)['budgets']
                    hooks.execute('op','before.task','work',{},**ACCESS)
                    self.assertEqual(hooks.report(**ACCESS)['budgets'],budget)

    def test_scheduler_actual_baseexception_is_terminal_without_retry(self):
        for error_type in (KeyboardInterrupt,SystemExit):
            for boundary in ('hook','action'):
                calls=[];hooks=EventHooks('demo',SCOPE)
                def interrupted(ctx,payload):calls.append('started');raise error_type()
                if boundary=='hook':
                    hooks.register_hook('guard','before.schedule',interrupted,critical=True,enabled=True,**ACCESS)
                    hooks.register_action('work',lambda c,p:calls.append('protected') or HookResult('PASS'),**ACCESS)
                else:hooks.register_action('work',interrupted,**ACCESS)
                scheduler=Scheduler('demo',SCOPE,hooks)
                scheduler.add('job','owner','work',0,enabled=True,**ACCESS)
                with self.assertRaises(error_type):scheduler.tick(0,**ACCESS)
                scheduler.tick(1,**ACCESS)
                job=scheduler.report(**ACCESS)['jobs'][0]
                self.assertIn(job['state'],('UNKNOWN','CANCELLED'))
                self.assertEqual(calls,['started'])
                operation=hooks.operation_report(job['operation_id'],**ACCESS)
                self.assertEqual(operation['budget_reconciliation'],'COMPLETE')

    def test_scheduler_observes_completed_pending_action_without_callback_replay(self):
        self.hooks.register_action('work',lambda c,p:self.calls.append('started') or HookResult('PENDING'),**ACCESS)
        scheduler=Scheduler('demo',SCOPE,self.hooks)
        scheduler.add('job','owner','work',0,enabled=True,**ACCESS)
        job=scheduler.tick(0,**ACCESS)['jobs'][0]
        self.assertEqual(job['state'],'PENDING')
        self.hooks.resolve_action(job['operation_id'],HookResult('PASS',identity('observed')),**ACCESS)
        self.assertEqual(scheduler.observe('job',**ACCESS)['jobs'][0]['state'],'DONE')
        scheduler.tick(1,**ACCESS);scheduler.observe('job',**ACCESS)
        self.assertEqual(self.calls,['started'])

    def test_scheduler_observes_pending_guard_then_runs_unstarted_action_once(self):
        self.hooks.register_hook('pending','before.schedule',lambda c,p:self.calls.append('guard') or HookResult('PENDING'),
            critical=True,enabled=True,**ACCESS)
        self.hooks.register_action('work',self.action,**ACCESS)
        scheduler=Scheduler('demo',SCOPE,self.hooks)
        scheduler.add('job','owner','work',0,enabled=True,**ACCESS)
        job=scheduler.tick(0,**ACCESS)['jobs'][0]
        self.assertEqual(self.calls,['guard'])
        self.assertEqual(scheduler.observe('job',**ACCESS)['jobs'][0]['state'],'PENDING')
        self.hooks.resolve(job['operation_id'],'pending',HookResult('PASS',identity('observed')),**ACCESS)
        self.assertEqual(scheduler.observe('job',**ACCESS)['jobs'][0]['state'],'DONE')
        self.assertEqual(self.calls,['guard','action'])
        restored=Scheduler.from_snapshot(scheduler.snapshot(**ACCESS),self.hooks,**ACCESS)
        self.reject(lambda:restored.enable('job',True,**ACCESS),'CONFLICT')

    def notification_fixture(self,connector,enabled=True):
        descriptor=dict(target_id='synthetic-target',message_digest=identity('synthetic-message'),idempotency_key='same-key')
        value=scoped_intent(project_id='demo',actor_id='operator',task_id='task',action='publication.send',
            resource_id='synthetic-target',payload_digest=identity(descriptor),config_digest=identity('config'),policy_digest=identity('policy'))
        issuer=object();admission=TrustedAdmissionHost(project_id='demo',actor_id='operator',
            config_digest=identity('config'),policy_digest=identity('policy'),issuer=issuer,
            host_ceiling=[intent_key(value)],clock=lambda:self.now)
        ticket=admission.approve(value,issuer=issuer,human_identity='operator',assurance='DECLARED')
        outbox=NotificationOutbox('demo',SCOPE,connector=connector,enabled=enabled)
        args=dict(intent=value,admission=admission,ticket=ticket,**ACCESS)
        return outbox,descriptor,args,admission,issuer

    def test_notification_seam_requires_live_approval_opt_in_and_never_claims_delivery(self):
        outbox,descriptor,args,admission,issuer=self.notification_fixture(lambda metadata:self.calls.append(metadata) or 'DELIVERED')
        self.reject(lambda:outbox.prepare('notice',descriptor,**dict(args,ticket={'status':'CURRENT'})),'DENIED')
        outbox.prepare('notice',descriptor,**args)
        result=outbox.dispatch('notice',**args)
        self.assertTrue(result['attempted']);self.assertEqual(result['delivery'],'UNKNOWN')
        self.assertEqual(result['transport_ack'],'UNKNOWN');self.assertEqual(len(self.calls),1)
        outbox.dispatch('notice',**args);self.assertEqual(len(self.calls),1)
        ack=outbox.acknowledge('notice',accepted=True,receipt_digest=identity('host-ack'),**ACCESS)
        self.assertEqual(ack['transport_ack'],'ACKNOWLEDGED');self.assertEqual(ack['delivery'],'UNKNOWN')
        self.assertEqual(outbox.report(**ACCESS)['host_publication_grants_created'],0)
        disabled,descriptor,args,_,_=self.notification_fixture(lambda metadata:None,enabled=False)
        disabled.prepare('notice',descriptor,**args)
        self.reject(lambda:disabled.dispatch('notice',**args),'UNSUPPORTED')

    def test_notification_idempotency_unknown_failure_and_revocation(self):
        def failure(metadata):self.calls.append('attempt');raise RuntimeError('synthetic-secret-error')
        outbox,descriptor,args,admission,issuer=self.notification_fixture(failure)
        outbox.prepare('one',descriptor,**args)
        self.assertEqual(outbox.prepare('alias',descriptor,**args)['notification_id'],'one')
        result=outbox.dispatch('one',**args)
        self.assertEqual(result['delivery'],'UNKNOWN');self.assertNotIn('synthetic-secret-error',json.dumps(result))
        outbox.dispatch('one',**args);self.assertEqual(self.calls,['attempt'])
        admission.revoke(args['ticket'],issuer=issuer)
        self.reject(lambda:outbox.dispatch('one',**args),'DENIED')

    def test_observer_explicit_scoped_synthetic_consent_and_no_raw_payload(self):
        observer=SyntheticObserver('demo',SCOPE)
        metadata=dict(project_id='demo',task_id='task',operation='validate',outcome='FAILED',
            source_digest=identity('synthetic-source'),synthetic=True,private=False)
        self.reject(lambda:observer.observe('one',metadata,**ACCESS),'DENIED')
        observer.consent(['task'],enabled=True,**ACCESS)
        for changes,code in ((dict(private=True),'DENIED'),(dict(synthetic=False),'DENIED'),
                             (dict(raw_transcript='synthetic-secret'),'INVALID_INPUT'),(dict(project_id='other'),'DENIED')):
            self.reject(lambda:observer.observe('bad',dict(metadata,**changes),**ACCESS),code)
        observer.observe('one',metadata,**ACCESS);observer.observe('one',metadata,**ACCESS)
        self.assertEqual(observer.candidates(**ACCESS),[])
        observer.observe('two',metadata,**ACCESS)
        result=observer.candidates(**ACCESS)
        self.assertEqual(result[0]['count'],2);self.assertEqual(result[0]['status'],'HUMAN_REVIEW_REQUIRED')
        self.assertEqual(result[0]['promotion'],'UNSUPPORTED')
        observer.consent(['task'],enabled=False,**ACCESS)
        self.reject(lambda:observer.observe('three',metadata,**ACCESS),'DENIED')
        self.assertEqual(observer.forget('task',**ACCESS),2);self.assertEqual(observer.candidates(**ACCESS),[])

    def test_observer_bounds_duplicate_identity_and_detached_candidate(self):
        observer=SyntheticObserver('demo',SCOPE,max_events=2)
        observer.consent(['task'],enabled=True,**ACCESS)
        metadata=dict(project_id='demo',task_id='task',operation='validate',outcome='FAILED',
            source_digest=identity('source'),synthetic=True,private=False)
        observer.observe('one',metadata,**ACCESS);observer.observe('two',metadata,**ACCESS)
        self.reject(lambda:observer.observe('three',metadata,**ACCESS),'INCOMPLETE')
        self.reject(lambda:observer.observe('one',dict(metadata,outcome='UNKNOWN'),**ACCESS),'CONFLICT')
        candidate=observer.candidates(**ACCESS);candidate[0]['count']=999
        self.assertEqual(observer.candidates(**ACCESS)[0]['count'],2)
        observer.consent(['a'+str(i) for i in range(127)],enabled=True,**ACCESS)
        self.reject(lambda:observer.consent(['extra'],enabled=True,**ACCESS),'INCOMPLETE')

    def test_hosts_cannot_be_pickled_and_pure_flow_never_performs_io(self):
        observer=SyntheticObserver('demo',SCOPE)
        for value in (observer,self.hooks):
            for operation in (lambda:pickle.dumps(value),lambda:copy.deepcopy(value)):
                with self.assertRaises(TypeError):operation()
        def denied(*a,**k):raise AssertionError('Automation attempted IO')
        with ExitStack() as stack:
            for target in ('builtins.open','io.open','os.open','pathlib.Path.open','socket.socket','subprocess.Popen',
                           'arexon.contracts.validation.registry'):
                stack.enter_context(patch(target,side_effect=denied))
            self.hooks.register_action('work',self.action,**ACCESS)
            scheduler=Scheduler('demo',SCOPE,self.hooks)
            scheduler.add('one','owner','work',0,enabled=True,**ACCESS)
            scheduler.tick(0,**ACCESS);scheduler.snapshot(**ACCESS)

if __name__=='__main__':unittest.main()
