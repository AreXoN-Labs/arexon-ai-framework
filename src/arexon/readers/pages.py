"""BP05 authored byte kernel; no acquisition, permissions, storage or delivery IO.

Inputs are supplied data, not authenticated Source observations or live grants.
Matching bytes/transcripts do not prove sink/native receipt or active coverage.
Not exposed through the installed C09 allowlist or CLI in this authoring slice.
"""
import hashlib
import re
from dataclasses import dataclass

from arexon.contracts.validation import ContractError, MAX_INT, canonical, identity, strict_json

MAX_SOURCE_BYTES = 16 * 1024 * 1024
MAX_SOURCE_LIMIT = 256 * 1024 * 1024
MAX_PAGES = 4096
MANIFEST_KEYS = frozenset(('format_version', 'source_id', 'source_revision', 'source_digest',
                           'source_byte_length', 'page_bytes', 'pages'))
CHUNK_KEYS = frozenset(('ordinal', 'offset', 'byte_length', 'chunk_digest'))
FRAME_KEYS = frozenset(('source_id', 'source_revision', 'source_digest', 'plan_digest',
                       'ordinal', 'offset', 'byte_length', 'chunk_digest', 'text'))
CONTEXT_KEYS = frozenset(('project_id', 'source_set_digest', 'policy_digest', 'config_digest',
                         'bundle_digest', 'client_digest', 'transform_version',
                         'permission_scope_digest', 'session_epoch'))


def _need(value, code='INVALID_INPUT'):
    if not value:
        raise ContractError(code)


def _digest(raw):
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def _digest_value(value):
    _need(type(value) is str and re.fullmatch(r'sha256:[0-9a-f]{64}', value) is not None)


def _closed(mapping, keys):
    # Guard before hashing/comparing caller-owned keys: str subclasses may have
    # executable __hash__/__eq__. C01 canonical guards values before freezing.
    _need(type(mapping) is dict and all(type(key) is str for key in mapping))
    _need(set(mapping) == keys)


def _parameters(source_id, source_revision, page_bytes):
    _need(type(source_id) is str and re.fullmatch(r'src-[0-9a-f]{32}', source_id) is not None)
    _need(type(source_revision) is int and 1 <= source_revision <= MAX_INT)
    _need(type(page_bytes) is int and 1024 <= page_bytes <= 65536)


def _limit(source_limit):
    _need(type(source_limit) is int and 1 <= source_limit <= MAX_SOURCE_LIMIT)


def _raw(raw, source_limit=MAX_SOURCE_BYTES):
    _limit(source_limit)
    _need(type(raw) is bytes)
    _need(len(raw) <= source_limit, 'INCOMPLETE')


def plan_bytes(raw, *, source_id, source_revision, page_bytes=16384, source_limit=MAX_SOURCE_BYTES):
    """Produce the frozen ReaderManifest sidecar over supplied bytes, or None if empty.

The caller still owes qualified FILE acquisition, current rights and an explicit
empty-source exclusion. This function never constructs a Source/Instruction row.
"""
    _parameters(source_id, source_revision, page_bytes)
    _raw(raw, source_limit)
    try:
        raw.decode('utf-8', errors='strict')
    except UnicodeError:
        raise ContractError() from None
    _need(b'\0' not in raw)
    if not raw:
        return None
    pages = []
    offset = 0
    while offset < len(raw):
        _need(len(pages) < MAX_PAGES, 'INCOMPLETE')
        end = min(offset + page_bytes, len(raw))
        # Full UTF-8 validation above makes trailing continuation-byte backtracking
        # sufficient; preserve exact bytes including CRLF/BOM/combining characters.
        while end < len(raw) and raw[end] & 0xC0 == 0x80:
            end -= 1
        pages.append(dict(ordinal=len(pages), offset=offset, byte_length=end-offset,
                          chunk_digest=_digest(raw[offset:end])))
        offset = end
    return dict(format_version='1.0', source_id=source_id, source_revision=source_revision,
                source_digest=_digest(raw), source_byte_length=len(raw),
                page_bytes=page_bytes, pages=pages)


def scope_key(context):
    """Pure cache/context identity. Equality is neither live authority nor freshness."""
    _closed(context, CONTEXT_KEYS)
    context = strict_json(canonical(context))
    _need(type(context['project_id']) is str and re.fullmatch(r'prj-[0-9a-f]{32}', context['project_id']) is not None)
    for key in CONTEXT_KEYS - {'project_id', 'transform_version', 'session_epoch'}:
        _digest_value(context[key])
    for key in ('transform_version', 'session_epoch'):
        value = context[key]
        _need(type(value) is str and 1 <= len(value) <= 128 and not any(ord(c) < 32 for c in value))
    return identity(context)


