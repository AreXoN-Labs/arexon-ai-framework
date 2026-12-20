"""Bounded comparison of supplied trial observations; never a model runner.

The host owns actual session receipts, pristine inputs, independent quality review
and complete-cost attribution. Hash equality binds supplied scope, not observer
identity or authenticity. Synthetic callers cannot qualify a live benchmark.
"""
from copy import deepcopy
from fractions import Fraction
import re
from statistics import median

MAX_INT = 9007199254740991
_LABEL = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z')
_PIN = re.compile(r'(?:sha256:)?[0-9a-f]{64}\Z')
ARMS = ('A', 'B', 'C')
STATUSES = ('NOT_RUN', 'BLOCKED', 'FAILED', 'CANCELLED', 'COMPLETED', 'EXECUTED_UNMATCHED')
ENV_FIELDS = ('settings_pin', 'task_pin', 'fixture_pin', 'common_instructions_pin',
              'runtime_pin', 'client_build', 'cache_condition', 'settings_verified',
              'initial_state_verified')
PIN_FIELDS = ENV_FIELDS[:5]
METRICS = ('input_tokens', 'uncached_input_tokens', 'cached_input_tokens',
           'output_tokens', 'reasoning_output_tokens', 'total_tokens',
           'context_prepare_ns', 'selection_ns', 'wall_ns', 'model_calls',
           'skills', 'agents', 'rules', 'context_bytes', 'errors', 'corrections',
           'repeated_operations', 'ram_peak_bytes', 'cpu_ns', 'disk_bytes', 'review_ns')
TOKEN_FIELDS = ('input_tokens', 'cached_input_tokens', 'output_tokens',
                'reasoning_output_tokens', 'total_tokens')
QUALITY_FIELDS = ('items_passed', 'items_total', 'mandatory_instructions_complete',
                  'required_tests_complete', 'independent_review')
OBS_FIELDS = ('attempt_id', 'task_id', 'repeat', 'arm', 'model', 'reasoning',
              'purpose', 'status', 'difficulty', 'environment', 'quality', 'metrics',
              'agent_usage', 'child_overlap', 'overheads_included', 'evidence_pins')


def _need(value):
    if not value:
        raise ValueError('Invalid or ambiguous benchmark observation')


def _label(value):
    return type(value) is str and _LABEL.fullmatch(value) is not None


def _model(value):
    return type(value) is str and 0 < len(value) <= 256 and not any(ord(ch) < 32 or ord(ch) == 127 or 0xD800 <= ord(ch) <= 0xDFFF for ch in value)


def _number(value):
    return value is None or type(value) is int and 0 <= value <= MAX_INT


def _detached(value):
    return deepcopy(value)


def _tokens(values):
    _need(type(values) is dict and set(values) <= set(TOKEN_FIELDS))
    row = {key: values.get(key) for key in TOKEN_FIELDS}
    _need(all(_number(value) for value in row.values()))
    for subset, total in (('cached_input_tokens', 'input_tokens'),
                          ('reasoning_output_tokens', 'output_tokens')):
        if row[subset] is not None and row[total] is not None:
            _need(row[subset] <= row[total])
    minimum_input = row['input_tokens'] if row['input_tokens'] is not None else row['cached_input_tokens'] or 0
    minimum_output = row['output_tokens'] if row['output_tokens'] is not None else row['reasoning_output_tokens'] or 0
    minimum_total = minimum_input + minimum_output
    _need(minimum_total <= MAX_INT)
    if row['total_tokens'] is not None:
        _need(row['total_tokens'] >= minimum_total)
    if row['input_tokens'] is not None and row['output_tokens'] is not None:
        total = row['input_tokens'] + row['output_tokens']
        _need(total <= MAX_INT)
        _need(row['total_tokens'] in (None, total))
        row['total_tokens'] = total
    # A standalone total may be observed even when components are unavailable.
    return row


