#!/usr/bin/env python3
"""Freeze public benchmark slots and ingest owner-local exact session evidence."""
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CASE_PATH = ROOT / 'docs/planning/lite-pre-release-cases.json'
PACK_PATH = ROOT / 'docs/research/unified-capabilities/benchmarks/public-task-pack-001.json'
ARMS = ('A', 'B', 'C')
COUNTERS = ('input_tokens', 'cached_input_tokens', 'output_tokens',
            'reasoning_output_tokens', 'total_tokens')
STRATEGY = ('model', 'effort', 'approval_policy', 'sandbox_policy', 'base_instructions_sha256',
            'permission_profile', 'file_system_sandbox_policy', 'approvals_reviewer',
            'originator', 'model_provider', 'cli_version')


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def pin(value):
    return 'sha256:' + hashlib.sha256(canonical(value)).hexdigest()


def read_json(path):
    with Path(path).open('rb') as stream:
        raw = stream.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024:
        raise ValueError('Benchmark receipt exceeds the input bound')
    return load('session_monitor').strict(raw)


def plan(phase):
    source = read_json(CASE_PATH)
    registered = {task['id']: task for task in read_json(PACK_PATH)['tasks']}
    cases = {}
    slots = []
    for case in source['cases']:
        key = case['id']
        if phase == 'pilot' and key != 'defect-repair':
            continue
        public = registered.get(case.get('pack_task'), case)
        stimulus = {'prompts': case.get('prompts', [public.get('prompt', case.get('task'))]),
                    'input': public['input']}
        if 'between_sessions' in case:
            stimulus['between_sessions'] = case['between_sessions']
        entry = dict(stimulus=stimulus, case_pin=pin(case), stimulus_pin=pin(stimulus),
                     checks=case['checks'], checks_pin=pin(case['checks']), sessions=case['sessions'],
                     difficulty=case['difficulty'])
        for arm in ARMS[len(cases) % 3:] + ARMS[:len(cases) % 3]:
            slots.append(dict(task_id=key, repeat=1, arm=arm))
        cases[key] = entry
    return dict(phase=phase, status='NOT_RUN', trials=slots, cases=cases,
                primary_sessions=sum(c['sessions'] for c in cases.values()) * len(ARMS))


def grade(expected, observed):
    if type(observed) is not dict or not observed.keys() <= expected.keys():
        raise ValueError('Unexpected independent check result')
    good = sum(key in observed and canonical(want) == canonical(observed[key])
               for key, want in expected.items())
    return dict(items_passed=good, items_total=len(expected),
                required_tests_complete=set(observed) == set(expected))


