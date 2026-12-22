#!/usr/bin/env python3
"""Offline local candidate switch; no downloader, resolver, service or global edit.

Run with the retained interpreter and -I -S -B from a trusted checkout. C09 admits
both installations before the host-owned config is published with OwnedChanges.
Only the latest completed switch can be rolled back; partial effects never replay.
"""
import sys
sys.dont_write_bytecode = True
import argparse
import base64
from dataclasses import dataclass
from functools import cache
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
from types import SimpleNamespace

REPO = Path(__file__).resolve().parents[1]
OWNER = 'candidate-updates'
RECEIPT = 'candidate-update.json'
LIMIT = 32768


class UpdateError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _need(value, code='INVALID_INPUT'):
    if not value:
        raise UpdateError(code)


def _hash(raw):
    return None if raw is None else 'sha256:' + hashlib.sha256(raw).hexdigest()


def _raw(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
                      allow_nan=False).encode()


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@cache
def _windows():
    return _load('candidate_windows', REPO / 'tools/windows_candidate.py')


def _control_read(config):
    if os.name == 'nt':
        return _windows().control(config)[0]
    return _read(config, LIMIT)


def _path(value):
    if os.name == 'nt':
        return _windows().path(value)
    value = os.fspath(value)
    _need(type(value) is str and value.startswith('/') and len(value) <= 4096 and
          all(p not in ('', '.', '..') for p in value.split('/')[1:]), 'INVALID_PATH')
    return Path(value)


def _read(path, maximum, *, missing=False):
    """Finite same-handle local controls; reject redirected ancestors and links."""
    path = _path(path)
    if os.name == 'nt':
        return _windows().read(path, maximum, missing=missing)
    directory = os.open('/', os.O_RDONLY | os.O_DIRECTORY)
    file = None
    try:
        for part in path.parts[1:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=directory)
            os.close(directory)
            directory = child
        try:
            file = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                           dir_fd=directory)
        except FileNotFoundError:
            if missing:
                return None
            raise
        before = os.fstat(file)
        _need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
              before.st_size <= maximum, 'DENIED_CONTROL')
        chunks = bytearray()
        while True:
            chunk = os.read(file, min(65536, maximum + 1 - len(chunks)))
            if not chunk:
                break
            chunks.extend(chunk)
            _need(len(chunks) <= maximum, 'DENIED_CONTROL')
        def stamp(info):
            return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns,
                    info.st_ctime_ns, info.st_nlink)
        _need(stamp(before) == stamp(os.fstat(file)) ==
              stamp(os.stat(path.name, dir_fd=directory, follow_symlinks=False)), 'CONTROL_DRIFT')
        return bytes(chunks)
    finally:
        if file is not None:
            os.close(file)
        os.close(directory)


def _directory_identity(path):
    path = _path(path)
    if os.name == 'nt':
        return _windows().directory_identity(path)
    fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parts[1:]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd); fd = child
        info = os.fstat(fd)
        return info.st_dev, info.st_ino
    finally:
        os.close(fd)


def _helpers():
    _need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize,
          'ISOLATED_STARTUP_REQUIRED')
    lifecycle = _load('candidate_lifecycle', REPO / 'tools/lifecycle.py')
    return lifecycle, lifecycle.load_bootstrap()


def _profile(lifecycle, profile):
    payload = lifecycle.payload_files(profile)
    _need({'arexon/workflows/operations.py', 'arexon/workflows/engine.py',
           'arexon/contracts/validation.py'} <= payload, 'UPDATER_UNAVAILABLE_IN_PROFILE')
    return payload


def _check_adapter(lifecycle, profile, expected=None):
    if profile != 'daily-local':
        return None
    try:
        files = lifecycle.DAILY_ADAPTER_FILES
        if os.name == 'nt':
            files += lifecycle.WINDOWS_CANDIDATE_FILES
        observed = lifecycle.adapter_inventory(REPO, files)
    except (ValueError, OSError):
        raise UpdateError('ADAPTER_INCOMPLETE') from None
    _need(expected is None or observed == expected, 'ADAPTER_DRIFT')
    return observed


def _config(raw, bootstrap):
    _need(raw is not None and len(raw) <= LIMIT, 'INVALID_CONFIG')
    value = bootstrap.strict_json(raw)
    _need(type(value) is dict and 1 <= len(value) <= 32 and
          type(value.get('app')) is str, 'INVALID_CONFIG')
    _path(value['app'])
    return value