def _normalize_metrics(values):
    _need(type(values) is dict and set(values) <= set(METRICS))
    row = {key: values.get(key) for key in METRICS}
    _need(all(_number(value) for value in row.values()))
    row.update(_tokens({key: row[key] for key in TOKEN_FIELDS}))
    input_total, cached, uncached = (row[key] for key in ('input_tokens', 'cached_input_tokens', 'uncached_input_tokens'))
    if input_total is not None and uncached is not None:
        _need(uncached <= input_total)
    partition = cached + uncached if cached is not None and uncached is not None else None
    if partition is not None:
        _need(partition <= MAX_INT)
        if input_total is not None:
            _need(partition == input_total)
    exact_input = input_total if input_total is not None else partition
    minimum_input = exact_input if exact_input is not None else max(cached or 0, uncached or 0)
    minimum_output = row['output_tokens'] if row['output_tokens'] is not None else row['reasoning_output_tokens'] or 0
    _need(minimum_input + minimum_output <= MAX_INT)
    if row['total_tokens'] is not None:
        _need(row['total_tokens'] >= minimum_input + minimum_output)
        if exact_input is not None and row['output_tokens'] is not None:
            _need(row['total_tokens'] == exact_input + row['output_tokens'])
    if row['input_tokens'] is not None and row['cached_input_tokens'] is not None:
        uncached = row['input_tokens'] - row['cached_input_tokens']
        _need(row['uncached_input_tokens'] in (None, uncached))
        row['uncached_input_tokens'] = uncached
    return row


def _normalize(observation):
    _need(type(observation) is dict and set(observation) <= set(OBS_FIELDS))
    row = _detached(observation)
    for key in ('attempt_id', 'task_id'):
        _need(_label(row.get(key)))
    _need(_model(row.get('model')))
    _need(type(row.get('repeat')) is int and 1 <= row['repeat'] <= 1000)
    _need(type(row.get('arm')) is str and row['arm'] in ARMS)
    row.setdefault('reasoning', None)
    _need(row['reasoning'] is None or _label(row['reasoning']))
    row.setdefault('purpose', 'PLANNED')
    _need(row['purpose'] in ('PLANNED', 'PREFLIGHT'))
    _need(row.get('status') in STATUSES)
    row.setdefault('difficulty', 'UNKNOWN')
    _need(row['difficulty'] in ('SIMPLE', 'MEDIUM', 'COMPLEX', 'UNKNOWN'))
    env = row.setdefault('environment', {})
    _need(type(env) is dict and set(env) <= set(ENV_FIELDS))
    env = {key: env.get(key) for key in ENV_FIELDS}
    for key in PIN_FIELDS:
        _need(env[key] is None or type(env[key]) is str and _PIN.fullmatch(env[key]))
    for key in ('client_build', 'cache_condition'):
        _need(env[key] is None or _label(env[key]))
    for key in ('settings_verified', 'initial_state_verified'):
        _need(env[key] is None or type(env[key]) is bool)
    row['environment'] = env
    quality = row.setdefault('quality', {})
    _need(type(quality) is dict and set(quality) <= set(QUALITY_FIELDS))
    quality = {key: quality.get(key) for key in QUALITY_FIELDS}
    _need(_number(quality['items_passed']) and _number(quality['items_total']))
    if quality['items_total'] is not None:
        _need(quality['items_total'] > 0)
        if quality['items_passed'] is not None:
            _need(quality['items_passed'] <= quality['items_total'])
    for key in ('mandatory_instructions_complete', 'required_tests_complete'):
        _need(quality[key] is None or type(quality[key]) is bool)
    _need(quality['independent_review'] in (None, 'PASS', 'FAIL', 'UNKNOWN'))
    row['quality'] = quality
    row['metrics'] = _normalize_metrics(row.get('metrics', {}))
    agents = row.setdefault('agent_usage', [])
    _need(type(agents) is list and len(agents) <= 128)
    seen = set()
    for agent in agents:
        _need(type(agent) is dict and set(agent) == {'agent_id', 'usage'})
        _need(_label(agent['agent_id']) and agent['agent_id'] not in seen)
        seen.add(agent['agent_id']);agent['usage'] = _tokens(agent['usage'])
    row.setdefault('child_overlap', 'UNKNOWN')
    _need(row['child_overlap'] in ('UNKNOWN', 'NONE', 'DISJOINT', 'INCLUDED_IN_PARENT'))
    _need(row['child_overlap'] != 'NONE' or not agents)
    row.setdefault('overheads_included', False)
    _need(type(row['overheads_included']) is bool)
    pins = row.setdefault('evidence_pins', [])
    _need(type(pins) is list and len(pins) <= 32 and all(type(pin) is str and _PIN.fullmatch(pin) for pin in pins))
    _need(len(pins) == len(set(pins)))
    row['derived'] = dict(parent_reported_total_tokens=row['metrics']['total_tokens'],
                          full_total_tokens=None, quality_complete=False)
    total = row['metrics']['total_tokens']
    overlap = row['child_overlap']
    if total is not None and row['overheads_included']:
        if overlap == 'INCLUDED_IN_PARENT':
            row['derived']['full_total_tokens'] = total
        elif overlap == 'NONE' and row['metrics']['agents'] == 0:
            row['derived']['full_total_tokens'] = total
        elif overlap == 'DISJOINT' and agents and row['metrics']['agents'] == len(agents) and all(agent['usage']['total_tokens'] is not None for agent in agents):
            total += sum(agent['usage']['total_tokens'] for agent in agents)
            _need(total <= MAX_INT)
            row['derived']['full_total_tokens'] = total
    row['derived']['quality_complete'] = (
        row['status'] == 'COMPLETED' and quality['items_total'] is not None and
        quality['items_passed'] == quality['items_total'] and
        quality['mandatory_instructions_complete'] is True and
        quality['required_tests_complete'] is True and quality['independent_review'] == 'PASS')
    row['derived']['quality_failure'] = (
        quality['items_total'] is not None and quality['items_passed'] is not None and
        quality['items_passed'] < quality['items_total'] or
        quality['mandatory_instructions_complete'] is False or
        quality['required_tests_complete'] is False or quality['independent_review'] == 'FAIL')
    return row


