"""Bounded in-memory reuse of host decisions, not model or instruction caching."""
from collections import OrderedDict
from arexon.contracts.validation import canonical,identity
from arexon.cli.semantic import _copy,_need


class DecisionCache:
    """Caller scopes model/reasoning/client epochs explicitly in SelectionSession.

    Snapshot keys include task, stages, catalog/source digests, host policy,
    mandatory requirements, model scope and implementation identity. Every hit
    crosses propose() again. No grants, native delivery or provider usage is kept.
    """
    def __init__(self,*,capacity=32,max_bytes=1048576):
        _need(type(capacity) is int and 1<=capacity<=128)
        _need(type(max_bytes) is int and 1024<=max_bytes<=8388608)
        self._capacity=capacity;self._limit=max_bytes;self._entries=OrderedDict();self._bytes=0
        self._counts=dict(HIT=0,MISS=0,REJECTED=0,EVICTED=0)

    def __reduce__(self):raise TypeError('Decision caches are local data, not persisted grants')

    def remember(self,session):
        record=session.decision_record();size=len(canonical(record));_need(size<=self._limit,'INCOMPLETE')
        key=record['snapshot_digest'];old=self._entries.pop(key,None)
        if old is not None:self._bytes-=old[2]
        while self._entries and (len(self._entries)>=self._capacity or self._bytes+size>self._limit):
            _,old=self._entries.popitem(last=False);self._bytes-=old[2];self._counts['EVICTED']+=1
        self._entries[key]=(record,identity(record),size);self._bytes+=size

    def reuse(self,session):
        key=session.snapshot_digest;entry=self._entries.get(key)
        if entry is None:self._counts['MISS']+=1;return None
        try:
            record,digest,_=entry;_need(identity(record)==digest,'DRIFT')
            result=session.propose(_copy(record['proposal']))
            _need(result['status']=='READY_FOR_PREPARATION','INCOMPLETE')
        except BaseException:
            self._counts['REJECTED']+=1
            removed=self._entries.pop(key);self._bytes-=removed[2]
            raise
        self._entries.move_to_end(key);self._counts['HIT']+=1
        return result

    def report(self):return dict(self._counts,entries=len(self._entries),stored_bytes=self._bytes,
        native_tokens='UNAVAILABLE',provider_requests=0,scope='Validated decision reuse only; preparation cache is separate')