def _admit(app, lifecycle, bootstrap, *, profile=None, expected=None, runtime_ops=None):
    """Real existing C09 admission, never an identity-only substitute."""
    app = _path(app)
    _need(_read(app / 'arexon_bootstrap.py', 1048576) ==
          _read(REPO / 'src/arexon_bootstrap.py', 1048576), 'BOOTSTRAP_DRIFT')
    verified = runtime_ops.verify(app, profile) if runtime_ops is not None else None
    if runtime_ops is None:
        bootstrap.admitted_load(app)
    admission_raw = _read(app / '.arexon-admission.json', 1048576)
    receipt_raw = _read(app / '.arexon-receipt.json', 1048576)
    admission = bootstrap.strict_json(admission_raw)
    receipt = bootstrap.strict_json(receipt_raw)
    lifecycle.validate_uninstall_plan(app, receipt, admission)
    if profile is not None:
        version = receipt['application_version']
        _need(lifecycle.supported_version(profile, version) and set(admission['payload']) ==
              lifecycle.payload_files(profile) | lifecycle.metadata_files(profile, version=version),
              'PROFILE_DRIFT')
    info = app.stat()
    result = dict(app=str(app), root=[info.st_dev, info.st_ino],
                  admission_digest=_hash(admission_raw), receipt_digest=_hash(receipt_raw),
                  wheel_digest=admission['wheel_digest'])
    if runtime_ops is not None:
        _need(result == verified, 'RUNTIME_RESULT_DRIFT')
    if expected is not None:
        _need(result == expected, 'APP_DRIFT')
    return result


def _classes():
    # Called only after real C09 admission. No source path/site insertion.
    from arexon.workflows.operations import Change, OwnedChanges
    return Change, OwnedChanges


def _record(raw, bootstrap, config, manager):
    _need(raw is not None and len(raw) <= 4 * LIMIT, 'INVALID_RECEIPT')
    value = bootstrap.strict_json(raw)
    fields = {'format', 'operation_id', 'kind', 'config_name', 'root', 'request_digest',
              'previous_receipt_digest', 'before_config', 'after_config',
              'before_app', 'after_app', 'source_update_id'}
    _need(type(value) is dict and set(value) == fields and
          value['format'] == 'arexon-candidate-switch-1' and
          value['kind'] in ('UPDATE', 'ROLLBACK') and value['config_name'] == config.name and
          value['root'] == list(manager._root_id), 'RECEIPT_DRIFT')
    _operation_id(value['operation_id'])
    _digest(value['request_digest'])
    if value['previous_receipt_digest'] is not None:
        _digest(value['previous_receipt_digest'])
    for key in ('before_config', 'after_config'):
        _need(type(value[key]) is str and len(value[key]) <= 2 * LIMIT, 'INVALID_RECEIPT')
        decoded = base64.b64decode(value[key], validate=True)
        _config(decoded, bootstrap)
    for key in ('before_app', 'after_app'):
        row = value[key]
        _need(type(row) is dict and set(row) ==
              {'app', 'root', 'admission_digest', 'receipt_digest', 'wheel_digest'}, 'INVALID_RECEIPT')
        _path(row['app'])
        _need(type(row['root']) is list and len(row['root']) == 2 and
              all(type(x) is int and x >= 0 for x in row['root']), 'INVALID_RECEIPT')
        for field in ('admission_digest', 'receipt_digest', 'wheel_digest'):
            _digest(row[field])
    before = base64.b64decode(value['before_config'], validate=True)
    after = base64.b64decode(value['after_config'], validate=True)
    _need(_config(before, bootstrap)['app'] == value['before_app']['app'] and
          _config(after, bootstrap)['app'] == value['after_app']['app'] and
          before != after, 'RECEIPT_DRIFT')
    _need(value['source_update_id'] is None if value['kind'] == 'UPDATE'
          else type(value['source_update_id']) is str, 'INVALID_RECEIPT')
    if value['source_update_id'] is not None:
        _operation_id(value['source_update_id'])
    return value, before, after


def _operation_id(value):
    _need(type(value) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}', value),
          'INVALID_OPERATION_ID')


def _digest(value):
    _need(type(value) is str and re.fullmatch(r'sha256:[0-9a-f]{64}', value), 'INVALID_DIGEST')


