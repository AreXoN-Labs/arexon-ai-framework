"""Bounded project memory over explicitly supplied, inert records.

Lexical retrieval is not AI/embedding search. Source pins and confidence are caller
claims, not publisher authentication or permissions. Scope binding does not grant
access: callers must separately enforce their live authority before supplying data.
Snapshots are caller-managed bytes, never crash-durable storage or delivery proof.
"""
from collections import OrderedDict
import re
import unicodedata

from arexon.contracts.validation import canonical, identity, require, strict_json


def _name(value):
    require(type(value) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}', value),
            'INVALID_INPUT memory identifier')
    return value


def _scope(value):
    require(type(value) is str and re.fullmatch(r'sha256:[0-9a-f]{64}', value),
            'INVALID_INPUT scope digest')
    return value


def _copy(value):
    return strict_json(canonical(value))


def _pin(value):
    canonical(value)
    require(type(value) is dict and set(value) == {'source_id', 'revision', 'digest'},
            'INVALID_INPUT source pin')
    _name(value['source_id'])
    require(type(value['revision']) is int and 1 <= value['revision'] <= 9007199254740991,
            'INVALID_INPUT source revision')
    _scope(value['digest'])
    return dict(value)


def _terms(text):
    return tuple(sorted(set(re.findall(r'\w+', unicodedata.normalize('NFKC', text).casefold()))))


