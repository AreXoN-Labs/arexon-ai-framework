"""Explicit project facts persisted through the existing C02/owned-file contracts.

This trusted host adapter stores only caller-supplied facts and source references.
It does not mine conversations, change C06 metadata storage, execute sources or
restore permissions. Checksums and owner labels are consistency, not authentication.
Current source bytes are reacquired before restored facts become visible.
"""
import hashlib
import os
import re
from pathlib import Path
import uuid

from arexon.context.memory import ProjectMemory
from arexon.contracts.validation import ContractError, canonical, identity, require, strict_json, validate_record
from arexon.policies import TrustedOperation, portable_path
from arexon.readers.snapshot import _read
from arexon.workflows.operations import Change, OwnedChanges, OperationError, _read as _owned_read


_LIMIT = 1048576
_SOURCE_LIMIT = 16 * 1024 * 1024
_PAYLOAD_FIELDS = {'format', 'project_id', 'permission_scope', 'owner', 'root_binding',
                   'generation', 'references', 'memory', 'retention', 'authority'}


def _digest(raw):
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def _source_id(path):
    return 'file:' + hashlib.sha256(path.encode('utf-8')).hexdigest()


class WorkspaceMemory:
    """Host-owned source ceiling and a separate, explicitly chosen storage root.

    Both roots must exist. Methods use ordinary unchanged host permissions. The
    caller supplies fresh roots, project, owner and scope; imported JSON cannot
    construct this object. Cooperative writers must use this adapter. Standard
    POSIX rename is not compare-and-swap against a hostile same-user editor.
    """

    def __init__(self, project, root, state_root, *, owner, permission_scope,
                 source_paths, actor, policy_digest, config_digest,
                 state_path='memory.json'):
        validate_record(project)
        require(project['record_type'] == 'Project', 'INVALID_INPUT project')
        require(type(owner) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}', owner),
                'INVALID_INPUT memory owner')
        # Reuse the pure memory input contract for project/scope validation.
        self._memory = ProjectMemory(project['project_id'], permission_scope)
        require(type(source_paths) in (tuple, list) and len(source_paths) <= 256,
                'INVALID_INPUT source ceiling')
        for path in source_paths:
            portable_path(path)
        require(len(set(source_paths)) == len(source_paths), 'CONFLICT source ceiling')
        portable_path(state_path)
        require('/' not in state_path, 'INVALID_INPUT direct storage filename')
        portable_path(state_path + '.previous')
        self._project = strict_json(canonical(project))
        self._project_bytes = canonical(project)
        self.root, self.state_root = Path(root), Path(state_root)
        require(self.root.is_absolute() and self.state_root.is_absolute(), 'INVALID_INPUT absolute memory roots')
        self.owner, self.permission_scope = owner, permission_scope
        self._actor, self._policy, self._config = actor, policy_digest, config_digest
        self._ceiling = frozenset(source_paths)
        self.path, self.previous_path = state_path, state_path + '.previous'
        self._references, self._observed, self._previous = {}, None, None
        self._pending_invalidations = set()
        self._generation, self._loaded = 0, False
        self._access = dict(project_id=project['project_id'], current_scope=permission_scope)
        with self._operation(self.root, []) as operation:
            self._source_root_id = operation._root_identity
        with OwnedChanges(str(self.state_root), owner) as manager:
            self._storage_root_id = manager._root_id
        require(self._source_root_id != self._storage_root_id,
                'INVALID_INPUT separate memory storage root required')
        self._binding = identity(dict(project_id=project['project_id'], root_id=project['root_id'],
            instance_id=project['origin_instance_id'], source_root=list(self._source_root_id),
            storage_root=list(self._storage_root_id), owner=owner, permission_scope=permission_scope))
        self._host_binding = (owner, permission_scope, actor, policy_digest, config_digest,
                              str(self.root), str(self.state_root), state_path, tuple(sorted(self._ceiling)))

    def __reduce__(self):
        raise TypeError('Workspace memory hosts are not serialized authority')

    @classmethod
    def open(cls, project, root, state_root, **options):
        instance = cls(project, root, state_root, **options)
        instance._load()
        return instance

    def _operation(self, root, keys):
        return TrustedOperation(project=self._project, root=root, actor=self._actor,
            grants=keys, host_ceiling=keys, policy_digest=self._policy,
            config_digest=self._config, deadline_ms=30000)

    def _current(self, *, check_storage=True):
        require(canonical(self._project) == self._project_bytes and
            self._host_binding == (self.owner, self.permission_scope, self._actor,
                self._policy, self._config, str(self.root), str(self.state_root), self.path, tuple(sorted(self._ceiling))) and
            self.previous_path == self.path + '.previous' and
            self._access == dict(project_id=self._project['project_id'], current_scope=self.permission_scope),
            'DENIED changed memory host scope')
        with self._operation(self.root, []) as operation:
            require(operation._root_identity == self._source_root_id, 'DENIED source root changed')
        if check_storage:
            with OwnedChanges(str(self.state_root), self.owner) as manager:
                require(manager._root_id == self._storage_root_id, 'DENIED storage root changed')

    def _state_bytes(self):
        # Both descriptors below are checked before acquiring either generation.
        self._current(check_storage=False)
        keys = [('state.read', path, identity(dict(memory=self._binding, path=path)))
                for path in (self.path, self.previous_path)]
        with self._operation(self.state_root, keys) as operation:
            require(operation._root_identity == self._storage_root_id, 'DENIED storage root changed')
            with OwnedChanges(str(self.state_root), self.owner, max_bytes=4 * _LIMIT) as manager:
                require(manager._root_id == self._storage_root_id, 'DENIED storage root changed')
                result = []
                for key in keys:
                    cap = operation.authorize(*key)
                    operation.require(cap, *key)
                    raw = manager._observe(key[1])
                    require(raw is None or len(raw) <= _LIMIT, 'INCOMPLETE memory bytes')
                    operation.require(cap, *key)
                    result.append(raw)
                return tuple(result)

    def _decode(self, raw, *, require_ceiling=True):
        require(type(raw) is bytes and 0 < len(raw) <= _LIMIT, 'INCOMPLETE memory bytes')
        value = strict_json(raw)
        require(type(value) is dict and set(value) == {'payload', 'checksum'}, 'INVALID_INPUT memory envelope')
        payload = value['payload']
        require(value['checksum'] == identity(payload), 'DRIFT memory checksum')
        require(type(payload) is dict and set(payload) == _PAYLOAD_FIELDS,
                'INVALID_INPUT memory payload')
        require(payload['format'] == 'arexon-workspace-memory-1', 'UNSUPPORTED memory format')
        require((payload['project_id'], payload['permission_scope'], payload['owner'], payload['root_binding']) ==
            (self._project['project_id'], self.permission_scope, self.owner, self._binding),
            'DENIED memory binding')
        require(payload['retention'] == 'CURRENT_AND_PREVIOUS_EXPLICIT_FACTS' and
                payload['authority'] == 'DATA_ONLY_NOT_AUTHENTICATED', 'INVALID_INPUT memory claims')
        require(type(payload['generation']) is int and 1 <= payload['generation'] <= 9007199254740991,
                'INVALID_INPUT memory generation')
        require(type(payload['references']) is list and len(payload['references']) <= 256,
                'INVALID_INPUT memory references')
        references = {}
        for row in payload['references']:
            require(type(row) is dict and set(row) == {'source_id', 'path'},
                    'INVALID_INPUT memory reference')
            path = row['path']; portable_path(path)
            require(not require_ceiling or path in self._ceiling, 'DENIED source outside current host ceiling')
            require(row['source_id'] == _source_id(path) and row['source_id'] not in references,
                    'CONFLICT memory source identity')
            references[row['source_id']] = path
        # This is integrity/provenance reconstruction only. These echoed pins are
        # never called fresh: _refresh_memory reacquires every FILE before exposure.
        snapshot = canonical(payload['memory'])
        require(type(payload['memory']) is dict and type(payload['memory'].get('payload')) is dict,
                'INVALID_INPUT stored memory envelope')
        sources = payload['memory']['payload'].get('sources')
        require(type(sources) is list, 'INVALID_INPUT stored memory sources')
        memory = ProjectMemory.from_snapshot(snapshot, current_sources=sources, **self._access)
        require(set(references) == {row['source_id'] for row in sources},
                'INCOMPLETE memory source references')
        return memory, references, payload['generation']

    def _pins(self, references, old, *, allow_missing=False):
        keys = []
        for source_id, path in sorted(references.items()):
            require(path in self._ceiling and source_id == _source_id(path), 'DENIED source ceiling')
            keys.append(('source.read', path, identity(dict(memory=self._binding, path=path))))
        pins, total = [], 0
        with self._operation(self.root, keys) as operation:
            require(operation._root_identity == self._source_root_id, 'DENIED source root changed')
            for key, (source_id, path) in zip(keys, sorted(references.items())):
                cap = operation.authorize(*key); operation.require(cap, *key)
                raw = _read(operation, portable_path(path), _SOURCE_LIMIT, allow_missing=allow_missing)
                operation.require(cap, *key)
                if raw is None:
                    continue
                total += len(raw)
                require(total <= _SOURCE_LIMIT, 'INCOMPLETE cited source bytes')
                digest = _digest(raw); previous = old.get(source_id)
                revision = 1 if previous is None else previous['revision'] + (digest != previous['digest'])
                require(revision <= 9007199254740991, 'INCOMPLETE source revision')
                pins.append(dict(source_id=source_id, revision=revision, digest=digest))
        return pins

    def _refresh_memory(self, memory, references):
        self._drop_unused(memory, references)
        old = memory._source_pins(**self._access)
        removed = set()
        pins = self._pins(references, old, allow_missing=True)
        for source_id in sorted(references.keys() - {pin['source_id'] for pin in pins}):
            removed.update(memory.withdraw_source(source_id, **self._access))
            references.pop(source_id)
        for pin in pins:
            if pin['source_id'] in references:
                removed.update(memory.set_source(pin, **self._access))
        self._drop_unused(memory, references)
        return sorted(removed)

    def _drop_unused(self, memory, references):
        used = memory._referenced_sources(**self._access)
        for key in sorted(set(references) - used):
            memory.withdraw_source(key, **self._access)
            references.pop(key)

    def _load(self, *, withdraw_path=None, drop_entry=None, verify_stable=False):
        current, previous = self._state_bytes()
        removed = []
        if current is None:
            require(previous is None, 'INCOMPLETE previous generation requires explicit restore')
        else:
            memory, references, generation = self._decode(current)
            if withdraw_path is not None:
                source_id = _source_id(withdraw_path)
                removed = memory.withdraw_source(source_id, **self._access)
                references.pop(source_id, None)
            if drop_entry is not None:
                removed = sorted(set(removed) | set(memory.forget(drop_entry, **self._access)))
            removed = sorted(set(removed) | set(self._refresh_memory(memory, references)))
        if previous is not None:
            self._decode(previous, require_ceiling=False)  # Binding/integrity only; never expose its facts.
        if verify_stable:
            require(self._state_bytes() == (current, previous),
                    'CONFLICT memory edited during initial refresh')
        if current is not None:
            self._memory, self._references, self._generation = memory, references, generation
        self._observed, self._previous, self._loaded = current, previous, True
        self._pending_invalidations.update(removed)
        return removed

    def refresh(self):
        if not self._loaded:
            self._load(verify_stable=True)
        else:
            current, previous = self._state_bytes()
            require(current == self._observed and previous == self._previous,
                    'CONFLICT memory edited since opening')
            self._pending_invalidations.update(self._refresh_memory(self._memory, self._references))
        removed = sorted(self._pending_invalidations)
        self._pending_invalidations.clear()
        return removed

    def remember(self, entry_id, text, *, paths, transformation='explicit-fact-v1',
                 confidence=100, parents=None):
        """Remember exact explicit text; source support remains the caller's claim."""
        return self._remember_facts([(entry_id, text, paths, transformation, confidence, parents)])

    def remember_many(self, facts):
        """Stage explicit owner facts together using a shared source observation."""
        require(type(facts) in (tuple, list) and 1 <= len(facts) <= 20, 'INVALID_INPUT fact batch')
        prepared = []
        ids = set()
        for fact in facts:
            require(type(fact) is dict and set(fact) == {'id', 'text', 'sources'}
                    and type(fact['id']) is str and fact['id'] not in ids, 'INVALID_INPUT distinct facts')
            ids.add(fact['id'])
            prepared.append((fact['id'], fact['text'], fact['sources'], 'explicit-fact-v1', 100, None))
        try:
            return self._remember_facts(prepared)
        except ContractError as error:
            if len(prepared) == 1 or error.code != 'INCOMPLETE':
                raise

        # A combined observation can reach capacity while the ordered writes
        # fit individually (for example a replaced fact frees an old source).
        raw = self._memory.snapshot(**self._access)
        original = ProjectMemory.from_snapshot(raw, current_sources=strict_json(raw)['payload']['sources'],
                                               **self._access)
        references = dict(self._references)
        pending = set(self._pending_invalidations)
        removed = set()
        try:
            for fact in prepared:
                removed.update(self._remember_facts([fact]))
        except BaseException:
            self._memory, self._references, self._pending_invalidations = original, references, pending
            raise
        return sorted(removed)

    def _remember_facts(self, facts):
        self.refresh()
        references = dict(self._references)
        for _, _, paths, _, _, _ in facts:
            require(type(paths) in (tuple, list) and 1 <= len(paths) <= 128,
                    'INVALID_INPUT fact source paths')
            for path in paths:
                portable_path(path)
                require(path in self._ceiling, 'DENIED fact source ceiling')
                references[_source_id(path)] = path
        raw = self._memory.snapshot(**self._access)
        sources = strict_json(raw)['payload']['sources']
        memory = ProjectMemory.from_snapshot(raw, current_sources=sources, **self._access)
        pins = self._pins(references, {row['source_id']: row for row in sources})
        removed = set()
        for pin in pins:
            removed.update(memory.set_source(pin, **self._access))
        by_id = {pin['source_id']: pin for pin in pins}
        for entry_id, text, paths, transformation, confidence, parents in facts:
            selected = {_source_id(path) for path in paths}
            for parent in (() if parents is None else parents):
                entry = memory.get(parent, **self._access)
                require(entry is not None, 'INCOMPLETE missing memory parent')
                selected.update(row['source_id'] for row in entry['sources'])
            removed.update(memory.remember(entry_id, text, sources=[by_id[key] for key in sorted(selected)],
                transformation=transformation, confidence=confidence, parents=parents, **self._access))
        self._memory, self._references = memory, references
        return sorted(removed)

    def search(self, query, *, limit=None):
        removed = self.refresh()
        return dict(self._memory.search(query, limit=limit, **self._access),
                    invalidated_entry_ids=removed, storage='EXPLICIT_PROJECT_FACTS',
                    source_observation='REACQUIRED_FILE_BYTES_SAME_HANDLE', grants_restored=False)

    @staticmethod
    def _recall_result(entries, citations, invalidated, retrieval):
        return dict(entries=entries, cited_sources=citations, invalidated_entry_ids=invalidated,
                    storage='EXPLICIT_PROJECT_FACTS', retrieval=retrieval,
                    source_observation='REACQUIRED_FILE_BYTES_SAME_HANDLE',
                    current_authority='NOT_ADMITTED', client_delivery='UNKNOWN',
                    native_token_usage=None, grants_restored=False)

    def recall(self, entry_id):
        """Read one explicit fact with fresh pins for its complete cited lineage."""
        if not self._loaded:
            batch = self.recall_many([entry_id])
            return self._recall_result(batch['entries'], batch['cited_sources'],
                                       batch['invalidated_entry_ids'], 'EXACT_FACT_ID')
        invalidated = self.refresh()
        entry = self._memory.get(entry_id, **self._access)
        citations = {} if entry is None else {
            pin['source_id']: self._references[pin['source_id']] for pin in entry['sources']}
        return self._recall_result([] if entry is None else [entry], citations,
                                   invalidated, 'EXACT_FACT_ID')

    def _read_only_snapshot(self):
        require(not self._loaded, 'CONFLICT a fresh read-only memory handle is required')
        current, previous = self._state_bytes()
        if current is None:
            require(previous is None, 'INCOMPLETE previous generation requires explicit restore')
            memory, references = self._memory, {}
        else:
            memory, references, _ = self._decode(current)
        if previous is not None:
            self._decode(previous, require_ceiling=False)
        return (current, previous), memory, references

    def _observed_source_issues(self, pins, references):
        expected = {pin['source_id']: pin for pin in pins}
        if not expected:
            return {}
        selected = {key: references[key] for key in expected}
        observed = {pin['source_id']: pin for pin in self._pins(selected, expected, allow_missing=True)}
        return {key: dict(path=references[key], status='MISSING' if key not in observed else 'CHANGED')
                for key in expected if observed.get(key) != expected[key]}

    def search_relevant(self, query, *, limit=10):
        """Read only the cited lineage of matching facts from one stored generation."""
        state, memory, references = self._read_only_snapshot()
        require(type(limit) is int and 1 <= limit <= memory._max_entries, 'INVALID_INPUT result limit')
        matches = memory._cited_candidates(query, **self._access)
        issues = self._observed_source_issues((pin for _, pins in matches for pin in pins), references)
        require(self._state_bytes() == state, 'CONFLICT memory edited during search')
        current, stale = [], []
        for entry_id, pins in matches:
            if any(pin['source_id'] in issues for pin in pins):
                stale.append(entry_id)
            elif len(current) < limit:
                current.append(memory.get(entry_id, **self._access))
        cited = {pin['source_id']: references[pin['source_id']] for entry in current for pin in entry['sources']}
        return dict(self._recall_result(current, cited, sorted(stale), 'DETERMINISTIC_LEXICAL'),
                    cache_hit=False, source_scope='MATCHED_CITATIONS_CHECKED')

    def recall_many(self, entry_ids):
        """Read up to eight fact IDs from one stored snapshot on a fresh handle."""
        require(type(entry_ids) in (tuple, list) and 1 <= len(entry_ids) <= 8
                and all(type(key) is str for key in entry_ids)
                and len(set(entry_ids)) == len(entry_ids), 'INVALID_INPUT distinct recall IDs')
        state, memory, references = self._read_only_snapshot()
        entries = {key: memory.get(key, **self._access) for key in entry_ids}
        issues = self._observed_source_issues(
            (pin for entry in entries.values() if entry is not None for pin in entry['sources']), references)
        require(self._state_bytes() == state, 'CONFLICT memory edited during recall')

        results, surviving, citations, invalidated = [], [], {}, []
        for key, entry in entries.items():
            sources = [] if entry is None else [pin['source_id'] for pin in entry['sources']]
            affected = [source for source in sources if source in issues]
            if affected:
                invalidated.append(key)
            elif entry is not None:
                surviving.append(entry)
                citations.update({source: references[source] for source in sources})
            status = 'STALE' if affected else 'NOT_FOUND' if entry is None else 'CURRENT'
            results.append(dict(entry_id=key, status=status, affected_source_ids=affected))
        return dict(self._recall_result(surviving, citations, invalidated, 'EXACT_FACT_IDS'),
                    results=results, source_issues=issues)

    def forget(self, entry_id):
        if not self._loaded:
            removed = self._load(drop_entry=entry_id)
            self._pending_invalidations.clear()
            return removed
        current, previous = self._state_bytes()
        require(current == self._observed and previous == self._previous, 'CONFLICT memory edited since opening')
        raw = self._memory.snapshot(**self._access)
        memory = ProjectMemory.from_snapshot(raw,
            current_sources=strict_json(raw)['payload']['sources'], **self._access)
        references = dict(self._references)
        removed = set(memory.forget(entry_id, **self._access))
        removed.update(self._refresh_memory(memory, references))
        self._memory, self._references = memory, references
        removed.update(self._pending_invalidations); self._pending_invalidations.clear()
        return sorted(removed)

    def withdraw(self, path):
        """Explicit withdrawal works even if a cited source is now absent."""
        portable_path(path); require(path in self._ceiling, 'DENIED source ceiling')
        if not self._loaded:
            removed = self._load(withdraw_path=path)
            self._pending_invalidations.clear()
            return removed
        current, previous = self._state_bytes()
        require(current == self._observed and previous == self._previous, 'CONFLICT memory edited since opening')
        source_id = _source_id(path)
        removed = self._memory.withdraw_source(source_id, **self._access)
        self._references.pop(source_id, None)
        self._drop_unused(self._memory, self._references)
        return removed

    def _encoded(self, generation):
        payload = dict(format='arexon-workspace-memory-1', project_id=self._project['project_id'],
            permission_scope=self.permission_scope, owner=self.owner, root_binding=self._binding,
            generation=generation, references=[dict(source_id=key, path=self._references[key])
                                               for key in sorted(self._references)],
            memory=strict_json(self._memory.snapshot(**self._access)),
            retention='CURRENT_AND_PREVIOUS_EXPLICIT_FACTS', authority='DATA_ONLY_NOT_AUTHENTICATED')
        raw = canonical(dict(payload=payload, checksum=identity(payload)))
        require(len(raw) <= _LIMIT, 'INCOMPLETE memory snapshot bytes')
        return raw

    def save(self):
        invalidated = self.refresh()
        if self._observed is not None and self._encoded(self._generation) == self._observed:
            return dict(status='UNCHANGED', generation=self._generation, digest=_digest(self._observed),
                        invalidated_entry_ids=invalidated)
        require(self._generation < 9007199254740991, 'INCOMPLETE generation limit')
        raw = self._encoded(self._generation + 1)
        changes = []
        if self._observed is not None and self._previous != self._observed:
            changes.append(Change(self.previous_path, self._previous, self._observed))
        changes.append(Change(self.path, self._observed, raw))
        with OwnedChanges(str(self.state_root), self.owner, max_bytes=4 * _LIMIT) as manager:
            require(manager._root_id == self._storage_root_id, 'DENIED storage root changed')
            operation_id = 'memory-' + uuid.uuid4().hex
            plan = manager.plan(operation_id, changes, publication_order=[row.path for row in changes])
            receipt = manager.apply(plan)
            require(receipt['status'] == 'APPLIED', 'INCOMPLETE memory publication requires reconciliation')
            require(manager._observe(self.path) == raw, 'DRIFT memory publication')
            expected_previous = self._observed if self._observed is not None else self._previous
            require(manager._observe(self.previous_path) == expected_previous, 'DRIFT previous memory generation')
            # Only completed adapter-owned journal copies are redundant after both
            # generations are re-read. Unknown/partial journals are never removed.
            cleanup = 'PRUNED_VERIFIED_COMPLETED_JOURNAL'
            try:
                self._prune_completed(manager, operation_id, receipt)
            except (OSError, ContractError, OperationError):
                # The acknowledged current/previous bytes are saved. Preserve an
                # uncertain cleanup target; do not turn completed data publication
                # into an alleged rollback or blindly delete unfamiliar artifacts.
                cleanup = 'RETAINED_REQUIRES_REVIEW'
        self._previous = expected_previous
        self._observed, self._generation = raw, self._generation + 1
        return dict(status='SAVED', generation=self._generation, digest=_digest(raw),
                    previous_available=self._previous is not None,
                    atomicity='PER_FILE_ONLY_CURRENT_PUBLISHED_LAST', power_loss_qualification='NOT_RUN',
                    journal_retention=cleanup, operation_id=operation_id, invalidated_entry_ids=invalidated)

    @staticmethod
    def _prune_completed(manager, operation_id, receipt):
        require(receipt['status'] == 'APPLIED' and all(row['state'] == 'APPLIED' for row in receipt['files']),
                'INCOMPLETE unacknowledged memory write')
        # Existing no-follow, owner-checked journal lock anchors all cleanup.
        plan = manager._plans[operation_id]
        with manager._journal(plan, create=False) as journal:
            require(manager._load(journal, plan) == receipt, 'DRIFT memory journal receipt')
            expected = {'journal.json'} | {'owned-before-' + str(index)
                for index, row in enumerate(receipt['files']) if row['before'] is not None}
            names = []
            with os.scandir(journal) as entries:
                for entry in entries:
                    require(entry.name in expected,
                            'CONFLICT unknown memory journal artifact')
                    require(entry.is_file(follow_symlinks=False), 'DENIED memory journal artifact')
                    names.append(entry.name)
            require(set(names) == expected, 'DRIFT memory journal artifacts')
            for name in names:
                if name.startswith('owned-before-'):
                    index = int(name.rsplit('-', 1)[1])
                    raw = _owned_read(journal, name, 4 * _LIMIT)
                    require(raw is not None and _digest(raw) == receipt['files'][index]['before'],
                            'DRIFT memory retained backup')
            for name in names:
                os.unlink(name, dir_fd=journal)
            os.fsync(journal)
        # The owner marker and lock are retained. Empty completion-directory removal
        # cannot follow a link, and an unexpected concurrent entry prevents removal.
        base = os.open('.arexon-operations', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=manager._fd)
        try:
            os.rmdir(operation_id, dir_fd=base); os.fsync(base)
        finally:
            os.close(base)

    def verify_storage_binding(self):
        """Validate retained generations before enabling access; return no facts or grants."""
        current, previous = self._state_bytes()
        require(current is not None or previous is None,
                'INCOMPLETE previous memory generation requires explicit restore')
        for raw in (current, previous):
            if raw is not None:
                self._decode(raw, require_ceiling=False)

    def checkpoints(self):
        """Read exact snapshot identities without consuming their facts or altering state."""
        current, previous = self._state_bytes()
        return dict(current=None if current is None else dict(
                        generation=self._decode(current)[2], digest=_digest(current)),
                    previous=None if previous is None else dict(
                        generation=self._decode(previous)[2], digest=_digest(previous)),
                    scope='EXACT_LOCAL_MEMORY_SNAPSHOTS', grants_restored=False)

    def restore_previous(self, *, expected_digest=None):
        """Explicitly republish a fresh-validated previous snapshot as a new generation."""
        current, previous = self._state_bytes()
        require(previous is not None, 'UNAVAILABLE previous memory generation')
        if expected_digest is not None:
            require(_digest(previous) == expected_digest, 'CONFLICT previous memory checkpoint changed')
        if self._loaded:
            require(current == self._observed and previous == self._previous, 'CONFLICT memory edited since opening')
        current_generation = self._decode(current, require_ceiling=False)[2] if current is not None else 0
        memory, references, old_generation = self._decode(previous)
        invalidated = self._refresh_memory(memory, references)
        self._memory, self._references = memory, references
        self._observed, self._previous = current, previous
        self._generation, self._loaded = max(current_generation, old_generation), True
        result = self.save()
        return dict(result, restored_from_generation=old_generation, grants_restored=False,
                    external_effects='NOT_REPLAYED',
                    invalidated_entry_ids=sorted(set(invalidated) | set(result['invalidated_entry_ids'])))

    def statistics(self):
        removed = self.refresh()
        return dict(self._memory.statistics(**self._access), generation=self._generation,
                    previous_available=self._previous is not None, invalidated_entry_ids=removed,
                    native_token_usage=None, retention='CURRENT_AND_PREVIOUS_EXPLICIT_FACTS')