def _completed(manager, record, record_raw, before, after):
    """Validate the existing journal acknowledgement, not just apparent after bytes."""
    from arexon.workflows.operations import _read as owned_read
    # Journal metadata is intentionally excluded from portable product paths.
    # Its existing reader validates the owner/root marker and acquires the lock;
    # create=False cannot create a journal or apply/replay a serialized plan.
    scope = SimpleNamespace(operation_id=record['operation_id'])
    with manager._journal(scope, create=False) as journal_fd:
        journal_raw = owned_read(journal_fd, 'journal.json', 4 * LIMIT)
    _, bootstrap = _helpers()
    journal = bootstrap.strict_json(journal_raw)
    changes = [dict(path=RECEIPT, before=record['previous_receipt_digest'], after=_hash(record_raw)),
               dict(path=record['config_name'], before=_hash(before), after=_hash(after))]
    plan_digest = _hash(_raw(dict(owner=OWNER, root=list(manager._root_id), changes=changes)))
    _need(type(journal) is dict and set(journal) == {'format', 'operation_id', 'owner',
          'plan_digest', 'status', 'error', 'external_effects', 'atomicity', 'files'} and
          journal.get('format') == 'arexon-file-operation-1' and
          journal.get('operation_id') == record['operation_id'] and
          journal.get('owner') == OWNER and journal.get('plan_digest') == plan_digest and
          journal.get('status') == 'APPLIED' and journal.get('error') is None and
          journal.get('external_effects') == 'UNKNOWN_NOT_OBSERVED' and
          journal.get('atomicity') == 'PER_FILE_ONLY_NOT_CROSS_FILE' and
          journal.get('files') == [dict(row, state='APPLIED') for row in changes] and
          'journal_status' not in journal, 'PARTIAL_RECONCILE_REQUIRED')
    _need(manager._observe(record['config_name']) == after and
          manager._observe(RECEIPT) == record_raw, 'OWNER_EDIT_CONFLICT')


def _session(config, lifecycle, bootstrap, *, runtime_ops=None):
    config = _path(config)
    _need(config.name not in (RECEIPT, '.arexon-operations'), 'INVALID_CONFIG')
    raw = _control_read(config)
    value = _config(raw, bootstrap)
    current = _admit(value['app'], lifecycle, bootstrap, runtime_ops=runtime_ops)
    if os.name == 'nt':
        manager = _windows().Session(config)
        try:
            configured, previous_raw = manager.observed()
            _need(configured == raw, 'CONTROL_DRIFT')
            previous = None
            if previous_raw is not None:
                previous, _, after = _record(previous_raw, bootstrap, config, manager)
                _need(raw == after and current == previous['after_app'], 'APP_DRIFT')
            return manager, None, config, raw, value, current, previous_raw, previous
        except BaseException:
            manager.close()
            raise
    Change, OwnedChanges = _classes()
    manager = OwnedChanges(str(config.parent), OWNER, max_bytes=8 * LIMIT)
    try:
        _need(manager._observe(config.name) == raw, 'CONTROL_DRIFT')
        previous_raw = manager._observe(RECEIPT)
        previous = None
        if previous_raw is not None:
            previous, old_before, old_after = _record(previous_raw, bootstrap, config, manager)
            _completed(manager, previous, previous_raw, old_before, old_after)
            _need(current == previous['after_app'], 'APP_DRIFT')
        return manager, Change, config, raw, value, current, previous_raw, previous
    except BaseException:
        manager.close()
        raise


def _publish(manager, Change, config, before, after, before_app, after_app,
             previous_raw, operation_id, request, kind, source_update_id, *, on_event=None, runtime_ops=None):
    record = dict(format='arexon-candidate-switch-1', operation_id=operation_id,
                  kind=kind, config_name=config.name, root=list(manager._root_id),
                  request_digest=request, previous_receipt_digest=_hash(previous_raw),
                  before_config=base64.b64encode(before).decode(),
                  after_config=base64.b64encode(after).decode(),
                  before_app=before_app, after_app=after_app, source_update_id=source_update_id)
    encoded = _raw(record)
    _need(len(encoded) <= 4 * LIMIT, 'RECEIPT_LIMIT')
    if os.name == 'nt':
        _need(manager.observed() == (before, previous_raw), 'CONTROL_DRIFT')
        manager.replace(after, encoded, on_event=on_event)
        return dict(status='UPDATED' if kind == 'UPDATE' else 'ROLLED_BACK',
                    operation_id=operation_id, config_digest=_hash(after),
                    previous_app_preserved=True, staged_app_preserved=True,
                    automatic_replay=False,
                    file_operation={'status':'APPLIED', 'atomicity':'SINGLE_NTFS_SELECTOR'})
    manager._event = on_event  # Trusted host fault/observation callback, never imported JSON.
    if runtime_ops is not None:
        runtime_ops.use_atomic_selector(manager, config.name)
    plan = manager.plan(operation_id, [Change(RECEIPT, previous_raw, encoded),
                        Change(config.name, before, after)],
                        publication_order=[RECEIPT, config.name])
    result = manager.apply(plan)
    return dict(status=('UPDATED' if kind == 'UPDATE' else 'ROLLED_BACK')
                if result['status'] == 'APPLIED' else 'PARTIAL', operation_id=operation_id,
                config_digest=_hash(manager._observe(config.name)),
                previous_app_preserved=True, staged_app_preserved=True,
                automatic_replay=False, file_operation=result)