class ProjectMemory:
    """Explicit retention: retain until forget/withdraw/change or caller disposal.

    No automatic eviction of facts: capacity exhaustion rejects the write rather
    than silently dropping required knowledge. Only query cache uses bounded LRU.
    Deletion covers this instance/export, not previously issued external copies.
    Instances require external synchronization if shared between threads.
    """

    def __init__(self, project_id, permission_scope, *, max_entries=256,
                 max_sources=256, max_text_bytes=262144, max_cache_entries=32):
        self._project = _name(project_id)
        self._scope = _scope(permission_scope)
        for value, maximum in ((max_entries, 512), (max_sources, 512),
                               (max_text_bytes, 524288), (max_cache_entries, 256)):
            require(type(value) is int and 1 <= value <= maximum, 'INVALID_INPUT memory bound')
        self._max_entries, self._max_sources = max_entries, max_sources
        self._max_text_bytes, self._max_cache = max_text_bytes, max_cache_entries
        self._sources, self._entries, self._cache = {}, {}, OrderedDict()
        self._hits, self._misses = 0, 0

    def _access(self, project_id, current_scope):
        _name(project_id)
        _scope(current_scope)
        require(project_id == self._project and current_scope == self._scope,
                'DENIED project or scope mismatch')

    def _checkpoint_capacity(self, sources, entries):
        # Reserve envelope overhead under the shared strict JSON ingress ceiling.
        size = sum(len(canonical(item)) for item in sources)
        size += sum(len(canonical(item)) for item in entries)
        require(size <= 983040, 'INCOMPLETE checkpoint capacity')

    def _invalidate(self, initial):
        removed = set(initial)
        while True:
            derived = {key for key, entry in self._entries.items()
                       if removed.intersection(entry['parents'])}
            if derived <= removed:
                break
            removed.update(derived)
        for key in removed:
            self._entries.pop(key, None)
        self._cache.clear()
        return sorted(removed)

    def set_source(self, source, *, project_id, current_scope):
        """Declare a current source pin; invalidate old facts if any pin changes."""
        self._access(project_id, current_scope)
        source = _pin(source)
        key = source['source_id']
        old = self._sources.get(key)
        if old == source:
            return []
        require(old is not None or len(self._sources) < self._max_sources,
                'INCOMPLETE source capacity')
        self._checkpoint_capacity([value for sid, value in self._sources.items() if sid != key]
                                  + [source], self._entries.values())
        affected = [eid for eid, value in self._entries.items()
                    if any(pin['source_id'] == key for pin in value['sources'])]
        removed = self._invalidate(affected)
        self._sources[key] = source
        return removed

    def withdraw_source(self, source_id, *, project_id, current_scope):
        self._access(project_id, current_scope)
        _name(source_id)
        affected = [eid for eid, value in self._entries.items()
                    if any(pin['source_id'] == source_id for pin in value['sources'])]
        removed = self._invalidate(affected)
        self._sources.pop(source_id, None)
        return removed

    def remember(self, entry_id, text, *, sources, transformation, confidence,
                 parents=None, project_id, current_scope):
        """Store exact supplied text, linked to declared source and parent pins.

        Derived text must preserve every parent's provenance. The module cannot
        establish that a factual claim is supported by those sources.
        """
        self._access(project_id, current_scope)
        value = self._validated_entry(entry_id, text, sources, transformation, confidence, parents)
        old = self._entries.get(entry_id)
        if old == value:
            return []
        require(old is not None or len(self._entries) < self._max_entries,
                'INCOMPLETE entry capacity')
        retained = [item for key, item in self._entries.items() if key != entry_id] + [value]
        self._text_capacity(retained)
        self._checkpoint_capacity(self._sources.values(), retained)
        removed = self._invalidate([entry_id] if old else [])
        self._entries[entry_id] = value
        return [key for key in removed if key != entry_id]

    def _text_capacity(self, entries):
        size = sum(len(item['text'].encode('utf-8')) for item in entries)
        require(size <= self._max_text_bytes, 'INCOMPLETE text capacity')

    def _validated_entry(self, entry_id, text, sources, transformation, confidence, parents):
        _name(entry_id)
        _name(transformation)
        canonical(text)  # Reject malformed Unicode and custom Python values safely.
        require(type(text) is str and 0 < len(text.encode('utf-8')) <= 65536,
                'INVALID_INPUT memory text')
        require(type(confidence) is int and 0 <= confidence <= 100,
                'INVALID_INPUT supplied confidence')
        require(type(sources) is list and 1 <= len(sources) <= 128,
                'INVALID_INPUT source list')
        pins = [_pin(value) for value in sources]
        require(len({pin['source_id'] for pin in pins}) == len(pins), 'CONFLICT duplicate source')
        require(all(self._sources.get(pin['source_id']) == pin for pin in pins),
                'DRIFT stale or unknown source')
        parents = [] if parents is None else parents
        require(type(parents) is list and len(parents) <= 128, 'INVALID_INPUT parent list')
        for parent in parents:
            _name(parent)
        require(len(set(parents)) == len(parents) and entry_id not in parents,
                'CONFLICT duplicate or self parent')
        require(all(parent in self._entries for parent in parents), 'INCOMPLETE missing parent')
        by_source = {pin['source_id']: pin for pin in pins}
        require(all(by_source.get(pin['source_id']) == pin for parent in parents
                    for pin in self._entries[parent]['sources']), 'INCOMPLETE parent provenance')
        # Replacing an ancestor with a descendant would create a cycle.
        pending, seen = list(parents), set()
        while pending:
            parent = pending.pop()
            require(parent != entry_id, 'CONFLICT provenance cycle')
            if parent not in seen:
                seen.add(parent)
                pending.extend(self._entries[parent]['parents'])
        return dict(entry_id=entry_id, text=text, sources=sorted(pins, key=lambda p:p['source_id']),
                    parents=sorted(parents), transformation=transformation, confidence=confidence,
                    project_id=self._project, permission_scope=self._scope, text_digest=identity(text))

    def get(self, entry_id, *, project_id, current_scope):
        self._access(project_id, current_scope)
        _name(entry_id)
        value = self._entries.get(entry_id)
        return None if value is None else _copy(value)

    def forget(self, entry_id, *, project_id, current_scope):
        """Remove a fact and its derived facts, including their cached visibility."""
        self._access(project_id, current_scope)
        _name(entry_id)
        return self._invalidate([entry_id] if entry_id in self._entries else [])

    def _ranked_ids(self, query, *, limit, project_id, current_scope):
        self._access(project_id, current_scope)
        canonical(query)
        require(type(query) is str and len(query.encode('utf-8')) <= 4096,
                'INVALID_INPUT query')
        limit = min(10, self._max_entries) if limit is None else limit
        require(type(limit) is int and 1 <= limit <= self._max_entries, 'INVALID_INPUT result limit')
        terms = _terms(query)
        require(bool(terms), 'INVALID_INPUT empty query')
        key = (terms, limit)
        hit = key in self._cache
        if hit:
            self._hits += 1
            ids = self._cache.pop(key)
        else:
            self._misses += 1
            ranked = []
            query_terms = set(terms)
            for entry_id, value in self._entries.items():
                score = len(query_terms.intersection(_terms(value['text'])))
                if score:
                    ranked.append((-score, entry_id))
            ids = tuple(eid for _, eid in sorted(ranked)[:limit])
        self._cache[key] = ids
        while len(self._cache) > self._max_cache:
            self._cache.popitem(last=False)
        return ids, hit

    def search(self, query, *, limit=None, project_id, current_scope):
        ids, hit = self._ranked_ids(query, limit=limit, project_id=project_id, current_scope=current_scope)
        return dict(entries=[_copy(self._entries[eid]) for eid in ids], cache_hit=hit,
                    retrieval='DETERMINISTIC_LEXICAL', current_authority='NOT_ADMITTED',
                    client_delivery='UNKNOWN', native_token_usage=None)

    def _cited_candidates(self, query, *, project_id, current_scope):
        """Return ranked fact IDs and detached pins, without copying fact bodies."""
        ids, _ = self._ranked_ids(query, limit=self._max_entries,
                                  project_id=project_id, current_scope=current_scope)
        return [(entry_id, tuple(pin.copy() for pin in self._entries[entry_id]['sources']))
                for entry_id in ids]

    def _source_pins(self, *, project_id, current_scope):
        self._access(project_id, current_scope)
        return {key: pin.copy() for key, pin in self._sources.items()}

    def _referenced_sources(self, *, project_id, current_scope):
        self._access(project_id, current_scope)
        return {pin['source_id'] for entry in self._entries.values() for pin in entry['sources']}

    def statistics(self, *, project_id, current_scope):
        self._access(project_id, current_scope)
        return dict(entries=len(self._entries), sources=len(self._sources),
                    text_bytes=sum(len(value['text'].encode('utf-8')) for value in self._entries.values()),
                    cache_entries=len(self._cache), cache_hits=self._hits, cache_misses=self._misses)

    def snapshot(self, *, project_id, current_scope):
        """Return checksummed representation; integrity is not authenticity."""
        self._access(project_id, current_scope)
        payload = dict(schema='arexon-project-memory-1', project_id=self._project,
                       permission_scope=self._scope, checkpoint_type='SUPPLIED_RECORDS',
                       included_state=['source_pins', 'facts', 'provenance'],
                       excluded_state=['permissions', 'query_cache', 'client_delivery', 'external_copies'],
                       durability='CALLER_MANAGED_BYTES',
                       sources=[self._sources[key] for key in sorted(self._sources)],
                       entries=[self._entries[key] for key in sorted(self._entries)])
        return canonical(dict(payload=payload, checksum=identity(payload)))

    @classmethod
    def from_snapshot(cls, raw, *, project_id, current_scope, current_sources, **limits):
        """Reload only when independent current source pins match the snapshot.

        A caller must reacquire source metadata through its authorized adapter.
        Passing back the snapshot's pins does not prove freshness or authorization.
        """
        envelope = strict_json(raw)
        require(type(envelope) is dict and set(envelope) == {'payload', 'checksum'},
                'INVALID_INPUT snapshot envelope')
        payload = envelope['payload']
        require(envelope['checksum'] == identity(payload), 'DRIFT snapshot checksum')
        memory = cls(project_id, current_scope, **limits)
        require(type(payload) is dict and set(payload) == {
            'schema', 'project_id', 'permission_scope', 'checkpoint_type', 'included_state',
            'excluded_state', 'durability', 'sources', 'entries'}, 'INVALID_INPUT snapshot shape')
        require(payload['schema'] == 'arexon-project-memory-1', 'UNSUPPORTED snapshot schema')
        memory._access(payload['project_id'], payload['permission_scope'])
        require(payload['checkpoint_type'] == 'SUPPLIED_RECORDS'
                and payload['included_state'] == ['source_pins', 'facts', 'provenance']
                and payload['excluded_state'] == ['permissions', 'query_cache', 'client_delivery', 'external_copies']
                and payload['durability'] == 'CALLER_MANAGED_BYTES', 'INVALID_INPUT checkpoint claims')
        require(type(current_sources) is list and len(current_sources) <= memory._max_sources,
                'INVALID_INPUT current sources')
        fresh = [_pin(pin) for pin in current_sources]
        require(len({pin['source_id'] for pin in fresh}) == len(fresh), 'CONFLICT duplicate source')
        require(type(payload['sources']) is list and len(payload['sources']) <= memory._max_sources,
                'INVALID_INPUT snapshot sources')
        stored = [_pin(pin) for pin in payload['sources']]
        require(len({pin['source_id'] for pin in stored}) == len(stored), 'CONFLICT duplicate source')
        require(sorted(stored, key=lambda p:p['source_id']) == sorted(fresh, key=lambda p:p['source_id']),
                'DRIFT snapshot source freshness')
        # Pins are already independently validated and unique. This is a new
        # private instance, so no established facts or cache entries can change.
        memory._sources = {source['source_id']: source for source in fresh}
        require(type(payload['entries']) is list and len(payload['entries']) <= memory._max_entries,
                'INVALID_INPUT snapshot entries')
        pending = {}
        fields = {'entry_id', 'text', 'sources', 'parents', 'transformation', 'confidence',
                  'project_id', 'permission_scope', 'text_digest'}
        for value in payload['entries']:
            require(type(value) is dict and set(value) == fields, 'INVALID_INPUT snapshot entry')
            _name(value['entry_id'])
            require(value['entry_id'] not in pending, 'CONFLICT duplicate entry')
            memory._access(value['project_id'], value['permission_scope'])
            require(value['text_digest'] == identity(value['text']), 'DRIFT text checksum')
            require(type(value['parents']) is list, 'INVALID_INPUT snapshot parents')
            for parent in value['parents']:
                _name(parent)
            pending[value['entry_id']] = value
        while pending:
            ready = sorted(key for key, value in pending.items()
                           if all(parent in memory._entries for parent in value['parents']))
            require(bool(ready), 'INCOMPLETE missing or cyclic snapshot parents')
            for key in ready:
                value = pending.pop(key)
                memory._entries[key] = memory._validated_entry(
                    key, value['text'], value['sources'], value['transformation'],
                    value['confidence'], value['parents'])
        # Capacity grows monotonically during reconstruction. Check the same
        # bounds once before publishing the private instance to the caller.
        memory._text_capacity(memory._entries.values())
        memory._checkpoint_capacity(memory._sources.values(), memory._entries.values())
        return memory