def collect(case, receipt, observer, treatments):
    treatment = treatments[receipt['arm']]
    if receipt['treatment_pin'] != treatment:
        raise ValueError('Receipt does not bind the frozen arm')
    expected = case['sessions']
    logs = receipt['logs']
    if type(logs) is not list or len(logs) != expected or len({r['thread'] for r in logs}) != expected:
        raise ValueError('Expected distinct scheduled native root receipts')
    root = Path(receipt['project_root']).absolute()
    class BenchmarkTurn(observer.JobTurn):
        def __init__(self, digest, project_root):
            super().__init__(digest, project_root)
            self.starts = 0

        def record(self, kind, payload, raw):
            if kind == 'event_msg' and payload.get('type') in ('task_started', 'turn_started'):
                self.starts += 1
            super().record(kind, payload, raw)

    reports, starts = [], []
    log_root = Path(receipt['log_root']).absolute()
    for row, prompt in zip(logs, case['stimulus']['prompts'], strict=True):
        if set(row) != {'relative_path', 'thread'}:
            raise ValueError('Unexpected log receipt fields')
        descriptor = observer._open_beneath(log_root, Path(row['relative_path']))

        def admit_header(header):
            meta = header.get('payload', {})
            if header.get('type') != 'session_meta' or meta.get('id') != row['thread'] or meta.get('cwd') != str(root):
                raise ValueError('Log is outside its registered session and project')

        job = BenchmarkTurn(hashlib.sha256(prompt.encode()).hexdigest(), str(root))
        report = observer._observe_descriptor(descriptor, row['thread'], admit_header=admit_header,
                                              job_turn=job)
        if report['job_turn']['status'] != 'COMPLETED':
            raise ValueError('No completed native turn bound to the frozen task')
        reports.append(report)
        starts.append(job.starts)
    if any(r['session_role'] != 'root' or r['status'] != 'OBSERVED' or not r['completed_event_observed'] for r in reports):
        raise ValueError('Native root session is incomplete')
    settings = [{key: r['settings'].get(key) for key in STRATEGY} for r in reports]
    common = [r['instruction_message_sha256'] for r in reports]
    observed = (all(settings[0].get(k) is not None for k in STRATEGY[:5])
                and type(settings[0]['cli_version']) is str
                and all(r['settings'].get('cwd') == str(root) for r in reports)
                and all(s == settings[0] for s in settings)
                and all(len(r['model_history']) == len(r['effort_history']) == 1
                        and len(set(r['setting_history_sha256'])) == 1 for r in reports)
                and all(ids and ids == common[0] for ids in common))
    single_task_scope = all(r['completed_tasks'] == 1 and len(r['setting_history_sha256']) == 1
                            for r in reports)
    witness = receipt.get('treatment_evidence_pin')
    attested = (receipt.get('treatment_verified') is True and type(witness) is str
                and re.fullmatch(r'sha256:[a-f0-9]{64}', witness) is not None)
    settings_attested = receipt.get('effective_settings_verified') is True and attested
    eligible = observed and single_task_scope and all(count == 1 for count in starts) and settings_attested
    model, effort = settings[0]['model'], settings[0]['effort']
    native = {k: (sum((r['usage'] or {})[k] for r in reports)
                  if all((r['usage'] or {}).get(k) is not None for r in reports) else None)
              for k in COUNTERS}
    if expected == 2:
        first_end = reports[0]['last_record_epoch_us']
        next_start = reports[1]['first_record_epoch_us']
        if first_end is None or next_start is None or first_end >= next_start:
            raise ValueError('Continuation needs sequential native session evidence')
    verdict = grade(case['checks'], receipt['checks'])
    # Scope and independence remain observations from the external evaluator.
    # This collector has no authority to run a task or promote missing evidence.
    env = dict(settings_pin=pin(settings[0]) if observed else None,
               common_instructions_pin=pin(common[0]) if observed else None,
               settings_verified=bool(observed and settings_attested), fixture_pin=receipt.get('fixture_pin'),
               task_pin=case['stimulus_pin'], runtime_pin=receipt.get('runtime_pin'),
               client_build=settings[0]['cli_version'] if observed else None,
               cache_condition=receipt.get('cache_condition'),
               initial_state_verified=receipt.get('initial_state_verified'))
    verdict.update(independent_review=receipt.get('independent_review'),
                   mandatory_instructions_complete=receipt.get('mandatory_instructions_complete'))
    return dict(attempt_id=receipt['attempt_id'], task_id=receipt['task_id'], repeat=1,
                arm=receipt['arm'], model=model or 'UNKNOWN', reasoning=effort,
                status='COMPLETED' if eligible else 'EXECUTED_UNMATCHED', difficulty=case['difficulty'],
                environment=env, quality=verdict,
                metrics=dict(native, wall_ns=receipt.get('setup_inclusive_wall_ns')),
                overheads_included=False, child_overlap='UNKNOWN',
                evidence_pins=[*(r['log_sha256'] for r in reports), treatment,
                               *([witness] if attested else [])])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--phase', choices=('pilot', 'full'), required=True)
    parser.add_argument('--receipts', type=Path, help='Private JSON array of independent host receipts')
    parser.add_argument('--treatments', type=Path, help='Private map of frozen arm artifact SHA-256 pins')
    args = parser.parse_args()
    frozen = plan(args.phase)
    if args.receipts is None:
        print(json.dumps(frozen, indent=2))
        return
    if args.treatments is None:
        parser.error('--receipts requires --treatments')
    treatments = read_json(args.treatments)
    if (type(treatments) is not dict or set(treatments) != set(ARMS)
            or any(type(v) is not str or re.fullmatch(r'sha256:[a-f0-9]{64}', v) is None
                   for v in treatments.values()) or len(set(treatments.values())) != len(ARMS)):
        raise ValueError('Expected three distinct frozen treatment pins')
    host = read_json(args.receipts)
    if type(host) is not list or len(host) > 128:
        raise ValueError('Expected a bounded host receipt array')
    observer = load('session_monitor')
    records, used_threads, used_logs = [], set(), set()
    for receipt in host:
        case = frozen['cases'][receipt['task_id']]
        threads = {row['thread'] for row in receipt['logs']}
        if used_threads & threads:
            raise ValueError('A native session cannot be reused in another arm or slot')
        record = collect(case, receipt, observer, treatments)
        snapshots = set(record['evidence_pins'][:case['sessions']])
        if used_logs & snapshots:
            raise ValueError('A native log snapshot cannot be reused')
        used_threads.update(threads)
        used_logs.update(snapshots)
        records.append(record)
    payload = dict(plan={'trials': frozen['trials']}, observations=records)
    sys.path.insert(0, str(ROOT / 'src'))
    load('benchmark_report').build(payload)
    print(json.dumps(payload, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f'Benchmark intake stopped: {type(error).__name__}') from None
