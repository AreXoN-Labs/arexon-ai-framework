"""Bounded supplied Codex0.177.4 usage frames; no transport or authentication.

Shape checked against the locally generated App Server notification schema.
Only cumulative `total` differences are counted; `last` is never summed. A host
must separately admit the transport, model identity, boundaries and child coverage.
"""
import re
from arexon.contracts.validation import ContractError,canonical,strict_json

_COUNTS = frozenset(('inputTokens','outputTokens','cachedInputTokens',
                     'reasoningOutputTokens','totalTokens'))
_MAX = 9007199254740991


def _need(value, code='INVALID_INPUT'):
    if not value: raise ContractError(code)


def _identifier(value):
    _need(type(value) is str and re.fullmatch(r'[A-Za-z0-9._:-]{1,128}',value) is not None)


def _counts(value):
    _need(type(value) is dict and _COUNTS <= set(value) <= _COUNTS | {'cacheWriteInputTokens'})
    _need(all(type(n) is int and 0<=n<=_MAX for n in value.values()))
    _need(value['cachedInputTokens']<=value['inputTokens'])
    _need(value['reasoningOutputTokens']<=value['outputTokens'])
    return value


def _frame(raw, thread):
    _need(type(raw) is bytes and len(raw)<=65536)
    value=strict_json(raw)
    _need(type(value) is dict and set(value)=={'method','params'})
    _need(value['method']=='thread/tokenUsage/updated')
    p=value['params'];_need(type(p) is dict and set(p)=={'threadId','turnId','tokenUsage'})
    _identifier(p['threadId']);_identifier(p['turnId']);_need(p['threadId']==thread,'DRIFT')
    usage=p['tokenUsage']
    _need(type(usage) is dict and {'total','last'}<=set(usage)<={'total','last','modelContextWindow'})
    ctx=usage.get('modelContextWindow')
    _need(ctx is None or type(ctx) is int and 0<ctx<=_MAX)
    _counts(usage['total']);_counts(usage['last'])
    import hashlib
    return dict(total=usage['total'],turn_id=p['turnId'],raw_sha256=hashlib.sha256(raw).hexdigest())


class UsageWindow:
    """One host-delimited thread interval, not a provider receipt or access grant."""
    def __init__(self,thread_id,baseline,*,sample_limit=1000):
        _identifier(thread_id)
        _need(type(sample_limit) is int and 1<=sample_limit<=10000)
        self._thread=thread_id;self._first=_frame(baseline,thread_id);self._last=self._first
        self._limit=sample_limit;self._samples=0;self._invalid=False

    def __reduce__(self):raise TypeError('Usage windows are local observations, not receipts')

    def accept(self,raw):
        _need(not self._invalid,'DRIFT')
        try:
            _need(self._samples<self._limit,'INCOMPLETE')
            current=_frame(raw,self._thread)
            _need(set(current['total'])==set(self._first['total']),'DRIFT')
            _need(all(current['total'][k]>=v for k,v in self._last['total'].items()),'DRIFT')
            delta={k:current['total'][k]-v for k,v in self._first['total'].items()}
            _counts(delta)
        except BaseException:
            self._invalid=True
            raise
        self._last=current;self._samples+=1

    def report(self):
        status='INVALIDATED' if self._invalid else 'INCOMPLETE' if not self._samples else 'SUPPLIED_COUNTER_DELTA'
        delta=None if self._invalid or not self._samples else {k:self._last['total'][k]-v for k,v in self._first['total'].items()}
        return strict_json(canonical(dict(format_version='1.0',status=status,thread_id=self._thread,
            start_turn_id=self._first['turn_id'],end_turn_id=self._last['turn_id'],
            start_frame_sha256=self._first['raw_sha256'],end_frame_sha256=self._last['raw_sha256'],
            accepted_updates=self._samples,delta=delta,cache_write_delta=delta.get('cacheWriteInputTokens','UNAVAILABLE') if delta is not None else 'UNAVAILABLE',
            comparison_qualification='NOT_QUALIFIED',source_authenticity='UNVERIFIED',
            child_usage_coverage='UNKNOWN',resolved_model='UNAVAILABLE',
            accounting='Cumulative end minus start; cached input is a subset, never added to input; no last-snapshot sum',
            boundary='Host supplied interval; include selection/catalog/refinement/tool/child work before cost comparison')))