def _partial(operation_id, target=None):
    return dict(status='PARTIAL', operation_id=operation_id, automatic_replay=False,
                staged_target=str(target) if target is not None else None,
                effects='UNKNOWN_RECONCILE_REQUIRED', previous_app_preserved=True,
                remedy='Preserve applications, config and journal; do not replay this operation.')


def _update(config, wheel, new_target, wheel_sha256, profile, expected_config_sha256,
           operation_id, *, expected_current, expected_adapter, expected_publication=None,
           on_event=None, runtime_ops=None, retained=None):
    """Install a pinned closed wheel into a NEW target, admit, then switch config."""
    _operation_id(operation_id); _digest(wheel_sha256); _digest(expected_config_sha256)
    _need(on_event is None or callable(on_event))
    lifecycle, bootstrap = _helpers()
    _profile(lifecycle, profile)  # Reject unsupported scope before any side effect.
    _check_adapter(lifecycle, profile, expected_adapter)
    config = _path(config); wheel = _path(wheel); new_target = _path(new_target)
    _need(_hash(_read(wheel, 8388608)) == wheel_sha256, 'ARTIFACT_DRIFT')
    request = _hash(_raw(dict(kind='UPDATE', wheel=str(wheel), target=str(new_target),
        wheel_sha256=wheel_sha256, profile=profile, expected_config_sha256=expected_config_sha256)))
    session = _session(config, lifecycle, bootstrap, runtime_ops=runtime_ops)
    manager, Change, config, before, value, current, previous_raw, previous = session
    try:
        if os.name == 'nt':
            _need(manager.publication_identity() == expected_publication, 'CONFIG_PRECONDITION_FAILED')
        _need(current == expected_current, 'APP_DRIFT')
        if previous is not None and previous['operation_id'] == operation_id:
            _need(previous['kind'] == 'UPDATE' and previous['request_digest'] == request, 'OPERATION_CONFLICT')
            _admit(previous['before_app']['app'], lifecycle, bootstrap, expected=previous['before_app'], runtime_ops=runtime_ops)
            return dict(status='UNCHANGED', operation_id=operation_id, config_digest=_hash(before),
                        automatic_replay=False)
        _need(_hash(before) == expected_config_sha256, 'CONFIG_PRECONDITION_FAILED')
        _need(not new_target.is_relative_to(config.parent / '.arexon-operations') and
              not config.parent.is_relative_to(new_target) and
              not new_target.is_relative_to(Path(current['app'])), 'TARGET_CONFLICT')
        # A previous interrupted operation cannot be silently resumed under its ID.
        _need(not (config.parent / '.arexon-operations' / operation_id).exists(), 'ALREADY_RECORDED')
        installed = False
        try:
            if runtime_ops is None:
                receipt = lifecycle.install(wheel, new_target, wheel_sha256, profile=profile)
                installed = True
                candidate = _admit(new_target, lifecycle, bootstrap, profile=profile)
                lifecycle.verify_startup(new_target, receipt['application_version'])
            else:
                if retained is None:
                    runtime_ops.install(wheel, new_target, wheel_sha256, profile)
                    installed = True
                if on_event is not None:
                    on_event('BEFORE_RUNTIME_VERIFY', config.name)
                candidate = _admit(new_target, lifecycle, bootstrap, profile=profile,
                                   expected=retained, runtime_ops=runtime_ops)
                _need(candidate['wheel_digest'] == wheel_sha256, 'ARTIFACT_DRIFT')
            # Reacquire the previous application too, before committing either pointer.
            _admit(current['app'], lifecycle, bootstrap, expected=current, runtime_ops=runtime_ops)
            _check_adapter(lifecycle, profile, expected_adapter)
            after = _raw(dict(value, app=str(new_target)))
            _need(len(after) <= LIMIT, 'CONFIG_LIMIT')
            return _publish(manager, Change, config, before, after, current, candidate,
                            previous_raw, operation_id, request, 'UPDATE', None, on_event=on_event, runtime_ops=runtime_ops)
        except Exception:
            # A newly present target means installation/publication effects may
            # exist. Never describe that as a validation-only/no-effect denial.
            if installed or new_target.exists() or new_target.is_symlink():
                return _partial(operation_id, new_target)
            raise
    finally:
        manager.close()


