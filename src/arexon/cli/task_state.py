"""Trusted host composition for historical reviews and task-state revisions."""


import re

from arexon.cli.local import ACTOR, CONFIG, POLICY
from arexon.cli.recovery import ProjectRecovery
from arexon.contracts import header
from arexon.contracts.validation import ContractError, identity, require
from arexon.evidence import references
from arexon.policies.admission import TrustedAdmissionHost, scoped_intent
from arexon.state import ProjectStore, append_intent
from arexon.verification import TaskGate


_OPERATOR_TRANSITIONS = {
    'PLANNED': {'STARTED', 'CLAIMED', 'BLOCKED', 'CANCELLED'},
    'BLOCKED': {'PLANNED', 'CANCELLED'},
    'STARTED': {'CLAIMED', 'FAILED', 'CANCELLED', 'UNKNOWN_EFFECT'},
    'CLAIMED': {'FAILED', 'CANCELLED', 'UNKNOWN_EFFECT'},
}


class TaskLedger(ProjectRecovery):
    """Persist metadata through C06. Historical records never authorize actions."""

    def _read_task(self, task_id):
        build, scope = self._plan()
        read = ('state.read', self.project['project_id'], identity(scope))
        with self._operation([read]) as op:
            cap = op.authorize(*read)
            with ProjectStore.open(op, self.state, scope, cap, build=build) as store:
                snapshot = store.inspect(cap)
                task = store.get(cap, task_id)
                require(task['record_type'] == 'Task', 'INVALID_INPUT task identity')
        return task, snapshot

    def get_record(self, record_id):
        build, scope = self._plan()
        read = ('state.read', self.project['project_id'], identity(scope))
        with self._operation([read]) as op:
            cap = op.authorize(*read)
            with ProjectStore.open(op, self.state, scope, cap, build=build) as store:
                return store.get(cap, record_id)

    def _append(self, record, snapshot, previous_revision, bound_edges, before_write=None):
        build, scope = self._plan()
        read = ('state.read', self.project['project_id'], identity(scope))
        with self._operation([read]) as op:
            cap = op.authorize(*read)
            with ProjectStore.open(op, self.state, scope, cap, build=build) as store:
                require(store.inspect(cap)['generation'] == snapshot['generation'],
                        'CONFLICT state changed during preparation')
                edges = dict(bound_edges)
                for record_id in sorted(references(record) - edges.keys()):
                    edges[record_id] = (store.get(cap, record_id)['revision'], 'REQUIRES')
        token = identity(record)[7:]
        params = dict(expected_revision=previous_revision,
                      expected_generation=snapshot['generation'], fence=snapshot['fence'],
                      operation_id='op-'+token[:32], idempotency_key='task-'+token,
                      edges=[(key, revision, relation)
                             for key, (revision, relation) in sorted(edges.items())])
        intent = append_intent(scope, record, actor=ACTOR, policy_digest=POLICY,
                               config_digest=CONFIG, **params)
        write = ('state.write', params['operation_id'], intent)
        with self._operation([read, write]) as op:
            with ProjectStore.open(op, self.state, scope, op.authorize(*read), build=build) as store:
                if before_write is not None:
                    before_write()
                persisted = store.append(op.authorize(*write), record, **params)
        return dict(persisted, operation_id=params['operation_id'])

    def advance(self, task_id, target, *, expected_revision):
        task, snapshot = self._read_task(task_id)
        require(type(expected_revision) is int and task['revision'] == expected_revision,
                'CONFLICT task revision')
        require(type(target) is str, 'INVALID_INPUT target state')
        require(target in _OPERATOR_TRANSITIONS.get(task['state'], ()),
                'DENIED invalid task transition')
        return self._transition(task, snapshot, target)

    def _observation_intent(self, task, evidence_digest):
        require(task['state'] in ('STARTED', 'CLAIMED'), 'DENIED invalid observation transition')
        require(type(evidence_digest) is str and re.fullmatch(r'sha256:[0-9a-f]{64}', evidence_digest),
                'INVALID_INPUT observation evidence digest')
        _, scope = self._plan()
        return scoped_intent(project_id=task['project_id'], actor_id=ACTOR,
                             task_id=task['record_id'], action='evidence.attach',
                             resource_id=task['record_id'], config_digest=CONFIG, policy_digest=POLICY,
                             payload_digest=identity({'task': identity(task), 'state': identity(scope),
                                                      'observation': evidence_digest}))

    def observation_intent(self, task_id, *, evidence_digest):
        task, _ = self._read_task(task_id)
        return self._observation_intent(task, evidence_digest)

    def observe(self, task_id, *, evidence_digest, admission, ticket):
        task, snapshot = self._read_task(task_id)
        require(type(admission) is TrustedAdmissionHost, 'DENIED trusted observer admission')
        receipt = admission.check_approval(ticket, self._observation_intent(task, evidence_digest))
        require(receipt['identity_assurance'] == 'OPERATOR_ATTESTED', 'DENIED observer assurance')
        return self._transition(task, snapshot, 'OBSERVED', before_write=lambda: admission.check_approval(
            ticket, self._observation_intent(task, evidence_digest)))

    def _transition(self, task, snapshot, target, review=None, before_write=None):
        record = dict(task, state=target, revision=task['revision']+1,
                      created_at=header('Task', 'tsk-')['created_at'])
        edges = {task['record_id']: (task['revision'], 'DERIVED_FROM')}
        if review is not None:
            edges[review['record_id']] = (review['revision'], 'REQUIRES')
        return dict(self._append(record, snapshot, task['revision'], edges, before_write), state=target)

    def _review_record(self, task, gate, ticket):
        require(type(gate) is TaskGate, 'DENIED trusted task gate required')
        gate.require_scope(project_id=task['project_id'], actor_id=ACTOR,
                           config_digest=CONFIG, policy_digest=POLICY)
        outcome = gate.evaluate(task, review=ticket)
        require(outcome['status'] == 'ELIGIBLE', 'INCOMPLETE fresh independent review')
        reviewer = outcome['reviewer_id']
        record = header('VerificationResult', 'ver-')
        key = identity({
            'project': task['project_id'], 'task': task['record_id'],
            'evidence': outcome['evidence_digest'], 'reviewer': reviewer,
        })
        def actor(actor_id, role):
            return dict(actor_id=actor_id, role=role, assurance='LOCAL_OPERATOR_ATTESTED',
                        evidence_ids=[])
        record.update(record_id='ver-'+key[7:39], project_id=task['project_id'],
                      task_id=task['record_id'], author=actor(task['owner']['actor_id'], 'AUTHOR'),
                      reviewer=actor(reviewer, 'REVIEWER'), review_type='HUMAN', evidence_ids=[],
                      reviewed_digest=outcome['evidence_digest'],
                      requirement_ids=sorted(outcome['checks']),
                      independence='ROLE_DISTINCT_OPERATOR_ATTESTED', status='PASS',
                      freshness='UNVERIFIED',
                      limitations=['Historical review. Fresh host approval is required for verification.'])
        return record

    @staticmethod
    def _same_review(old, new):
        return {k: v for k, v in old.items() if k != 'created_at'} == {
            k: v for k, v in new.items() if k != 'created_at'}

    def record_review(self, task_id, gate, ticket):
        task, snapshot = self._read_task(task_id)
        record = self._review_record(task, gate, ticket)
        try:
            old = self.get_record(record['record_id'])
        except ContractError as error:
            if error.code != 'UNAVAILABLE':
                raise
        else:
            require(self._same_review(old, record), 'DRIFT archived review')
            return dict(record_id=record['record_id'], revision=1, replayed=True)
        return self._append(record, snapshot, 0, {task_id: (task['revision'], 'REVIEWS')},
                            lambda: self._require_current_review(task, gate, ticket, record))

    def verify_task(self, task_id, gate, ticket):
        task, snapshot = self._read_task(task_id)
        expected = self._review_record(task, gate, ticket)
        stored = self.get_record(expected['record_id'])
        require(self._same_review(stored, expected), 'DRIFT archived review')
        return self._transition(task, snapshot, 'VERIFIED', review=stored,
                                before_write=lambda: self._require_current_review(task, gate, ticket, stored))

    def _require_current_review(self, task, gate, ticket, stored):
        require(self._same_review(stored, self._review_record(task, gate, ticket)),
                'DRIFT current review before write')