def _bound(manifest, expected_plan, expected_scope, current_scope, source_limit=MAX_SOURCE_BYTES):
    _limit(source_limit)
    _digest_value(expected_plan)
    _digest_value(expected_scope)
    _digest_value(current_scope)
    _need(expected_scope == current_scope, 'DRIFT')
    _closed(manifest, MANIFEST_KEYS)
    _need(type(manifest['pages']) is list and 1 <= len(manifest['pages']) <= MAX_PAGES, 'INCOMPLETE')
    # Freeze caller-owned mutable metadata before checking or using its fields.
    manifest = strict_json(canonical(manifest))
    _need(identity(manifest) == expected_plan, 'DRIFT')
    _need(manifest['format_version'] == '1.0', 'UNSUPPORTED')
    _parameters(manifest['source_id'], manifest['source_revision'], manifest['page_bytes'])
    _digest_value(manifest['source_digest'])
    _need(type(manifest['source_byte_length']) is int and 0 < manifest['source_byte_length'] <= 268435456)
    _need(manifest['source_byte_length'] <= source_limit, 'INCOMPLETE')
    pages = manifest['pages']
    _need(type(pages) is list and 1 <= len(pages) <= MAX_PAGES, 'INCOMPLETE')
    position = 0
    for ordinal, chunk in enumerate(pages):
        _closed(chunk, CHUNK_KEYS)
        _need(all(type(chunk[k]) is int for k in ('ordinal', 'offset', 'byte_length')))
        _need(chunk['ordinal'] == ordinal and chunk['offset'] == position, 'INCOMPLETE')
        _need(0 < chunk['byte_length'] <= manifest['page_bytes'], 'INCOMPLETE')
        _digest_value(chunk['chunk_digest'])
        position += chunk['byte_length']
    _need(position == manifest['source_byte_length'], 'INCOMPLETE')
    return manifest


def _match(raw, manifest, source_limit=MAX_SOURCE_BYTES):
    _raw(raw, source_limit)
    _need(len(raw) == manifest['source_byte_length'] and _digest(raw) == manifest['source_digest'], 'DRIFT')
    rebuilt = plan_bytes(raw, source_id=manifest['source_id'],
                         source_revision=manifest['source_revision'], page_bytes=manifest['page_bytes'],source_limit=source_limit)
    _need(rebuilt == manifest, 'DRIFT')


def read_page(raw, manifest, *, expected_plan, ordinal, expected_scope, current_scope, source_limit=MAX_SOURCE_BYTES):
    """Return exact text from supplied current bytes, with no emission/receipt claim."""
    _need(type(ordinal) is int and ordinal >= 0)
    manifest = _bound(manifest, expected_plan, expected_scope, current_scope,source_limit)
    _need(ordinal < len(manifest['pages']), 'INCOMPLETE')
    _match(raw, manifest,source_limit)
    chunk = manifest['pages'][ordinal]
    text = raw[chunk['offset']:chunk['offset']+chunk['byte_length']].decode('utf-8')
    return dict(source_id=manifest['source_id'], source_revision=manifest['source_revision'],
                source_digest=manifest['source_digest'], plan_digest=expected_plan,
                text=text, **chunk)


@dataclass(frozen=True, slots=True, init=False, repr=False)
class PreparedPages:
    """Immutable supplied-byte snapshot, not a FILE handle, grant or current cache.

    Holds at most the source cap in RAM. Host code must separately re-admit source
    access/context before reuse; this object cannot observe live changes or rights.
    """
    _raw: bytes
    _chunks: tuple
    _source_id: str
    _source_revision: int
    _source_digest: str
    _pin: str
    _scope: str

    def __init__(self, raw, manifest, *, expected_plan, expected_scope, current_scope, source_limit=MAX_SOURCE_BYTES):
        value = _bound(manifest, expected_plan, expected_scope, current_scope,source_limit)
        _match(raw, value,source_limit)
        for key, data in dict(_raw=raw, _chunks=tuple(tuple(c[k] for k in ('ordinal','offset','byte_length','chunk_digest')) for c in value['pages']),
                              _source_id=value['source_id'], _source_revision=value['source_revision'],
                              _source_digest=value['source_digest'], _pin=expected_plan, _scope=expected_scope).items():
            object.__setattr__(self, key, data)

    def __reduce__(self):
        raise TypeError('Supplied-byte snapshots are memory-only, not persisted authority')

    def page(self, ordinal, *, expected_plan, current_scope):
        _digest_value(expected_plan)
        _digest_value(current_scope)
        _need(expected_plan == self._pin and current_scope == self._scope, 'DRIFT')
        _need(type(ordinal) is int and ordinal >= 0)
        _need(ordinal < len(self._chunks), 'INCOMPLETE')
        number, offset, length, digest = self._chunks[ordinal]
        return dict(source_id=self._source_id, source_revision=self._source_revision,
                    source_digest=self._source_digest, plan_digest=self._pin, ordinal=number,
                    offset=offset, byte_length=length, chunk_digest=digest,
                    text=self._raw[offset:offset+length].decode('utf-8'))

    def iter_pages(self, *, expected_plan, current_scope):
        """Lazy frames without materializing another full transcript/source copy."""
        for ordinal in range(len(self._chunks)):
            yield self.page(ordinal, expected_plan=expected_plan, current_scope=current_scope)