def _rollback(config, expected_config_sha256, operation_id, update_operation_id, *,
              expected_current, expected_destination, expected_publication=None, on_event=None, runtime_ops=None):
    """Explicit latest known previous app only; no uninstall, service or state replay."""
    _operation_id(operation_id); _operation_id(update_operation_id); _digest(expected_config_sha256)
    _need(on_event is None or callable(on_event))
    lifecycle, bootstrap = _helpers()
    request = _hash(_raw(dict(kind='ROLLBACK', update_operation_id=update_operation_id,
                             expected_config_sha256=expected_config_sha256)))
    session = _session(config, lifecycle, bootstrap, runtime_ops=runtime_ops)
    manager, Change, config, before, value, current, previous_raw, previous = session
    try:
        if os.name == 'nt':
            _need(manager.publication_identity() == expected_publication, 'CONFIG_PRECONDITION_FAILED')
        _need(current == expected_current, 'APP_DRIFT')
        if previous is not None and previous['operation_id'] == operation_id:
            _need(previous['kind'] == 'ROLLBACK' and previous['request_digest'] == request,
                  'OPERATION_CONFLICT')
            return dict(status='UNCHANGED', operation_id=operation_id, config_digest=_hash(before),
                        automatic_replay=False)
        _need(_hash(before) == expected_config_sha256, 'CONFIG_PRECONDITION_FAILED')
        _need(previous is not None and previous['kind'] == 'UPDATE' and
              previous['operation_id'] == update_operation_id, 'NO_KNOWN_PREVIOUS_APP')
        destination = _admit(previous['before_app']['app'], lifecycle, bootstrap,
                             expected=previous['before_app'], runtime_ops=runtime_ops)
        _need(destination == expected_destination, 'APP_DRIFT')
        after = base64.b64decode(previous['before_config'], validate=True)
        try:
            return _publish(manager, Change, config, before, after, current, destination,
                            previous_raw, operation_id, request, 'ROLLBACK', update_operation_id,
                            on_event=on_event, runtime_ops=runtime_ops)
        except Exception:
            return _partial(operation_id)
    finally:
        manager.close()


def reconcile_runtime_transition(config, operation_id, expected_receipt, runtime_ops):
    """Reconcile a witnessed, exact C09 publication under the delivery lock."""
    _operation_id(operation_id)
    _digest(expected_receipt)
    config = _path(config)
    lifecycle, bootstrap = _helpers()
    from arexon.workflows.operations import _read as journal_read
    Change, OwnedChanges = _classes()
    with OwnedChanges(str(config.parent), OWNER, max_bytes=8 * LIMIT) as manager:
        raw = manager._observe(RECEIPT)
        _need(raw is not None and _hash(raw) == expected_receipt, 'RECEIPT_DRIFT')
        record, before, after = _record(raw, bootstrap, config, manager)
        _need(record['operation_id'] == operation_id, 'RECEIPT_DRIFT')
        active = manager._observe(config.name)
        _need(active in (before, after), 'OWNER_EDIT_CONFLICT')
        for side in ('before_app', 'after_app'):
            _admit(record[side]['app'], lifecycle, bootstrap, expected=record[side], runtime_ops=runtime_ops)
        scope = SimpleNamespace(operation_id=operation_id)
        with manager._journal(scope, create=False) as journal:
            previous = journal_read(journal, 'owned-before-0', 4 * LIMIT)
            previous_pin = record['previous_receipt_digest']
            if previous is None and previous_pin is not None:
                staged = journal_read(journal, 'after-0', 4 * LIMIT)
                if _hash(staged) == previous_pin:
                    os.rename('after-0', 'owned-before-0', src_dir_fd=journal, dst_dir_fd=journal)
                    os.fsync(journal)
                    previous = staged
            _need(_hash(previous) == previous_pin, 'RECEIPT_DRIFT')
        plan = manager.plan(operation_id, [Change(RECEIPT, previous, raw), Change(config.name, before, after)],
                            recovery=True, publication_order=[RECEIPT, config.name])
        runtime_ops.use_atomic_selector(manager, config.name)
        if active == before:
            with manager._journal(plan, create=False) as journal:
                receipt = manager._load(journal, plan)
                _need(receipt['status'] in ('STAGED','PARTIAL') and
                      receipt['files'][0]['state'] in ('APPLYING','APPLIED') and
                      receipt['files'][1]['state'] in ('PENDING','APPLYING'), 'PARTIAL_RECONCILE_REQUIRED')
                _need(manager._observe(config.name) == before and manager._observe(RECEIPT) == raw,
                      'OWNER_EDIT_CONFLICT')
                if receipt['files'][0]['state'] == 'APPLYING':
                    receipt['files'][0]['state'] = 'APPLIED'
                    manager._save(journal, receipt)
            return manager.rollback(plan)['status']
        with manager._journal(plan, create=False) as journal:
            receipt = manager._load(journal, plan)
            _need(receipt['status'] in ('STAGED', 'PARTIAL', 'APPLIED') and
                  receipt['files'][0]['state'] == 'APPLIED' and
                  receipt['files'][1]['state'] in ('APPLYING', 'APPLIED'), 'PARTIAL_RECONCILE_REQUIRED')
            # A stopped exchange may leave the original inode at the staged
            # name. Account for it without replaying the selector switch.
            backup = journal_read(journal, 'owned-before-1', LIMIT)
            if backup is None:
                staged = journal_read(journal, 'after-1', LIMIT)
                _need(staged == before, 'PARTIAL_RECONCILE_REQUIRED')
                os.rename('after-1', 'owned-before-1', src_dir_fd=journal, dst_dir_fd=journal)
                os.fsync(journal)
                backup = staged
            _need(backup == before and manager._observe(config.name) == after and
                  manager._observe(RECEIPT) == raw, 'OWNER_EDIT_CONFLICT')
            if receipt['status'] != 'APPLIED':
                _need('journal_status' not in receipt, 'PARTIAL_RECONCILE_REQUIRED')
                os.fsync(manager._fd)
                receipt['files'][1]['state'] = 'APPLIED'
                receipt.update(status='APPLIED', error=None)
                manager._save(journal, receipt)
            return 'APPLIED'


