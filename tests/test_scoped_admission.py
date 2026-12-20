"""Optional pure host approval checks; not authentication or native confinement."""
import copy
from contextlib import ExitStack
import json
import pickle
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from arexon.policies.admission import TrustedAdmissionHost, AdmissionTicket, scoped_intent, intent_key, configuration_plan
from arexon.contracts.validation import ContractError, identity


POLICY=identity('policy');CONFIG=identity('config')


def intent(**changes):
    values=dict(project_id='demo',actor_id='operator',task_id='task',action='state.write',
        resource_id='project-state',payload_digest=identity('payload'),config_digest=CONFIG,policy_digest=POLICY)
    values.update(changes)
    return scoped_intent(**values)


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.issuer=object();self.now=1000
        self.intent=intent()
        self.host=TrustedAdmissionHost(project_id='demo',actor_id='operator',
            policy_digest=POLICY,config_digest=CONFIG,issuer=self.issuer,
            host_ceiling=[intent_key(self.intent)],clock=lambda:self.now)

    def approve(self, **kwargs):
        return self.host.approve(self.intent,issuer=self.issuer,
            human_identity='operator',assurance='OPERATOR_ATTESTED',ttl_ms=10,**kwargs)

    def reject(self, action, code='DENIED'):
        with self.assertRaises(ContractError) as caught:action()
        self.assertEqual(caught.exception.code,code)

    def test_exact_live_approval_is_inert_and_expires_at_deadline(self):
        ticket=self.approve()
        receipt=self.host.check_approval(ticket,self.intent)
        self.assertEqual(receipt['grants_created'],0)
        self.assertEqual(receipt['authentication'],'NOT_PERFORMED_BY_FRAMEWORK')
        self.assertEqual(receipt['identity_assurance'],'OPERATOR_ATTESTED')
        self.now+=10_000_000
        self.reject(lambda:self.host.check_approval(ticket,self.intent))

    def test_changed_payload_revokes_old_ticket_and_json_cannot_restore_it(self):
        ticket=self.approve()
        receipt=self.host.check_approval(ticket,self.intent)
        self.reject(lambda:self.host.check_approval(ticket,intent(payload_digest=identity('changed'))),'DRIFT')
        self.reject(lambda:self.host.check_approval(ticket,self.intent))
        self.reject(lambda:self.host.check_approval(json.loads(json.dumps(receipt)),self.intent))

    def test_action_resource_task_actor_project_policy_and_config_are_exact(self):
        for change in (dict(action='state.read'),dict(resource_id='other'),dict(task_id='other'),
                       dict(actor_id='attacker'),dict(project_id='other'),
                       dict(config_digest=identity('other')),dict(policy_digest=identity('other'))):
            ticket=self.approve()
            self.reject(lambda:self.host.check_approval(ticket,intent(**change)),'DRIFT')
            self.reject(lambda:self.host.check_approval(ticket,self.intent))

    def test_unavailable_ui_or_lost_state_never_implies_approval(self):
        self.reject(lambda:self.host.check_approval(None,self.intent))
        self.reject(lambda:self.host.check_approval(dict(status='CURRENT',approved=True),self.intent))
        ticket=self.approve()
        other=TrustedAdmissionHost(project_id='demo',actor_id='operator',policy_digest=POLICY,
            config_digest=CONFIG,issuer=object(),host_ceiling=[intent_key(self.intent)],clock=lambda:self.now)
        self.reject(lambda:other.check_approval(ticket,self.intent))

    def test_only_opaque_trusted_host_issuer_can_issue_or_revoke(self):
        for issuer in (object(),{},'CURRENT',None):
            self.reject(lambda:self.host.approve(self.intent,issuer=issuer,human_identity='operator',
                assurance='OPERATOR_ATTESTED'))
        self.reject(lambda:TrustedAdmissionHost(project_id='demo',actor_id='operator',
            policy_digest=POLICY,config_digest=CONFIG,issuer={},host_ceiling=[]))
        self.reject(lambda:self.host.approve(intent(project_id='other'),issuer=self.issuer,
            human_identity='operator',assurance='DECLARED'))
        self.reject(lambda:self.host.approve(intent(actor_id='attacker'),issuer=self.issuer,
            human_identity='attacker',assurance='OPERATOR_ATTESTED'))
        self.assertEqual(self.host.export_receipts(),[])

    def test_claimed_human_identity_is_recorded_without_authentication(self):
        ticket=self.host.approve(self.intent,issuer=self.issuer,human_identity='claimed-person',assurance='DECLARED')
        receipt=self.host.check_approval(ticket,self.intent)
        self.assertEqual(receipt['details']['human_identity'],'claimed-person')
        self.assertEqual(receipt['identity_assurance'],'DECLARED')
        self.assertEqual(receipt['authentication'],'NOT_PERFORMED_BY_FRAMEWORK')
        self.assertEqual(receipt['authority'],'RECEIPT_DATA_ONLY')

    def test_revocation_cancellation_close_and_expiration_never_restore(self):
        ticket=self.approve()
        self.assertTrue(self.host.revoke(ticket,issuer=self.issuer))
        self.assertFalse(self.host.revoke(ticket,issuer=self.issuer))
        self.reject(lambda:self.host.check_approval(ticket,self.intent))
        ticket=self.approve();self.host.cancel()
        self.reject(lambda:self.host.check_approval(ticket,self.intent))
        self.reject(lambda:self.approve())
        self.host.close();self.reject(lambda:self.host.export_receipts())

    def test_ticket_and_host_copy_pickle_json_and_forgery_are_rejected(self):
        ticket=self.approve()
        for value in (ticket,self.host):
            for operation in (lambda:copy.copy(value),lambda:copy.deepcopy(value),
                              lambda:pickle.dumps(value),lambda:json.dumps(value)):
                with self.assertRaises(TypeError):operation()
        with self.assertRaises(TypeError):ticket._serial=999
        forged=object.__new__(AdmissionTicket)
        self.reject(lambda:self.host.check_approval(forged,self.intent))
        self.reject(lambda:AdmissionTicket(self.host,1,object()))
        object.__setattr__(ticket,'_serial',999)
        self.reject(lambda:self.host.check_approval(ticket,self.intent))

    def test_current_ceiling_can_only_narrow_and_revokes_matching_tickets(self):
        second=intent(resource_id='second')
        keys=[intent_key(self.intent),intent_key(second)]
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',config_digest=CONFIG,
            policy_digest=POLICY,issuer=self.issuer,host_ceiling=keys,clock=lambda:self.now)
        one=host.approve(self.intent,issuer=self.issuer,human_identity='operator',assurance='DECLARED')
        two=host.approve(second,issuer=self.issuer,human_identity='operator',assurance='DECLARED')
        self.assertEqual(host.restrict_ceiling([intent_key(second)],issuer=self.issuer),1)
        self.reject(lambda:host.check_approval(one,self.intent))
        self.assertEqual(host.check_approval(two,second)['grants_created'],0)
        self.reject(lambda:host.restrict_ceiling(keys,issuer=self.issuer))
        self.reject(lambda:host.approve(self.intent,issuer=self.issuer,human_identity='operator',assurance='DECLARED'))

    def test_source_discovery_never_creates_trust_and_content_change_invalidates(self):
        capabilities=[intent_key(self.intent)]
        def plan(source='source',content='content'):
            return configuration_plan(project_id='demo',actor_id='operator',task_id='task',
                config_id='config',source_digest=identity(source),content_digest=identity(content),
                capabilities=capabilities,config_digest=CONFIG,policy_digest=POLICY)
        discovery=plan()
        self.assertEqual(discovery['trust'],'NOT_ADMITTED')
        self.assertEqual(self.host.export_receipts(),[])
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',config_digest=CONFIG,
            policy_digest=POLICY,issuer=self.issuer,host_ceiling=capabilities+[intent_key(discovery['intent'])],clock=lambda:self.now)
        self.reject(lambda:host.check_configuration(discovery,discovery))
        ticket=host.trust_configuration(discovery,issuer=self.issuer)
        receipt=host.check_configuration(ticket,discovery)
        self.assertEqual(receipt['activation'],'NOT_PERFORMED')
        self.assertEqual(receipt['grants_created'],0)
        self.reject(lambda:host.check_configuration(ticket,plan(content='changed')),'DRIFT')
        self.reject(lambda:host.check_configuration(ticket,discovery))

    def test_config_cannot_activate_imported_current_claims_or_request_wider_rights(self):
        plan=configuration_plan(project_id='demo',actor_id='operator',task_id='task',config_id='config',
            source_digest=identity('source'),content_digest=identity('content'),capabilities=[],
            config_digest=CONFIG,policy_digest=POLICY)
        changed=copy.deepcopy(plan);changed['trust']='CURRENT'
        self.reject(lambda:self.host.trust_configuration(changed,issuer=self.issuer),'DRIFT')
        changed=copy.deepcopy(plan);changed['details']['content_digest']=identity('changed')
        self.reject(lambda:self.host.trust_configuration(changed,issuer=self.issuer),'DRIFT')
        wide=configuration_plan(project_id='demo',actor_id='operator',task_id='task',config_id='config',
            source_digest=identity('source'),content_digest=identity('content'),
            capabilities=[intent_key(intent(resource_id='ungranted'))],config_digest=CONFIG,policy_digest=POLICY)
        self.reject(lambda:self.host.trust_configuration(wide,issuer=self.issuer))

    def test_resource_revocation_invalidates_configuration_using_that_resource(self):
        plan=configuration_plan(project_id='demo',actor_id='operator',task_id='task',config_id='config',
            source_digest=identity('source'),content_digest=identity('content'),capabilities=[intent_key(self.intent)],
            config_digest=CONFIG,policy_digest=POLICY)
        trust_key=intent_key(plan['intent'])
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',config_digest=CONFIG,
            policy_digest=POLICY,issuer=self.issuer,host_ceiling=[intent_key(self.intent),trust_key],clock=lambda:self.now)
        ticket=host.trust_configuration(plan,issuer=self.issuer)
        self.assertEqual(host.restrict_ceiling([trust_key],issuer=self.issuer),1)
        self.reject(lambda:host.check_configuration(ticket,plan))

    def test_change_context_invalidates_all_old_tickets_but_noop_preserves_them(self):
        ticket=self.approve()
        self.host.change_context(config_digest=CONFIG,policy_digest=POLICY,issuer=self.issuer)
        self.host.check_approval(ticket,self.intent)
        self.host.change_context(config_digest=identity('changed'),policy_digest=POLICY,issuer=self.issuer)
        self.reject(lambda:self.host.check_approval(ticket,self.intent))
        self.reject(lambda:self.approve(),'DRIFT')

    def test_clock_regression_fails_closed_and_long_uptime_has_relative_deadlines(self):
        ticket=self.approve();self.now-=1
        self.reject(lambda:self.host.check_approval(ticket,self.intent),'DRIFT')
        self.reject(lambda:self.approve())
        self.now=10**18
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',policy_digest=POLICY,
            config_digest=CONFIG,issuer=self.issuer,host_ceiling=[intent_key(self.intent)],clock=lambda:self.now)
        ticket=host.approve(self.intent,issuer=self.issuer,human_identity='operator',assurance='DECLARED',ttl_ms=1)
        self.assertEqual(host.check_approval(ticket,self.intent)['issued_ns'],0)
        self.now+=1_000_000
        self.reject(lambda:host.check_approval(ticket,self.intent))

    def test_clock_failure_invalidates_issued_tickets_without_raw_error_disclosure(self):
        failed=[False]
        def clock():
            if failed[0]:raise RuntimeError('synthetic-sensitive-error')
            return self.now
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',policy_digest=POLICY,
            config_digest=CONFIG,issuer=self.issuer,host_ceiling=[intent_key(self.intent)],clock=clock)
        ticket=host.approve(self.intent,issuer=self.issuer,human_identity='operator',assurance='DECLARED')
        failed[0]=True
        self.reject(lambda:host.check_approval(ticket,self.intent),'UNAVAILABLE')
        failed[0]=False
        self.reject(lambda:host.check_approval(ticket,self.intent))

    def test_invalid_clock_return_never_restores_a_previously_valid_ticket(self):
        tick=[1000]
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',policy_digest=POLICY,
            config_digest=CONFIG,issuer=self.issuer,host_ceiling=[intent_key(self.intent)],clock=lambda:tick[0])
        ticket=host.approve(self.intent,issuer=self.issuer,human_identity='operator',assurance='DECLARED')
        tick[0]=True
        self.reject(lambda:host.check_approval(ticket,self.intent),'INVALID_INPUT')
        tick[0]=1000
        self.reject(lambda:host.check_approval(ticket,self.intent))

    def test_configuration_with_inconsistent_mutated_content_revokes_previous_ticket(self):
        plan=configuration_plan(project_id='demo',actor_id='operator',task_id='task',config_id='config',
            source_digest=identity('source'),content_digest=identity('content'),capabilities=[],
            config_digest=CONFIG,policy_digest=POLICY)
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',policy_digest=POLICY,
            config_digest=CONFIG,issuer=self.issuer,host_ceiling=[intent_key(plan['intent'])],clock=lambda:self.now)
        ticket=host.trust_configuration(plan,issuer=self.issuer)
        changed=copy.deepcopy(plan);changed['details']['content_digest']=identity('changed')
        self.reject(lambda:host.check_configuration(ticket,changed),'DRIFT')
        self.reject(lambda:host.check_configuration(ticket,plan))

    def test_supplied_intent_and_ceiling_are_copied_before_issuance(self):
        value=intent();keys=[list(intent_key(value))]
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',policy_digest=POLICY,
            config_digest=CONFIG,issuer=self.issuer,host_ceiling=keys,clock=lambda:self.now)
        ticket=host.approve(value,issuer=self.issuer,human_identity='operator',assurance='DECLARED')
        keys.clear();value['resource_id']='mutated'
        self.assertEqual(host.check_approval(ticket,self.intent)['grants_created'],0)

    def test_lifetime_capacity_and_bad_ingress_are_bounded_without_partial_issue(self):
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',policy_digest=POLICY,
            config_digest=CONFIG,issuer=self.issuer,host_ceiling=[intent_key(self.intent)],clock=lambda:self.now,max_tickets=1)
        ticket=host.approve(self.intent,issuer=self.issuer,human_identity='operator',assurance='DECLARED',ttl_ms=1)
        self.reject(lambda:host.approve(self.intent,issuer=self.issuer,human_identity='operator',assurance='DECLARED'),'INCOMPLETE')
        self.now+=1_000_000
        host.approve(self.intent,issuer=self.issuer,human_identity='operator',assurance='DECLARED')
        for ttl in (True,0,600001):
            self.reject(lambda:self.host.approve(self.intent,issuer=self.issuer,human_identity='operator',assurance='DECLARED',ttl_ms=ttl),'INVALID_INPUT')
        for change in (dict(action='unknown.action'),dict(payload_digest='CURRENT'),dict(project_id='\ud800')):
            self.reject(lambda:intent(**change),'UNSUPPORTED' if 'action' in change else 'INVALID_INPUT')
        changed=dict(self.intent,status='CURRENT')
        self.reject(lambda:self.host.approve(changed,issuer=self.issuer,human_identity='operator',assurance='DECLARED'),'INVALID_INPUT')

    def test_total_metadata_capacity_rejects_without_revoking_existing_tickets(self):
        keys=[('metadata.read','r'+'x'*190+str(index),identity(index)) for index in range(400)]
        plan=configuration_plan(project_id='demo',actor_id='operator',task_id='task',config_id='config',
            source_digest=identity('source'),content_digest=identity('content'),capabilities=keys,
            config_digest=CONFIG,policy_digest=POLICY)
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',policy_digest=POLICY,
            config_digest=CONFIG,issuer=self.issuer,host_ceiling=keys+[intent_key(plan['intent'])],clock=lambda:self.now)
        tickets=[]
        for _ in range(10):
            try:tickets.append(host.trust_configuration(plan,issuer=self.issuer))
            except ContractError as error:
                self.assertEqual(error.code,'INCOMPLETE');break
        self.assertGreater(len(tickets),0);self.assertLess(len(tickets),10)
        self.assertEqual(len(host.export_receipts()),len(tickets))
        for ticket in tickets:self.assertEqual(host.check_configuration(ticket,plan)['grants_created'],0)

    def test_purpose_separation_and_detached_receipts(self):
        ticket=self.approve()
        receipt=self.host.check_approval(ticket,self.intent)
        receipt['details']['human_identity']='forged'
        self.assertEqual(self.host.check_approval(ticket,self.intent)['details']['human_identity'],'operator')
        self.reject(lambda:self.host.check_reference(ticket,self.intent,target_id='target',audience='audience'))

    def test_synthetic_reference_target_task_audience_rotation_and_redaction(self):
        def reference(ref):
            details=dict(reference_id=ref,target_id='local-provider',audience='task-client')
            return intent(action='metadata.read',resource_id='broker-ref',payload_digest=identity(details))
        old,new=reference('synthetic-old'),reference('synthetic-new')
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',policy_digest=POLICY,
            config_digest=CONFIG,issuer=self.issuer,host_ceiling=[intent_key(old),intent_key(new)],clock=lambda:self.now,max_tickets=1)
        token=host.register_reference(old,reference_id='synthetic-old',target_id='local-provider',
            audience='task-client',issuer=self.issuer)
        self.assertEqual(host.check_reference(token,old,target_id='local-provider',audience='task-client')['reference_id'],'synthetic-old')
        exported=json.dumps(host.export_receipts())
        self.assertNotIn('synthetic-old',exported);self.assertIn('[REDACTED]',exported)
        self.reject(lambda:host.check_reference(token,old,target_id='other',audience='task-client'))
        token2=host.register_reference(new,reference_id='synthetic-new',target_id='local-provider',
            audience='task-client',issuer=self.issuer,replace=token)
        self.reject(lambda:host.check_reference(token,old,target_id='local-provider',audience='task-client'))
        self.assertEqual(host.check_reference(token2,new,target_id='local-provider',audience='task-client')['credential_value'],None)
        self.reject(lambda:host.check_reference(token2,intent(action='metadata.read',resource_id='broker-ref',
            payload_digest=new['payload_digest'],task_id='other'),target_id='local-provider',audience='task-client'),'DRIFT')

    def test_invalid_reference_rotation_preserves_valid_old_reference(self):
        details=dict(reference_id='synthetic',target_id='target',audience='audience')
        value=intent(action='metadata.read',payload_digest=identity(details))
        host=TrustedAdmissionHost(project_id='demo',actor_id='operator',policy_digest=POLICY,
            config_digest=CONFIG,issuer=self.issuer,host_ceiling=[intent_key(value)],clock=lambda:self.now)
        ticket=host.register_reference(value,issuer=self.issuer,**details)
        self.reject(lambda:host.register_reference(value,issuer=self.issuer,replace={},**details))
        self.reject(lambda:host.register_reference(value,issuer=self.issuer,replace=ticket,ttl_ms=0,**details),'INVALID_INPUT')
        self.assertEqual(host.check_reference(ticket,value,target_id='target',audience='audience')['reference_id'],'synthetic')

    def test_no_io_native_grants_authentication_or_action_registry_changes(self):
        from arexon.policies import ACTIONS
        original=set(ACTIONS)
        def denied(*args,**kwargs):raise AssertionError('Admission attempted IO/native grant')
        with ExitStack() as stack:
            for target in ('builtins.open','io.open','os.open','pathlib.Path.open','socket.socket',
                           'subprocess.Popen','arexon.policies.TrustedOperation',
                           'arexon.contracts.validation.registry'):
                stack.enter_context(patch(target,side_effect=denied))
            ticket=self.approve()
            self.host.check_approval(ticket,self.intent)
            self.host.export_receipts()
            self.host.restrict_ceiling([],issuer=self.issuer)
        self.assertEqual(set(ACTIONS),original)


if __name__=='__main__':unittest.main()
