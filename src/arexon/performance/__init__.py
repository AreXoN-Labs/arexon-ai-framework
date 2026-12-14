"""Local operation measurements, not token accounting, RSS or native telemetry."""
import re
import threading
import time
import tracemalloc
from arexon.contracts.validation import ContractError,canonical,strict_json,EXIT_CODES

_MEMORY_LOCK=threading.Lock()


class PerformanceMonitor:
    """Explicit host-owned observer. Callable inputs are trusted code, never JSON.

    Memory sampling requires an otherwise untraced process and co-operative exclusive
    tracing. Existing tracing is never reset/stopped. Timing includes tracing overhead
    when enabled; CPU is process-wide. Measurements confer no task/source authority.
    """
    def __init__(self,*,memory=False,sample_limit=1000):
        if type(memory) is not bool or type(sample_limit) is not int or not 1<=sample_limit<=1000:raise ContractError()
        self._memory,self._limit=memory,sample_limit;self._operations=[];self._context=None
        self._cache={k:0 for k in ('HIT','MISS','INPUT_CHANGED','SOURCES_CHANGED','SELECTOR_CHANGED','REQUEST_FAILED','INDEX_HIT','INDEX_MISS')}
        self._requests=dict(total=0,**{k:0 for k in EXIT_CODES})
        self._quality=[]
        self._usage=None

    def __reduce__(self):raise TypeError('Measurements are local observations, not persisted authority')

    def measure(self,name,callback):
        if type(name) is not str or re.fullmatch(r'[a-z][a-z0-9._-]{0,63}',name) is None:raise ContractError()
        if len(self._operations)>=self._limit:raise ContractError('INCOMPLETE')
        owns=False;locked=False;reason='DISABLED'
        try:
            if self._memory:
                locked=_MEMORY_LOCK.acquire(blocking=False)
                if not locked:reason='MONITOR_BUSY'
                elif tracemalloc.is_tracing():reason='EXTERNAL_TRACING_ACTIVE'
                else:
                    try:tracemalloc.start(1)
                    except Exception:reason='TRACING_START_UNAVAILABLE'
                    else:owns=True;reason='PYTHON_TRACED_ALLOCATION_ONLY'
        except BaseException:
            if locked:_MEMORY_LOCK.release()
            raise
        tracing_start=tracemalloc.is_tracing()
        start=time.perf_counter_ns();cpu=time.process_time_ns();status='OK'
        try:return callback()
        except BaseException as error:
            status=error.code if isinstance(error,ContractError) and error.code in EXIT_CODES and error.code!='OK' else 'CANCELLED' if isinstance(error,KeyboardInterrupt) else 'FAILED'
            raise
        finally:
            wall=time.perf_counter_ns()-start;process_cpu=time.process_time_ns()-cpu;peak=None;current=None
            tracing_end=tracemalloc.is_tracing()
            if owns:
                try:current,peak=tracemalloc.get_traced_memory()
                finally:tracemalloc.stop()
            if locked:_MEMORY_LOCK.release()
            self._operations.append(dict(operation=name,status=status,wall_ns=wall,process_cpu_ns=process_cpu,
                python_traced_peak_bytes=peak,python_traced_current_bytes=current,memory_scope=reason,
                timing_with_tracing=tracing_start if tracing_start==tracing_end else None,
                tracing_observation='Start/end states only; changes between observations are not detected'))

    def clear_context(self):self._context=None

    def attach_usage(self,window):
        """Attach supplied wire observations without promoting native qualification."""
        from .usage import UsageWindow
        if type(window) is not UsageWindow:raise ContractError()
        self._usage=window

    def cache(self,event):
        if type(event) is not str or event not in self._cache:raise ContractError()
        self._cache[event]+=1

    def request(self,outcome):
        if type(outcome) is not str or outcome not in EXIT_CODES:raise ContractError()
        self._requests['total']+=1;self._requests[outcome]+=1

    def selection(self,*,available_skills,available_agents,available_instruction_sources,
                  instruction_requests,unique_instruction_requests,canonical_request_metadata_bytes,
                  declared_available_instruction_bytes,verified_selected_content_bytes):
        values=locals().copy();values.pop('self')
        if self._context is None or any(type(v) is not int or not 0<=v<=9007199254740991 for v in values.values()):raise ContractError()
        if unique_instruction_requests>instruction_requests:raise ContractError()
        if available_skills<self._context['selected_skills'] or available_agents<self._context['selected_agents'] or unique_instruction_requests<self._context['instructions']:raise ContractError()
        self._context.update(values)
        self._context['duplicate_instruction_requests_removed']=instruction_requests-unique_instruction_requests
        self._context['before_selection_content_status']='DECLARED_NOT_OBSERVED'

    def context(self,*,serialized_context_bytes,selected_skills,selected_agents,instructions,pages):
        values=locals().copy();values.pop('self')
        if any(type(x) is not int or not 0<=x<=9007199254740991 for x in values.values()):raise ContractError()
        self._context=values

    def record_quality(self,case_id,observed,gold,*,source_bytes):
        """Explicit supplied-reference observer, never an authenticated test receipt."""
        if type(case_id) is not str or re.fullmatch(r'[a-z][a-z0-9._-]{0,63}',case_id) is None:raise ContractError()
        if len(self._quality)>=self._limit:raise ContractError('INCOMPLETE')
        from .quality import selection_quality
        result=selection_quality(observed,gold,source_bytes=source_bytes)
        self._quality.append(dict(case_id=case_id,result=result))
        return strict_json(canonical(result))

    def report(self):
        return strict_json(canonical(dict(format_version='1.0',scope='Local process operations only; no native delivery or task correctness qualification',
            operations=self._operations,context=self._context,cache=self._cache,requests=self._requests,
            failed_measurements=sum(r['status']!='OK' for r in self._operations),selection_quality=self._quality,tokens=dict(status='UNAVAILABLE',native_input_tokens=None,
            native_output_tokens=None,native_cache_tokens=None,reason='No admitted observed client counter mapping'),
            supplied_client_usage=None if self._usage is None else self._usage.report(),
            memory='Python traced allocations only, not RSS/native heap; existing external tracing is not modified')))