def inspect(config, *, runtime_ops=None):
    """Read-only exact local status; uncertainty is diagnostic, never replay."""
    lifecycle, bootstrap = _helpers()
    config = _path(config)
    try:
        session = _session(config, lifecycle, bootstrap, runtime_ops=runtime_ops)
        manager, _, _, raw, _, current, _, previous = session
        try:
            return dict(status='VERIFIED' if previous else 'BASELINE', config_digest=_hash(raw),
                        app=current, operation_id=previous['operation_id'] if previous else None,
                        automatic_replay=False)
        finally:
            manager.close()
    except (ValueError, OSError, KeyError, TypeError):
        return dict(status='PARTIAL', automatic_replay=False,
                    remedy='Preserve both applications, config and journal; explicit owner reconciliation required.')


@dataclass(frozen=True)
class CandidatePlan:
    """Immutable observation, bound to one live trusted host; not authority."""
    kind: str
    operation_id: str
    config: str
    snapshot: bytes
    arguments: tuple
    description: bytes
    config_root: tuple
    target_parent: tuple | None
    publication: tuple | None
    binding: object

    def describe(self):
        return json.loads(self.description)

    def __reduce__(self):
        raise TypeError('Candidate plans cannot restore host authority')


@dataclass(frozen=True)
class _Authorization:
    plan: CandidatePlan
    binding: object

    def __reduce__(self):
        raise TypeError('Live update authorization cannot be serialized')