class TranscriptVerifier:
    """Incremental validation of supplied frames; no sink/native receipt observation."""
    __slots__ = ('_manifest','_pin','_scope','_next','_hash','_previous_length','_failed','_finished')

    def __init__(self, manifest, *, expected_plan, expected_scope, current_scope, source_limit=MAX_SOURCE_BYTES):
        self._manifest = _bound(manifest, expected_plan, expected_scope, current_scope,source_limit)
        self._pin, self._scope = expected_plan, expected_scope
        self._next, self._previous_length = 0, None
        self._hash = hashlib.sha256()
        self._failed, self._finished = False, None

    def __reduce__(self):
        raise TypeError('Transcript progress is not durable delivery evidence')

    def accept(self, frame, *, current_scope):
        _need(not self._failed and self._finished is None, 'CONFLICT')
        try:
            self._accept(frame, current_scope)
        except ContractError:
            self._failed = True
            raise

    def _accept(self, frame, current_scope):
        _digest_value(current_scope)
        _need(current_scope == self._scope, 'DRIFT')
        manifest = self._manifest
        _need(self._next < len(manifest['pages']), 'CONFLICT')
        chunk = manifest['pages'][self._next]
        _closed(frame, FRAME_KEYS)
        _need(type(frame['text']) is str and len(frame['text']) <= manifest['page_bytes'])
        frame = strict_json(canonical(frame))
        _need(type(frame['source_revision']) is int and
              all(type(frame[k]) is int for k in ('ordinal', 'offset', 'byte_length')))
        _need(frame['source_id'] == manifest['source_id'] and frame['source_revision'] == manifest['source_revision']
              and frame['source_digest'] == manifest['source_digest'] and frame['plan_digest'] == self._pin, 'DRIFT')
        _need(all(frame[k] == chunk[k] for k in CHUNK_KEYS), 'DRIFT')
        encoded = frame['text'].encode('utf-8')
        _need(b'\0' not in encoded)
        _need(len(encoded) == chunk['byte_length'] and _digest(encoded) == chunk['chunk_digest'], 'DRIFT')
        if self._previous_length is not None:
            _need(self._previous_length + len(frame['text'][0].encode('utf-8')) > manifest['page_bytes'], 'DRIFT')
        self._hash.update(encoded)
        self._previous_length = len(encoded)
        self._next += 1

    def finish(self, *, current_scope):
        _digest_value(current_scope)
        if current_scope != self._scope:
            self._failed = True
            raise ContractError('DRIFT')
        _need(not self._failed and self._next == len(self._manifest['pages']), 'INCOMPLETE')
        if 'sha256:' + self._hash.hexdigest() != self._manifest['source_digest']:
            self._failed = True
            raise ContractError('DRIFT')
        if self._finished is None:
            self._finished = dict(transcript_status='COMPLETE_IN_SCOPE', page_count=self._next,
                                 source_digest=self._manifest['source_digest'], plan_digest=self._pin,
                                 scope_key=self._scope, source_acquisition='NOT_RUN', sink_receipt='NOT_OBSERVED',
                                 client_delivery='UNKNOWN', active_coverage='UNKNOWN', application='NOT_RUN')
        return dict(self._finished)

    def progress(self):
        """Diagnostic supplied-frame counts, never delivery or active-read coverage."""
        return dict(frames_checked=self._next, expected_frames=len(self._manifest['pages']),
                    transcript_status='FAIL' if self._failed else 'COMPLETE_IN_SCOPE' if self._finished else 'PARTIAL',
                    source_acquisition='NOT_RUN', sink_receipt='NOT_OBSERVED', client_delivery='UNKNOWN',
                    active_coverage='UNKNOWN', application='NOT_RUN')


def verify_transcript(manifest, frames, *, expected_plan, expected_scope, current_scope, source_limit=MAX_SOURCE_BYTES):
    """Verify full supplied text with bounded scratch; never a transport witness."""
    verifier = TranscriptVerifier(manifest, expected_plan=expected_plan,
                                  expected_scope=expected_scope, current_scope=current_scope,source_limit=source_limit)
    _need(type(frames) is list and len(frames) == len(verifier._manifest['pages']), 'INCOMPLETE')
    for frame in frames:
        verifier.accept(frame, current_scope=current_scope)
    return verifier.finish(current_scope=current_scope)