def _fraction_text(value):
    if value is None:
        return None
    numerator, denominator = value.numerator, value.denominator
    units, remainder = divmod(abs(numerator) * 100, denominator)
    if remainder * 2 >= denominator:units += 1
    sign = '-' if numerator < 0 and units else ''
    return sign + str(units // 100) + '.' + str(units % 100).zfill(2)


def ratio(value, baseline):
    """Percent of baseline; None handles unavailable or zero denominators."""
    _need(_number(value) and _number(baseline))
    if value is None or baseline in (None, 0):
        return dict(percent_of_baseline=None, change_percent=None, baseline_zero=baseline == 0)
    percentage = Fraction(value * 100, baseline)
    return dict(percent_of_baseline=_fraction_text(percentage),
                change_percent=_fraction_text(percentage - 100), baseline_zero=False)


def _summary(values):
    fractions = [Fraction(value) for value in values]
    if not fractions:
        return dict(observed=0, mean=None, median=None, minimum=None, maximum=None)
    return dict(observed=len(values), mean=_fraction_text(sum(fractions) / len(fractions)),
                median=_fraction_text(Fraction(median(fractions))),
                minimum=_fraction_text(min(fractions)), maximum=_fraction_text(max(fractions)))


def _metric(row, name):
    if name == 'full_total_tokens':
        return row['derived'][name]
    return row['metrics'][name]


def _mismatch(left, right):
    reasons = []
    for key in ('model', 'reasoning', 'difficulty'):
        if left[key] != right[key] or key == 'reasoning' and left[key] is None:
            reasons.append(key.upper() + '_MISMATCH_OR_UNKNOWN')
    for key in ENV_FIELDS:
        a, b = left['environment'][key], right['environment'][key]
        if key in ('settings_verified', 'initial_state_verified'):
            if a is not True or b is not True:
                reasons.append(key.upper() + '_NOT_VERIFIED')
        elif a is None or b is None or a != b:
            reasons.append(key.upper() + '_MISMATCH_OR_UNKNOWN')
    if left['quality']['items_total'] != right['quality']['items_total'] or left['quality']['items_total'] is None:
        reasons.append('QUALITY_DENOMINATOR_MISMATCH_OR_UNKNOWN')
    return sorted(set(reasons))


def _pair(left, right):
    reasons = _mismatch(left, right)
    result = dict(task_id=right['task_id'], repeat=right['repeat'],
                  baseline_arm=left['arm'], arm=right['arm'],
                  baseline_attempt_id=left['attempt_id'], attempt_id=right['attempt_id'],
                  status='UNMATCHED' if reasons else 'MATCHED', diagnostics=reasons,
                  quality_eligible=False, metrics={}, outcome='UNMATCHED')
    if reasons:
        return result
    good_left, good_right = left['derived']['quality_complete'], right['derived']['quality_complete']
    result['quality_eligible'] = good_left and good_right
    for name in (*METRICS, 'full_total_tokens'):
        result['metrics'][name] = ratio(_metric(right, name), _metric(left, name))
    if good_left and right['derived']['quality_failure']:
        result['outcome'] = 'LOSS_QUALITY'
    elif good_right and left['derived']['quality_failure']:
        result['outcome'] = 'WIN_QUALITY'
    elif not (good_left and good_right):
        result['outcome'] = 'QUALITY_UNQUALIFIED'
    else:
        names = ('full_total_tokens', 'wall_ns')
        available = [name for name in names if _metric(left, name) is not None and _metric(right, name) is not None]
        if not available:
            result['outcome'] = 'QUALITY_PASS_COST_UNKNOWN'
        else:
            differences = [_metric(right, name) - _metric(left, name) for name in available]
            scope = '' if len(available) == 2 else '_TIME_ONLY' if available == ['wall_ns'] else '_TOKENS_ONLY'
            if all(value == 0 for value in differences):result['outcome'] = 'TIE' + scope
            elif all(value <= 0 for value in differences):result['outcome'] = 'WIN' + scope
            elif all(value >= 0 for value in differences):result['outcome'] = 'LOSS' + scope
            else:result['outcome'] = 'TRADEOFF'
    return result


class Experiment:
    """One fixed trial plan and detached observations, grouped by actual model.

    Use a unique attempt_id per actual execution. PREFLIGHT/EXECUTED_UNMATCHED costs
    stay visible without consuming a planned slot. Ambiguous repeated planned
    attempts are retained but are not cherry-picked into paired comparisons.
    """
    def __init__(self, plan, *, models=(), max_observations=4096):
        _need(type(plan) is dict and type(plan.get('trials')) is list and 1 <= len(plan['trials']) <= 1000)
        _need(type(models) in (tuple, list) and len(models) <= 32 and all(_model(model) for model in models))
        _need(len(models) == len(set(models)))
        _need(type(max_observations) is int and 1 <= max_observations <= 10000)
        slots = []
        for trial in plan['trials']:
            _need(type(trial) is dict and _label(trial.get('task_id')))
            _need(type(trial.get('repeat')) is int and 1 <= trial['repeat'] <= 1000)
            _need(type(trial.get('arm')) is str and trial['arm'] in ARMS)
            slots.append((trial['task_id'], trial['repeat'], trial['arm']))
        _need(len(slots) == len(set(slots)))
        # Every task/repetition has all three arms; no shrinking denominators.
        for task, repeat in {(task, repeat) for task, repeat, arm in slots}:
            _need({arm for item_task, item_repeat, arm in slots if (item_task, item_repeat) == (task, repeat)} == set(ARMS))
        self._slots = tuple(slots);self._models = tuple(models);self._maximum = max_observations
        self._rows = [];self._ids = set()

    def add(self, observation):
        _need(len(self._rows) < self._maximum)
        row = _normalize(observation)
        _need((row['task_id'], row['repeat'], row['arm']) in self._slots)
        _need(row['attempt_id'] not in self._ids)
        # Bound detached report expansion without hard-coding model versions.
        cohort_keys={(item['model'],item['reasoning']) for item in self._rows}|{(row['model'],row['reasoning'])}
        _need(len(cohort_keys)<=32)
        self._ids.add(row['attempt_id']);self._rows.append(row)
        return _detached(row)

    def report(self):
        all_models = sorted(set(self._models) | {row['model'] for row in self._rows})
        _need(len(all_models)<=32)
        estimated_cohorts=len({(row['model'],row['reasoning']) for row in self._rows})+len(set(self._models)-{row['model'] for row in self._rows})
        _need(estimated_cohorts*len(self._slots)<=32768)
        cohorts = []
        for model in all_models:
            model_rows = [row for row in self._rows if row['model'] == model]
            efforts = sorted({row['reasoning'] for row in model_rows},key=lambda value:(value is None,str(value))) or [None]
            for effort in efforts:
                rows = [row for row in model_rows if row['reasoning'] == effort]
                cohorts.append(self._cohort(model, effort, rows))
        unmatched = [row for row in self._rows if row['purpose'] == 'PREFLIGHT' or row['status'] == 'EXECUTED_UNMATCHED']
        return dict(format_version='arexon-observed-experiment-1',
                    scope='SUPPLIED_OBSERVATIONS_NOT_EXECUTION_OR_AUTHENTICATION_PROOF',
                    planned_trials_per_model=len(self._slots), requested_models=list(self._models),
                    observed_attempts=len(self._rows), cohorts=cohorts,
                    unmatched_attempts=_detached(unmatched),
                    observed_attempt_cost=self._cost(self._rows),
                    unmatched_attempt_cost=self._cost(unmatched),
                    accounting='input includes cache; output includes reasoning; total=input+output; unknown child overlap is never summed',
                    limits=['Hashes and host booleans are supplied scope evidence, not authentication.',
                            'Ratios are observations; quality-incomplete outcomes cannot be cost wins.',
                            'Provider cache labels do not establish an independently reset cold cache.',
                            'Complete cost requires explicit overhead and child-coverage declarations.'])

    @staticmethod
    def _cost(rows):
        result = {}
        for name in ('input_tokens','uncached_input_tokens','cached_input_tokens','output_tokens',
                     'reasoning_output_tokens','total_tokens','full_total_tokens','wall_ns'):
            values = [_metric(row, name) for row in rows if _metric(row, name) is not None]
            total = sum(values)
            _need(total <= MAX_INT)
            result[name] = dict(observed_attempts=len(values),all_attempts=len(rows),
                                observed_sum=total if values else None,
                                complete_sum=total if len(values) == len(rows) and rows else None)
        return result

    def _cohort(self, model, effort, rows):
        by_slot = {}
        for row in rows:
            if row['purpose'] != 'PLANNED' or row['status'] == 'EXECUTED_UNMATCHED':continue
            by_slot.setdefault((row['task_id'],row['repeat'],row['arm']),[]).append(row)
        table = [];usable = {};diagnostics = []
        for task, repeat, arm in self._slots:
            attempts = by_slot.get((task,repeat,arm),[])
            if len(attempts) > 1:
                diagnostics.append(dict(task_id=task,repeat=repeat,arm=arm,code='AMBIGUOUS_PLANNED_ATTEMPTS',attempt_ids=[r['attempt_id'] for r in attempts]))
                table.append(dict(task_id=task,repeat=repeat,arm=arm,status='AMBIGUOUS',attempt_ids=[r['attempt_id'] for r in attempts]))
            elif not attempts:
                table.append(dict(task_id=task,repeat=repeat,arm=arm,status='NOT_RUN',attempt_ids=[]))
            else:
                row=attempts[0];table.append(_detached(row));usable[(task,repeat,arm)]=row
        pairs=[]
        for task, repeat in sorted({(task,repeat) for task,repeat,arm in self._slots}):
            for baseline, target in (('A','B'),('A','C'),('B','C')):
                a,b=usable.get((task,repeat,baseline)),usable.get((task,repeat,target))
                if a is not None and b is not None:
                    pairs.append(_pair(a,b))
        scopes=[('all',None),*[('task',task) for task in sorted({slot[0] for slot in self._slots})],
                *[('difficulty',value) for value in ('SIMPLE','MEDIUM','COMPLEX','UNKNOWN')]]
        summaries=[]
        for kind,key in scopes:
            selected=[p for p in pairs if kind=='all' or kind=='task' and p['task_id']==key or kind=='difficulty' and usable[(p['task_id'],p['repeat'],p['arm'])]['difficulty']==key]
            for baseline,target in (('A','B'),('A','C'),('B','C')):
                candidates=[p for p in selected if p['baseline_arm']==baseline and p['arm']==target]
                if kind=='task' and not candidates:continue
                qualified=[p for p in candidates if p['status']=='MATCHED' and p['quality_eligible']]
                metrics={}
                for name in (*METRICS,'full_total_tokens'):
                    values=[]
                    for p in qualified:
                        reference=usable[(p['task_id'],p['repeat'],baseline)];observed=usable[(p['task_id'],p['repeat'],target)]
                        a,b=_metric(reference,name),_metric(observed,name)
                        if a is not None and a!=0 and b is not None:values.append(Fraction((b-a)*100,a))
                    metrics[name]=_summary(values)
                summaries.append(dict(group=kind,key=key,baseline_arm=baseline,arm=target,
                                      available_pairs=len(candidates),quality_eligible_pairs=len(qualified),
                                      outcomes={outcome:sum(p['outcome']==outcome for p in candidates) for outcome in sorted({p['outcome'] for p in candidates})},metrics=metrics))
        return dict(model=model,reasoning=effort,planned_trials=len(self._slots),
                    observed_planned_slots=len(usable),statuses={state:sum(row['status']==state for row in table) for state in (*STATUSES,'AMBIGUOUS')},
                    trials=table,diagnostics=diagnostics,pairs=pairs,summaries=summaries,
                    observed_cost=self._cost(rows))