class CandidateUpdates:
    """Discovery -> immutable verification -> live host approval -> one apply.

    authorize() is an explicit trusted host call, not a user identity provider.
    Configuration/receipt/model JSON cannot construct a usable approval. The host
    reviews describe() and applies its existing owner authorization to exact data.
    """
    def __init__(self, config, *, runtime_ops=None):
        _need(runtime_ops is None or os.name != 'nt', 'UNSUPPORTED_RUNTIME_TRANSITION')
        self.runtime_ops = runtime_ops
        self.config = _path(config)
        self._binding = object()
        self._plans = {}
        self._authorizations = {}

    def __reduce__(self):
        raise TypeError('Candidate update host cannot be serialized')

    def discover(self):
        return inspect(self.config, runtime_ops=self.runtime_ops)

    def _plan(self, kind, arguments, description, snapshot, manager):
        if self.runtime_ops is not None:
            description['runtime_boundary'] = self.runtime_ops.boundary()
        _need(len(self._plans) < 16, 'PLAN_LIMIT')
        _need(_control_read(self.config) == snapshot, 'CONTROL_DRIFT')
        plan = CandidatePlan(kind, description['operation_id'], str(self.config),
                             snapshot, arguments, _raw(description),
                             tuple(description['config_root']),
                             tuple(description['target_parent']) if kind == 'UPDATE' else None,
                             manager.publication_identity() if os.name == 'nt' else None,
                             self._binding)
        self._plans[id(plan)] = plan
        return plan

    def prepare_update(self, wheel, new_target, wheel_sha256, profile,
                       expected_config_sha256, operation_id):
        _operation_id(operation_id); _digest(wheel_sha256); _digest(expected_config_sha256)
        lifecycle, bootstrap = _helpers()
        _profile(lifecycle, profile)
        adapter = _check_adapter(lifecycle, profile)
        wheel = _path(wheel); new_target = _path(new_target)
        _need(_hash(_read(wheel, 8388608)) == wheel_sha256, 'ARTIFACT_DRIFT')
        # Validates exact payload, metadata and RECORD without installation.
        data = lifecycle.read_wheel(wheel, wheel_sha256, profile=profile, allow_previous=True)
        session = _session(self.config, lifecycle, bootstrap, runtime_ops=self.runtime_ops)
        manager, _, _, raw, _, current, _, previous = session
        try:
            retained = None
            repeated = previous is not None and previous['operation_id'] == operation_id
            if repeated:
                request = _hash(_raw(dict(kind='UPDATE', wheel=str(wheel), target=str(new_target),
                    wheel_sha256=wheel_sha256, profile=profile, expected_config_sha256=expected_config_sha256)))
                _need(previous['kind'] == 'UPDATE' and previous['request_digest'] == request,
                      'OPERATION_CONFLICT')
            else:
                version = lifecycle.wheel_version(data, profile, allow_previous=True)
                _need(lifecycle.supported_version(profile, version), 'HISTORICAL_WHEEL_REQUIRES_ROLLBACK')
                _need(_hash(raw) == expected_config_sha256, 'CONFIG_PRECONDITION_FAILED')
                if self.runtime_ops is not None and new_target.exists():
                    retained = _admit(new_target, lifecycle, bootstrap, profile=profile,
                                      runtime_ops=self.runtime_ops)
                    _need(retained['wheel_digest'] == wheel_sha256, 'ARTIFACT_DRIFT')
                else:
                    lifecycle.new_target(new_target)
                _need(not new_target.is_relative_to(self.config.parent / '.arexon-operations') and
                      not self.config.parent.is_relative_to(new_target) and
                      not new_target.is_relative_to(Path(current['app'])), 'TARGET_CONFLICT')
            arguments = (str(wheel), str(new_target), wheel_sha256, profile,
                         expected_config_sha256, operation_id)
            return self._plan('UPDATE', arguments, dict(kind='UPDATE', operation_id=operation_id,
                wheel=str(wheel), wheel_digest=wheel_sha256, payload_profile=profile,
                new_target=str(new_target), current_app=current, adapter=adapter,
                **({'retained': retained} if self.runtime_ops is not None else {}),
                config_root=list(manager._root_id),
                target_parent=list(_directory_identity(new_target.parent)),
                current_config_digest=_hash(raw), expected_config_digest=expected_config_sha256,
                automatic_replay=False, authority='NOT_GRANTED_BY_PLAN'), raw, manager)
        finally:
            manager.close()

    def prepare_rollback(self, expected_config_sha256, operation_id, update_operation_id):
        _operation_id(operation_id); _operation_id(update_operation_id); _digest(expected_config_sha256)
        lifecycle, bootstrap = _helpers()
        session = _session(self.config, lifecycle, bootstrap, runtime_ops=self.runtime_ops)
        manager, _, _, raw, _, current, _, previous = session
        try:
            repeated = previous is not None and previous['operation_id'] == operation_id
            if repeated:
                request = _hash(_raw(dict(kind='ROLLBACK', update_operation_id=update_operation_id,
                                         expected_config_sha256=expected_config_sha256)))
                _need(previous['kind'] == 'ROLLBACK' and previous['request_digest'] == request,
                      'OPERATION_CONFLICT')
                destination = current
            else:
                _need(_hash(raw) == expected_config_sha256, 'CONFIG_PRECONDITION_FAILED')
                _need(previous is not None and previous['kind'] == 'UPDATE' and
                      previous['operation_id'] == update_operation_id, 'NO_KNOWN_PREVIOUS_APP')
                destination = _admit(previous['before_app']['app'], lifecycle, bootstrap,
                                     expected=previous['before_app'], runtime_ops=self.runtime_ops)
            return self._plan('ROLLBACK', (expected_config_sha256, operation_id, update_operation_id),
                dict(kind='ROLLBACK', operation_id=operation_id, source_update_id=update_operation_id,
                     current_app=current, destination_app=destination,
                     config_root=list(manager._root_id),
                     current_config_digest=_hash(raw), expected_config_digest=expected_config_sha256,
                     automatic_replay=False, authority='NOT_GRANTED_BY_PLAN'), raw, manager)
        finally:
            manager.close()

    def _known(self, plan):
        _need(type(plan) is CandidatePlan and plan.binding is self._binding and
              self._plans.get(id(plan)) is plan, 'UNADMITTED_PLAN')

    def authorize(self, plan):
        """Trusted host approval of this exact reviewed plan, never JSON input."""
        self._known(plan)
        _need(id(plan) not in self._authorizations, 'ALREADY_AUTHORIZED')
        authorization = _Authorization(plan, self._binding)
        self._authorizations[id(plan)] = authorization
        return authorization

    def apply(self, plan, authorization, *, on_event=None):
        self._known(plan)
        _need(type(authorization) is _Authorization and authorization.binding is self._binding and
              authorization.plan is plan and self._authorizations.get(id(plan)) is authorization,
              'LIVE_AUTHORIZATION_REQUIRED')
        # Consume BEFORE any check/effect: unknown failures cannot reuse a ticket.
        self._authorizations.pop(id(plan))
        self._plans.pop(id(plan))
        _need(_directory_identity(self.config.parent) == plan.config_root, 'CONFIG_ROOT_DRIFT')
        _need(_control_read(self.config) == plan.snapshot, 'CONFIG_PRECONDITION_FAILED')
        if self.runtime_ops is not None:
            _need(plan.describe()['runtime_boundary'] == self.runtime_ops.boundary(), 'RUNTIME_BOUNDARY_DRIFT')
        if plan.kind == 'UPDATE':
            _need(_directory_identity(Path(plan.arguments[1]).parent) == plan.target_parent,
                  'TARGET_PARENT_DRIFT')
            return _update(plan.config, *plan.arguments,
                           expected_current=plan.describe()['current_app'],
                           expected_adapter=plan.describe()['adapter'], expected_publication=plan.publication,
                           on_event=on_event, runtime_ops=self.runtime_ops, retained=plan.describe().get('retained'))
        description = plan.describe()
        return _rollback(plan.config, *plan.arguments, expected_current=description['current_app'],
                         expected_destination=description['destination_app'], expected_publication=plan.publication,
                         on_event=on_event, runtime_ops=self.runtime_ops)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    sub = parser.add_subparsers(dest='operation', required=True)
    sub.add_parser('inspect')
    change = sub.add_parser('update')
    change.add_argument('--wheel', type=Path, required=True)
    change.add_argument('--target', type=Path, required=True)
    change.add_argument('--sha256', required=True)
    change.add_argument('--profile', required=True)
    change.add_argument('--expected-config-sha256', required=True)
    change.add_argument('--operation-id', required=True)
    undo = sub.add_parser('rollback')
    undo.add_argument('--expected-config-sha256', required=True)
    undo.add_argument('--operation-id', required=True)
    undo.add_argument('--update-operation-id', required=True)
    try:
        args = parser.parse_args()
        if args.operation == 'inspect':
            result = inspect(args.config)
        else:
            host = CandidateUpdates(args.config)
            if args.operation == 'update':
                plan = host.prepare_update(args.wheel, args.target, args.sha256,
                    args.profile, args.expected_config_sha256, args.operation_id)
            else:
                plan = host.prepare_rollback(args.expected_config_sha256,
                    args.operation_id, args.update_operation_id)
            # An explicit CLI update/rollback invocation is trusted local host
            # authorization for these exact supplied inputs; no config grants it.
            result = host.apply(plan, host.authorize(plan))
        print(json.dumps(result, sort_keys=True, separators=(',', ':')))
        return 6 if result['status'] == 'PARTIAL' else 0
    except KeyboardInterrupt:
        print('{"status":"CANCELLED","automatic_replay":false,"effects":"UNKNOWN_RECONCILE_REQUIRED"}')
        return 130
    except Exception as error:
        code = error.code if type(error) is UpdateError else 'VALIDATION_OR_IO_FAILURE'
        print(json.dumps(dict(status='DENIED', code=code, automatic_replay=False)))
        return 3


if __name__ == '__main__':
    raise SystemExit(main())
