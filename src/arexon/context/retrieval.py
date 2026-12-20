"""Pure bounded corpus retrieval, delegation and source-linked graph metadata.

No IO, inference, execution, permission minting or delivery claim. Callers supply
already authorized bytes/current scope and independently admitted recipient filters.
A citation verifies excerpt identity, not truth, publisher identity or access rights.
"""
import ast
import hashlib

from arexon.context.memory import ProjectMemory, _copy, _name, _pin, _terms
from arexon.contracts.validation import canonical, identity, require


def _ids(values, maximum=512):
    require(type(values) is list and len(values) <= maximum, 'INVALID_INPUT record IDs')
    for value in values:
        _name(value)
    require(len(set(values)) == len(values), 'CONFLICT duplicate record ID')
    return set(values)


def _bound(value, maximum, minimum=1):
    require(type(value) is int and minimum <= value <= maximum, 'INVALID_INPUT retrieval bound')
    return value


def _source_bytes(raw, source):
    source = _pin(source)
    require(type(raw) is bytes and 0 < len(raw) <= 262144, 'INVALID_INPUT source bytes')
    require(source['digest'] == 'sha256:' + hashlib.sha256(raw).hexdigest(), 'DRIFT source bytes')
    return source


class ProjectCorpus:
    """In-memory companion to ProjectMemory; no second persistence/authority store.

    Retain until delete/source withdrawal/change or disposal. ProjectMemory owns
    bounded facts, lineage and cache; this layer adds inert citation/graph metadata.
    The recipient filter narrows supplied data, never grants or widens host access.
    Previous external exports cannot be recalled by deleting this instance's data.
    """

    def __init__(self, project_id, permission_scope, *, max_records=256,
                 max_sources=256, max_text_bytes=262144, max_cache_entries=32):
        self._maximum = _bound(max_records, 512)
        self._memory = ProjectMemory(project_id, permission_scope,
            max_entries=max_records, max_sources=max_sources,
            max_text_bytes=max_text_bytes, max_cache_entries=max_cache_entries)
        self._metadata = {}

    def _access(self, project_id, current_scope):
        self._memory.statistics(project_id=project_id, current_scope=current_scope)

    def _remove_metadata(self, removed):
        for key in removed:
            self._metadata.pop(key, None)
        return removed

    def set_source(self, source, *, project_id, current_scope):
        return self._remove_metadata(self._memory.set_source(source,
            project_id=project_id, current_scope=current_scope))

    def withdraw_source(self, source_id, *, project_id, current_scope):
        return self._remove_metadata(self._memory.withdraw_source(source_id,
            project_id=project_id, current_scope=current_scope))

    def _store(self, record_id, text, metadata, sources, parents, access):
        _name(record_id)
        canonical(metadata)
        old = self._metadata.get(record_id)
        if old is not None:
            require(old['kind'] == metadata['kind'], 'CONFLICT record kind')
            previous = self._memory.get(record_id, **access)
            if (old != metadata or previous['text'] != text
                    or previous['sources'] != sorted(sources, key=lambda pin:pin['source_id'])
                    or previous['parents'] != sorted(parents)):
                require(metadata['version'] > old['version'], 'CONFLICT record version')
        # Reserve a separate bounded metadata envelope as well as memory's bounds.
        size = len(canonical(metadata)) + sum(len(canonical(value))
            for key, value in self._metadata.items() if key != record_id)
        require(size <= 262144, 'INCOMPLETE corpus metadata capacity')
        removed = self._memory.remember(record_id, text, sources=sources,
            parents=parents, transformation='corpus-' + metadata['kind'].lower() + '-' + identity(metadata),
            confidence=metadata['confidence'], **access)
        self._remove_metadata(removed)
        self._metadata[record_id] = _copy(metadata)
        return removed

    def put_chunk(self, record_id, raw, *, source, start_line=1, end_line=None,
                  version=1, mandatory=False, active_constraint=False,
                  sensitivity='PROJECT', confidence=100, project_id, current_scope):
        """Extract exact cited lines from explicitly supplied, digest-checked bytes.

        Marked mandatory/active constraints are never silently dropped by retrieval.
        SECRET input is rejected rather than retained or accidentally exported.
        """
        access = dict(project_id=project_id, current_scope=current_scope)
        self._access(**access)
        source = _source_bytes(raw, source)
        require(type(sensitivity) is str and sensitivity in ('PUBLIC', 'PROJECT', 'SECRET'),
                'INVALID_INPUT sensitivity')
        require(sensitivity != 'SECRET', 'DENIED secret corpus input')
        require(type(mandatory) is bool and type(active_constraint) is bool,
                'INVALID_INPUT constraint flags')
        _bound(version, 9007199254740991)
        _bound(confidence, 100, 0)
        try:
            text = raw.decode('utf-8', errors='strict')
        except UnicodeError:
            require(False, 'UNSUPPORTED binary corpus source')
        require('\x00' not in text, 'UNSUPPORTED binary corpus source')
        lines = text.splitlines(keepends=True)
        end_line = len(lines) if end_line is None else end_line
        _bound(start_line, len(lines))
        _bound(end_line, len(lines))
        require(end_line >= start_line, 'INVALID_INPUT citation range')
        excerpt = ''.join(lines[start_line-1:end_line])
        metadata = dict(kind='CHUNK', version=version, mandatory=mandatory,
            active_constraint=active_constraint, confidence=confidence,
            sensitivity=sensitivity, citation=dict(source=source,
            start_line=start_line, end_line=end_line))
        return self._store(record_id, excerpt, metadata, [source], [], access)

    def _parent_sources(self, parent_ids, sources, access):
        pins = {_pin(pin)['source_id']: _pin(pin) for pin in sources}
        require(len(pins) == len(sources), 'CONFLICT duplicate source')
        for key in parent_ids:
            record = self._memory.get(key, **access)
            require(record is not None, 'INCOMPLETE graph parent')
            for pin in record['sources']:
                require(pin['source_id'] not in pins or pins[pin['source_id']] == pin,
                        'DRIFT graph source conflict')
                pins[pin['source_id']] = pin
        return sorted(pins.values(), key=lambda pin:pin['source_id'])

    def put_entity(self, record_id, label, *, sources, version=1, parents=None,
                   confidence=50, project_id, current_scope):
        access = dict(project_id=project_id, current_scope=current_scope)
        self._access(**access)
        canonical(label)
        require(type(label) is str and 0 < len(label.encode('utf-8')) <= 4096,
                'INVALID_INPUT entity label')
        _bound(version, 9007199254740991)
        _bound(confidence, 100, 0)
        parents = [] if parents is None else parents
        _ids(parents, 128)
        require(type(sources) is list and len(sources) <= 128, 'INVALID_INPUT graph sources')
        pins = self._parent_sources(parents, sources, access)
        metadata = dict(kind='ENTITY', version=version, label=label, confidence=confidence,
                        link_trust='UNVERIFIED')
        return self._store(record_id, label, metadata, pins, parents, access)

    def put_relation(self, record_id, subject_id, predicate, object_id, *, sources=None,
                     version=1, confidence=50, project_id, current_scope):
        access = dict(project_id=project_id, current_scope=current_scope)
        self._access(**access)
        for value in (subject_id, predicate, object_id):
            _name(value)
        require(all(self._metadata.get(key, {}).get('kind') == 'ENTITY'
                    for key in (subject_id, object_id)), 'INCOMPLETE relation endpoint')
        _bound(version, 9007199254740991)
        _bound(confidence, 100, 0)
        sources = [] if sources is None else sources
        require(type(sources) is list and len(sources) <= 128, 'INVALID_INPUT graph sources')
        parents = sorted({subject_id, object_id})
        pins = self._parent_sources(parents, sources, access)
        metadata = dict(kind='RELATION', version=version, subject_id=subject_id,
            predicate=predicate, object_id=object_id, confidence=confidence, link_trust='UNVERIFIED')
        return self._store(record_id, subject_id + ' ' + predicate + ' ' + object_id,
                           metadata, pins, parents, access)

    def delete(self, record_id, *, project_id, current_scope):
        return self._remove_metadata(self._memory.forget(record_id,
            project_id=project_id, current_scope=current_scope))

    def _export(self, record_id, access):
        fact = self._memory.get(record_id, **access)
        require(fact is not None and record_id in self._metadata, 'DRIFT corpus fact')
        return dict(record_id=record_id, text=fact['text'], sources=fact['sources'],
                    project_id=fact['project_id'], permission_scope=fact['permission_scope'],
                    parents=fact['parents'], transformation=fact['transformation'],
                    text_digest=fact['text_digest'], **_copy(self._metadata[record_id]))

    def retrieve(self, query, *, permitted_ids, required_ids=None, max_bytes=65536,
                 limit=None, project_id, current_scope):
        access = dict(project_id=project_id, current_scope=current_scope)
        self._access(**access)
        permitted = _ids(permitted_ids)
        required = _ids([] if required_ids is None else required_ids)
        required |= {key for key, value in self._metadata.items()
                     if value.get('mandatory') or value.get('active_constraint')}
        require(required <= self._metadata.keys(), 'INCOMPLETE required corpus record')
        require(required <= permitted, 'DENIED required context outside recipient filter')
        require(all(self._metadata[key]['kind'] == 'CHUNK' for key in required),
                'INVALID_INPUT required non-chunk record')
        _bound(max_bytes, 262144)
        limit = min(10, self._maximum) if limit is None else limit
        _bound(limit, self._maximum)
        # Fetch the complete bounded candidate set so post-filtering cannot hide
        # a permitted hit behind a high-ranked but excluded record.
        matches = self._memory.search(query, limit=self._maximum, **access)
        candidates = [entry['entry_id'] for entry in matches['entries']
                      if entry['entry_id'] in permitted
                      and self._metadata[entry['entry_id']]['kind'] == 'CHUNK']
        ordered = sorted(required)
        records = [self._export(key, access) for key in ordered]
        result = dict(status='READY' if candidates or required else 'MISS',
            records=records, query_miss=not bool(candidates), answer=None,
            retrieval='DETERMINISTIC_LEXICAL', provenance='BYTE_BOUND_EXCERPTS_OR_DECLARED_GRAPH',
            required_ids=ordered, omitted_optional=0, cache_hit=matches['cache_hit'],
            current_authority='NOT_ADMITTED', client_delivery='UNKNOWN', native_token_usage=None)
        require(len(canonical(result)) <= max_bytes, 'INCOMPLETE required context byte budget')
        optional_count = 0
        for key in candidates:
            if key in required:
                continue
            if optional_count >= limit:
                result['omitted_optional'] += 1
                continue
            record = self._export(key, access)
            result['records'].append(record)
            if len(canonical(result)) > max_bytes:
                result['records'].pop()
                result['omitted_optional'] += 1
            else:
                optional_count += 1
        if result['omitted_optional']:
            result['status'] = 'PARTIAL'
        require(len(canonical(result)) <= max_bytes, 'INCOMPLETE context envelope byte budget')
        return result

    def statistics(self, *, project_id, current_scope):
        result = self._memory.statistics(project_id=project_id, current_scope=current_scope)
        result['kinds'] = {kind:sum(value['kind'] == kind for value in self._metadata.values())
                           for kind in ('CHUNK', 'ENTITY', 'RELATION')}
        return result

    def delegate(self, query, *, recipient_id, max_bytes=65536, **kwargs):
        _name(recipient_id)
        result = self.retrieve(query, max_bytes=max_bytes, **kwargs)
        result['recipient_id'] = recipient_id
        require(len(canonical(result)) <= max_bytes, 'INCOMPLETE delegated context byte budget')
        return result

    def graph(self, *, permitted_ids, max_bytes=262144, project_id, current_scope):
        access = dict(project_id=project_id, current_scope=current_scope)
        self._access(**access)
        permitted = _ids(permitted_ids)
        _bound(max_bytes, 262144)
        eligible = permitted.intersection(self._metadata)
        while True:
            denied = {key for key in eligible
                      if not set(self._memory.get(key, **access)['parents']) <= eligible}
            if not denied:
                break
            eligible.difference_update(denied)
        entities = {key for key, value in self._metadata.items()
                    if key in eligible and value['kind'] == 'ENTITY'}
        relations = {key for key, value in self._metadata.items()
                     if key in eligible and value['kind'] == 'RELATION'
                     and value['subject_id'] in entities and value['object_id'] in entities}
        result = dict(entities=[self._export(key, access) for key in sorted(entities)],
                      relations=[self._export(key, access) for key in sorted(relations)],
                      link_trust='UNVERIFIED', current_authority='NOT_ADMITTED')
        require(len(canonical(result)) <= max_bytes, 'INCOMPLETE graph byte budget')
        return result


