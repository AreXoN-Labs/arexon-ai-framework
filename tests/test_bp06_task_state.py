from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from test_bp04 import example
from test_bp05_mvp import fixture

from arexon.cli import result_for
from arexon.cli.local import ACTOR, CONFIG, POLICY
from arexon.cli.task_state import TaskLedger
from arexon.cli.verification import VerificationCLIHost
from arexon.contracts.validation import ContractError, canonical, identity, validate_record
from arexon.policies.admission import TrustedAdmissionHost, intent_key
from arexon.verification import TaskGate


class DurableTaskStateTests(unittest.TestCase):
    def test_exact_review_survives_reopen_but_cannot_replace_live_approval(self):
        setup, packet, sources = fixture()
        task = packet['task']
        source, artifact = packet['subjects']
        packet['acceptance']['checks'][0]['expected_digest'] = source['digest']
        acceptance = canonical(packet['acceptance'])
        artifact.update(digest=identity(packet['acceptance']), byte_length=len(acceptance))
        raw_by_id = dict(sources, **{task['acceptance_artifact_id']: acceptance})

        with TemporaryDirectory() as work:
            root = Path(work).resolve()
            project_root = root/'project'
            project_root.mkdir()
            state = root/'state'
            project = example('Project')
            ledger = TaskLedger(project_root, state, project)
            ledger.initialize()
            for item in (source, artifact, task):
                ledger._append(item, ledger.inspect(), 0, {})

            key = task['record_id']
            with self.assertRaises(ContractError):
                ledger.advance(key, 'VERIFIED', expected_revision=1)
            started = ledger.advance(key, 'STARTED', expected_revision=1)
            self.assertEqual(started['revision'], 2)
            with self.assertRaises(ContractError):
                ledger.advance(key, 'CLAIMED', expected_revision=1)
            with self.assertRaises(ContractError):
                ledger.advance(key, 'OBSERVED', expected_revision=2)
            observed_digest = identity('available exact observer evidence')
            intent = ledger.observation_intent(key, evidence_digest=observed_digest)
            issuer = object()
            observer = TrustedAdmissionHost(
                project_id=intent['project_id'], actor_id=ACTOR, config_digest=CONFIG,
                policy_digest=POLICY, issuer=issuer, host_ceiling=[intent_key(intent)],
            )
            ticket = observer.approve(intent, issuer=issuer, human_identity='distinct-observer',
                                      assurance='DECLARED')
            with self.assertRaises(ContractError):
                ledger.observe(key, evidence_digest=observed_digest, admission=observer, ticket=ticket)
            ticket = observer.approve(intent, issuer=issuer, human_identity='distinct-observer',
                                      assurance='OPERATOR_ATTESTED')
            ledger.observe(key, evidence_digest=observed_digest, admission=observer, ticket=ticket)
            current = ledger.get_record(key)
            issuer = object()
            gate = TaskGate(
                task, packet['acceptance'], packet['subjects'], contracts=setup['contracts'],
                read_subject=lambda record: (1, raw_by_id[record['record_id']]) if record['record_id'] in raw_by_id else None,
                observe_instructions=lambda record: identity('observed original pages'),
                verify_review=lambda ticket, intent: admission.check_approval(ticket, intent),
                author_id=task['owner']['actor_id'], actor_id=ACTOR,
                config_digest=CONFIG, policy_digest=POLICY,
            )
            intent = gate.review_intent(current)
            admission = TrustedAdmissionHost(
                project_id=intent['project_id'], actor_id=intent['actor_id'],
                config_digest=intent['config_digest'], policy_digest=intent['policy_digest'],
                issuer=issuer, host_ceiling=[intent_key(intent)],
            )
            ticket = admission.approve(intent, issuer=issuer, human_identity='distinct-reviewer',
                                       assurance='OPERATOR_ATTESTED')
            host = VerificationCLIHost(lambda _: (current, gate, ticket), ledger=ledger)
            with patch.object(gate, '_scope', dict(gate._scope, config_digest=identity('other config'))):
                with self.assertRaises(ContractError):
                    ledger.record_review(key, gate, ticket)
            value, _ = result_for(['verify', 'record', '--task', key], None, verification_host=host)
            validate_record(value)
            self.assertEqual(value['outcome'], 'OK')
            historical = ledger.record_review(key, gate, ticket)
            self.assertEqual(value['record_refs'][0], historical['record_id'])
            self.assertTrue(ledger.record_review(key, gate, ticket)['replayed'])
            fresh_host = TaskLedger(project_root, state, project)
            record = fresh_host.get_record(historical['record_id'])
            self.assertEqual(record['freshness'], 'UNVERIFIED')
            with self.assertRaises(ContractError):
                fresh_host.verify_task(key, gate, record)
            unavailable = raw_by_id.pop(task['acceptance_artifact_id'])
            refusal, _ = result_for(['verify', 'evaluate', '--task', key], None,
                                    verification_host=host)
            self.assertEqual(refusal['outcome'], 'INCOMPLETE')
            with self.assertRaises(ContractError):
                result_for(['verify', 'complete', '--task', key], None, verification_host=host)
            self.assertEqual(fresh_host.get_record(key)['state'], 'OBSERVED')
            self.assertEqual(unavailable, acceptance)
            raw_by_id[task['acceptance_artifact_id']] = b'changed artifact'
            with self.assertRaises(ContractError):
                fresh_host.verify_task(key, gate, ticket)
            self.assertEqual(fresh_host.get_record(key)['state'], 'OBSERVED')
            raw_by_id[task['acceptance_artifact_id']] = acceptance
            host = VerificationCLIHost(lambda _: (current, gate, ticket), ledger=fresh_host)
            value, _ = result_for(['verify', 'complete', '--task', key], None,
                                  verification_host=host)
            validate_record(value)
            self.assertEqual(value['outcome'], 'OK')
            self.assertEqual(value['record_refs'][0], key)
            self.assertEqual(fresh_host.get_record(key)['state'], 'VERIFIED')
            self.assertEqual(fresh_host.get_record(key)['revision'], 4)
            self.assertEqual(fresh_host.get_record(historical['record_id']), record)