def python_symbols(raw, *, source, language='python', query='', max_symbols=128,
                   max_nodes=10000, max_bytes=65536):
    """Return deterministic Python syntax metadata from supplied bytes, never execute.

    This optional map provides symbols and source-line citations, not full source
    delivery or semantic analysis. Unsupported/binary/invalid inputs are explicit.
    """
    source = _source_bytes(raw, source)
    _bound(max_symbols, 512)
    _bound(max_nodes, 50000)
    _bound(max_bytes, 262144)
    canonical(query)
    require(type(query) is str and len(query.encode('utf-8')) <= 4096, 'INVALID_INPUT symbol query')
    require(type(language) is str, 'INVALID_INPUT source language')
    result = dict(status='READY', symbols=[], source=source, parser='stdlib-ast',
                  execution='NOT_RUN', truncated=False, visited_nodes=0)
    if language != 'python':
        result.update(status='UNSUPPORTED', reason='LANGUAGE')
    elif b'\x00' in raw:
        result.update(status='UNSUPPORTED', reason='BINARY')
    else:
        try:
            text = raw.decode('utf-8', errors='strict')
        except UnicodeError:
            result.update(status='UNSUPPORTED', reason='BINARY')
        else:
            try:
                tree = ast.parse(text, mode='exec')
            except (SyntaxError, ValueError, RecursionError):
                result.update(status='INVALID', reason='SYNTAX_OR_PARSE_LIMIT')
            else:
                pending = [(tree, '')]
                ranked = []
                terms = set(_terms(query))
                while pending:
                    node, prefix = pending.pop()
                    result['visited_nodes'] += 1
                    if result['visited_nodes'] > max_nodes:
                        ranked = []
                        result.update(status='INCOMPLETE', reason='AST_NODE_LIMIT')
                        break
                    child_prefix = prefix
                    if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                        qualified = prefix + node.name
                        score = len(terms.intersection(_terms(qualified.replace('_', ' '))))
                        if not terms or score:
                            symbol = dict(name=qualified, kind=type(node).__name__,
                                start_line=node.lineno, end_line=node.end_lineno,
                                citation=dict(source=source, start_line=node.lineno, end_line=node.end_lineno))
                            ranked.append((-score, node.lineno, qualified, symbol))
                        child_prefix = qualified + '.'
                    pending.extend((child, child_prefix) for child in reversed(list(ast.iter_child_nodes(node))))
                if result['status'] == 'READY':
                    ranked.sort(key=lambda item:item[:3])
                    for _, _, _, symbol in ranked[:max_symbols]:
                        result['symbols'].append(symbol)
                        if len(canonical(result)) > max_bytes:
                            result['symbols'].pop()
                            result['truncated'] = True
                    result['truncated'] |= len(ranked) > max_symbols
                    if result['truncated']:
                        result['status'] = 'PARTIAL'
                    elif not result['symbols']:
                        result['status'] = 'MISS'
    require(len(canonical(result)) <= max_bytes, 'INCOMPLETE symbol envelope byte budget')
    return result
