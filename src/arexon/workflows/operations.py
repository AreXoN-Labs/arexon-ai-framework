"""Trusted local owned-file edits and reusable workflow recipes.

The host supplies an explicitly admitted root, owner and exact before/after bytes.
These are scope/data, not authentication or a sandbox. Imported JSON never creates
an admitted manager or plan. Standard platform permissions apply unchanged.

POSIX no-follow directory descriptors anchor all data IO. Advisory locking covers
cooperating managers, not arbitrary editors: the trusted host must prevent hostile
concurrent writers. Hash preconditions detect observed drift, but portable POSIX
rename is not filesystem compare-and-swap. A live target is moved aside and the
actual moved inode checked before no-replace publication; concurrent target
creation and late writes to the retained inode are preserved. No cross-file atomicity, power-loss
qualification, automatic replay or rollback of external services is promised.
"""
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
import os
import re
import stat

from arexon.contracts.validation import strict_json
from arexon.policies import portable_path
from arexon.workflows.engine import WorkItem

_REPORT_CODES = frozenset(('DRIFT','BACKUP_DRIFT','STAGING_CONFLICT','STAGING_DRIFT',
    'BYTE_LIMIT','DENIED_FILE','DENIED_PATH','DIRECTORY_LIMIT','FILESYSTEM_DENIED',
    'ROOT_DRIFT','WRITE_FAILED','CLOSED'))


class OperationError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _need(value, code='INVALID_INPUT'):
    if not value:
        raise OperationError(code)


def _name(value):
    _need(type(value) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}', value) is not None)


def _path(value):
    try:
        portable_path(value)
    except Exception:
        raise OperationError('DENIED_PATH') from None
    return value.split('/')


def _hash(raw):
    return None if raw is None else 'sha256:' + hashlib.sha256(raw).hexdigest()


def _raw(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _stamp(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns, info.st_nlink


def _exact(fd, name):
    with os.scandir(fd) as entries:
        for index, entry in enumerate(entries):
            _need(index < 16384, 'DIRECTORY_LIMIT')
            if entry.name == name:
                return
    raise OperationError('DENIED_PATH')


def _read(fd, name, maximum):
    try:
        file = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    except FileNotFoundError:
        return None
    try:
        _exact(fd, name)
        before = os.fstat(file)
        _need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'DENIED_FILE')
        _need(before.st_size <= maximum, 'BYTE_LIMIT')
        body = bytearray()
        while True:
            part = os.read(file, min(65536, maximum + 1 - len(body)))
            if not part:
                break
            body.extend(part)
            _need(len(body) <= maximum, 'BYTE_LIMIT')
        _need(_stamp(before) == _stamp(os.fstat(file)), 'DRIFT')
        _need(_stamp(before) == _stamp(os.stat(name, dir_fd=fd, follow_symlinks=False)), 'DRIFT')
        return bytes(body)
    finally:
        os.close(file)


def _write(fd, name, raw):
    file = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd)
    try:
        view = memoryview(raw)
        while view:
            count = os.write(file, view)
            _need(count > 0, 'WRITE_FAILED')
            view = view[count:]
        os.fsync(file)
    finally:
        os.close(file)


@dataclass(frozen=True)
class Change:
    path: str
    before: bytes | None
    after: bytes | None

    def __post_init__(self):
        _path(self.path)
        _need(self.before is None or type(self.before) is bytes)
        _need(self.after is None or type(self.after) is bytes)
        _need(self.before != self.after, 'NO_CHANGE')


@dataclass(frozen=True)
class _Plan:
    operation_id: str
    changes: tuple
    digest: str
    binding: object

    def __reduce__(self):
        raise TypeError('Plans are host-local scope, never persisted authority')


class OwnedChanges:
    """Finite staged edits of explicit existing parents; no discovery or execution.

    plan() performs reads only. apply() creates one owned metadata namespace and
    stages only changed bytes. A new manager can plan(..., recovery=True) after
    fresh host root admission and re-supplying the exact plan. Journal files are
    evidence, not grants; unknown/unacknowledged effects are never blindly replayed.
    Caller owns retention of journal/backups. Use close()/a context manager for FDs.
    Replacement files retain ordinary POSIX permission bits, not an asserted
    migration of extended ACLs/xattrs; original inode metadata stays in the backup.
    """
    def __init__(self, root, owner, *, max_files=32, max_bytes=8_388_608,
                 max_operations=32, on_event=None):
        _name(owner)
        for value, maximum in ((max_files, 32), (max_bytes, 8_388_608), (max_operations, 32)):
            _need(type(value) is int and 1 <= value <= maximum)
        _need(on_event is None or callable(on_event))
        _need(os.name == 'posix' and hasattr(os, 'O_NOFOLLOW') and os.open in os.supports_dir_fd, 'UNAVAILABLE')
        try:
            root = os.fspath(root)
        except TypeError:
            raise OperationError('DENIED_ROOT') from None
        _need(type(root) is str and len(root) <= 4096 and os.path.isabs(root) and
              all(part not in ('.', '..', '') for part in root.split('/')[1:]), 'DENIED_ROOT')
        from arexon.policies import scoped_directory
        fd = scoped_directory(root, exact=_exact)
        anchored = fd is not None
        if not anchored:
            fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY)
        try:
            if not anchored:
                for part in root.split('/')[1:]:
                    _exact(fd, part)
                    child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                    os.close(fd)
                    fd = child
        except BaseException as error:
            os.close(fd)
            if isinstance(error, OSError):
                raise OperationError('DENIED_ROOT') from None
            raise
        self._root, self._fd, self.owner = root, fd, owner
        info = os.fstat(fd)
        self._root_id = (info.st_dev, info.st_ino)
        self._binding = object()
        self._max_files, self._max_bytes, self._max_operations = max_files, max_bytes, max_operations
        self._event = on_event
        self._plans, self._claims = {}, {}
        self._reserved_bytes = 0

    def __enter__(self):
        self._current()
        return self

    def __exit__(self, *unused):
        self.close()

    def __reduce__(self):
        raise TypeError('Root admission cannot be serialized')

    def close(self):
        if self._fd is not None:
            os.close(self._fd)
            self._fd = None

    def _current(self):
        _need(self._fd is not None, 'CLOSED')
        try:
            info = os.stat(self._root, follow_symlinks=False)
        except OSError:
            raise OperationError('ROOT_DRIFT') from None
        _need((info.st_dev, info.st_ino) == self._root_id and stat.S_ISDIR(info.st_mode), 'ROOT_DRIFT')

    @contextmanager
    def _parent(self, path):
        self._current()
        parts = _path(path)
        fd = os.dup(self._fd)
        try:
            for part in parts[:-1]:
                _exact(fd, part)
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                os.close(fd)
                fd = child
            yield fd, parts[-1]
        except OSError:
            raise OperationError('FILESYSTEM_DENIED') from None
        finally:
            os.close(fd)

    def _observe(self, path):
        with self._parent(path) as (fd, name):
            return _read(fd, name, self._max_bytes)

    def plan(self, operation_id, changes, *, recovery=False, publication_order=None):
        """Default lexical order, or an exact host-supplied publication sequence.

        The sequence is part of the plan digest and must be supplied again for
        recovery. It grants no paths and cannot omit or repeat a planned change.
        """
        _name(operation_id)
        _need(type(recovery) is bool and type(changes) in (tuple, list) and 0 < len(changes) <= self._max_files)
        _need(operation_id not in self._plans and len(self._plans) < self._max_operations, 'OPERATION_CONFLICT')
        _need(all(type(change) is Change for change in changes))
        paths = [change.path.casefold() for change in changes]
        _need(len(paths) == len(set(paths)) and not set(paths).intersection(self._claims), 'FILE_CONFLICT')
        size = sum(len(body) for c in changes for body in (c.before, c.after) if body is not None)
        _need(self._reserved_bytes + size <= self._max_bytes, 'BYTE_LIMIT')
        ordered = tuple(sorted(changes, key=lambda change: change.path))
        if publication_order is not None:
            _need(type(publication_order) in (tuple,list) and
                  all(type(path) is str for path in publication_order) and
                  len(publication_order) == len(changes) and
                  set(publication_order) == {change.path for change in changes}, 'INVALID_INPUT')
            table = {change.path:change for change in changes}
            ordered = tuple(table[path] for path in publication_order)
        descriptor = [dict(path=c.path, before=_hash(c.before), after=_hash(c.after)) for c in ordered]
        digest = _hash(_raw(dict(owner=self.owner, root=list(self._root_id), changes=descriptor)))
        plan = _Plan(operation_id, ordered, digest, self._binding)
        if recovery:
            with self._journal(plan, create=False) as journal:
                self._load(journal, plan)
        else:
            for change in ordered:
                _need(self._observe(change.path) == change.before, 'DRIFT')
        self._plans[operation_id] = plan
        self._reserved_bytes += size
        self._claims.update({path: operation_id for path in paths})
        return plan

    def _validate(self, plan):
        _need(type(plan) is _Plan and plan.binding is self._binding and self._plans.get(plan.operation_id) is plan, 'UNADMITTED_PLAN')
        self._current()

    def _journal(self, plan, *, create):
        return self._journal_named(plan.operation_id, create=create)

    @contextmanager
    def _journal_named(self, operation_id, *, create=False, read_only=False):
        import fcntl
        _name(operation_id)
        self._current()
        marker = _raw(dict(format='arexon-owned-operations-1', owner=self.owner, root=list(self._root_id)))
        base = lock = journal = None
        try:
            if create:
                try:
                    os.mkdir('.arexon-operations', 0o700, dir_fd=self._fd)
                    base = os.open('.arexon-operations', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=self._fd)
                    _write(base, 'owner.json', marker)
                    os.fsync(base)
                except FileExistsError:
                    pass
            if base is None:
                base = os.open('.arexon-operations', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=self._fd)
            _need(_read(base, 'owner.json', 4096) == marker, 'UNOWNED_METADATA')
            access = os.O_RDONLY if read_only else os.O_RDWR
            flags = access | os.O_NOFOLLOW | os.O_NONBLOCK | (os.O_CREAT if create else 0)
            lock = os.open('lock', flags, 0o600, dir_fd=base)
            info = os.fstat(lock)
            _need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'UNOWNED_METADATA')
            try:
                fcntl.flock(lock, (fcntl.LOCK_SH if read_only else fcntl.LOCK_EX) | fcntl.LOCK_NB)
            except BlockingIOError:
                raise OperationError('BUSY') from None
            if create:
                with os.scandir(base) as entries:
                    for count, unused in enumerate(entries, 1):
                        _need(count < self._max_operations + 2, 'OPERATION_LIMIT')
                try:
                    os.mkdir(operation_id, 0o700, dir_fd=base)
                except FileExistsError:
                    raise OperationError('ALREADY_RECORDED') from None
                os.fsync(base)
            _exact(base, operation_id)
            journal = os.open(operation_id, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=base)
            yield journal
        except OSError:
            raise OperationError('JOURNAL_UNAVAILABLE') from None
        finally:
            if journal is not None:
                os.close(journal)
            if lock is not None:
                os.close(lock)
            if base is not None:
                os.close(base)

    def _save(self, fd, receipt):
        # A leftover temporary journal after interruption is not silently discarded.
        _write(fd, 'journal.next', _raw(receipt))
        os.replace('journal.next', 'journal.json', src_dir_fd=fd, dst_dir_fd=fd)
        os.fsync(fd)

    def _load_receipt(self, fd, operation_id):
        body = _read(fd, 'journal.json', 1_048_576)
        _need(body is not None, 'RECOVERY_UNAVAILABLE')
        value = strict_json(body)
        fields = {'format','operation_id','owner','plan_digest','status','error',
                  'external_effects','atomicity','files'}
        _need(type(value) is dict and fields <= set(value) <= fields | {'journal_status'}, 'JOURNAL_DRIFT')
        _need(value['format'] == 'arexon-file-operation-1' and
              value['status'] in ('STAGED','PARTIAL','APPLIED','ROLLED_BACK') and
              value['external_effects'] == 'UNKNOWN_NOT_OBSERVED' and
              value['atomicity'] == 'PER_FILE_ONLY_NOT_CROSS_FILE' and
              (value['error'] is None or type(value['error']) is str and
               value['error'] in _REPORT_CODES | {'FILESYSTEM_OR_CALLBACK_FAILURE'}) and
              value.get('journal_status','UNKNOWN_RECONCILE_REQUIRED') == 'UNKNOWN_RECONCILE_REQUIRED',
              'JOURNAL_DRIFT')
        _need(value['operation_id'] == operation_id and value['owner'] == self.owner, 'JOURNAL_DRIFT')
        files = value['files']
        _need(type(files) is list and 0 < len(files) <= self._max_files, 'JOURNAL_DRIFT')
        descriptors, paths = [], set()
        for row in files:
            _need(type(row) is dict and set(row) == {'path','before','after','state'}
                  and row['state'] in ('PENDING','APPLYING','APPLIED','ROLLED_BACK','UNKNOWN','CONFLICT'),
                  'JOURNAL_DRIFT')
            _path(row['path'])
            key = row['path'].casefold()
            _need(key not in paths and row['before'] != row['after'] and all(
                item is None or type(item) is str and re.fullmatch(r'sha256:[a-f0-9]{64}',item)
                for item in (row['before'],row['after'])), 'JOURNAL_DRIFT')
            paths.add(key)
            descriptors.append(dict(path=row['path'],before=row['before'],after=row['after']))
        pin = _hash(_raw(dict(owner=self.owner,root=list(self._root_id),changes=descriptors)))
        _need(value['plan_digest']==pin, 'JOURNAL_DRIFT')
        return value

    def _load(self, fd, plan):
        value = self._load_receipt(fd, plan.operation_id)
        _need(value['plan_digest'] == plan.digest, 'JOURNAL_DRIFT')
        return value

    def evidence(self, operation_id, *, allowed_paths=None):
        """Observe recorded digests and current named files without creating a plan."""
        with self._journal_named(operation_id, read_only=True) as journal:
            receipt = self._load_receipt(journal, operation_id)
            if allowed_paths is not None:
                _need(all(row['path'] in allowed_paths for row in receipt['files']), 'EVIDENCE_SCOPE')
            receipt['recorded_status'] = receipt['status']
            try:
                os.stat('journal.next', dir_fd=journal, follow_symlinks=False)
            except FileNotFoundError:
                pending = False
            else:
                pending = True
            if pending or receipt.get('journal_status'):
                receipt['status'] = 'PARTIAL'
            remaining = self._max_bytes
            for row in receipt['files']:
                try:
                    with self._parent(row['path']) as (fd, name):
                        data = _read(fd, name, remaining)
                    digest = _hash(data)
                    remaining -= len(data) if data is not None else 0
                    observed = ('BEFORE' if digest == row['before'] else
                                'AFTER' if digest == row['after'] else 'OTHER')
                except (OSError, ValueError):
                    observed, digest = 'UNAVAILABLE', None
                row.update(observed=observed, current_digest=digest)
                expected = {'APPLIED': 'AFTER', 'ROLLED_BACK': 'BEFORE'}.get(receipt['recorded_status'])
                if expected is None or row['state'] != receipt['recorded_status'] or observed != expected:
                    receipt['status'] = 'PARTIAL'
            receipt.update(scope='LOCAL_EVIDENCE_ONLY_NO_AUTHORITY_OR_REPLAY', pending_journal_write=pending)
            return receipt

    def _notify(self, phase, path):
        if self._event is not None:
            self._event(phase, path)

    @staticmethod
    def _restore_moved(journal, moved, parent, name):
        """Restore an inode only to an absent name; never clobber another writer."""
        try:
            os.link(moved, name, src_dir_fd=journal, dst_dir_fd=parent, follow_symlinks=False)
        except FileExistsError:
            return False
        os.unlink(moved, dir_fd=journal)
        os.fsync(parent)
        return True

    def _publish(self, change, journal, index, *, reverse=False):
        before, after = (change.after, change.before) if reverse else (change.before, change.after)
        with self._parent(change.path) as (parent, name):
            original = 'owned-before-' + str(index)
            if reverse and after is not None:
                _need(_read(journal, original, self._max_bytes) == after, 'BACKUP_DRIFT')
            _need(_read(parent, name, self._max_bytes) == before, 'DRIFT')
            self._notify('BEFORE_ROLLBACK' if reverse else 'BEFORE_PUBLISH', change.path)
            # Rewalk under the original anchor and reject a replaced parent/name.
            with self._parent(change.path) as (check, unused):
                _need((os.fstat(parent).st_dev, os.fstat(parent).st_ino) ==
                      (os.fstat(check).st_dev, os.fstat(check).st_ino), 'DRIFT')
            _need(_read(parent, name, self._max_bytes) == before, 'DRIFT')
            if before is not None:
                moved = ('owned-after-' if reverse else 'owned-before-') + str(index)
                _need(_read(journal, moved, self._max_bytes) is None, 'STAGING_CONFLICT')
                # Atomic movement captures the actual inode, including an editor
                # replacement racing the final check. No live target is replaced.
                os.rename(name, moved, src_dir_fd=parent, dst_dir_fd=journal)
                os.fsync(parent);os.fsync(journal)
                self._notify('AFTER_MOVE', change.path)
                if _read(journal, moved, self._max_bytes) != before:
                    self._restore_moved(journal, moved, parent, name)
                    raise OperationError('DRIFT')
            if after is not None:
                stage = original if reverse else 'after-' + str(index)
                _need(_read(journal, stage, self._max_bytes) == after, 'STAGING_DRIFT')
                if not reverse and before is not None:
                    mode = stat.S_IMODE(os.stat(original, dir_fd=journal, follow_symlinks=False).st_mode) & 0o777
                    stage_fd = os.open(stage, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=journal)
                    try:
                        os.fchmod(stage_fd, mode)
                    finally:
                        os.close(stage_fd)
                # link is atomic no-replace on the same filesystem. A concurrent
                # new target wins and is preserved alongside our retained backup.
                os.link(stage, name, src_dir_fd=journal, dst_dir_fd=parent, follow_symlinks=False)
                os.unlink(stage, dir_fd=journal)
            os.fsync(parent)

    def apply(self, plan):
        self._validate(plan)
        with self._journal(plan, create=True) as journal:
            receipt = dict(format='arexon-file-operation-1', operation_id=plan.operation_id,
                owner=self.owner, plan_digest=plan.digest, status='STAGED', error=None,
                external_effects='UNKNOWN_NOT_OBSERVED', atomicity='PER_FILE_ONLY_NOT_CROSS_FILE',
                files=[dict(path=c.path,before=_hash(c.before),after=_hash(c.after),state='PENDING') for c in plan.changes])
            self._save(journal, receipt)
            try:
                # Stage desired bytes before any publication. Original inodes are
                # moved into retained backups, avoiding redundant full-file copies.
                for index, change in enumerate(plan.changes):
                    _need(self._observe(change.path) == change.before, 'DRIFT')
                    if change.after is not None:
                        _write(journal, 'after-' + str(index), change.after)
                for index, change in enumerate(plan.changes):
                    row = receipt['files'][index]
                    row['state'] = 'APPLYING'
                    self._save(journal, receipt)
                    self._publish(change, journal, index)
                    row['state'] = 'APPLIED'
                    self._save(journal, receipt)
                    self._notify('AFTER_PUBLISH', change.path)
                _need(all(self._observe(c.path) == c.after for c in plan.changes), 'DRIFT')
                receipt['status'] = 'APPLIED'
            except BaseException as error:
                code = error.code if type(error) is OperationError and error.code in _REPORT_CODES else 'FILESYSTEM_OR_CALLBACK_FAILURE'
                receipt.update(status='PARTIAL', error=code)
                try:
                    self._save(journal, receipt)
                except (OSError, ValueError):
                    receipt['journal_status'] = 'UNKNOWN_RECONCILE_REQUIRED'
                if not isinstance(error, Exception):
                    raise
            else:
                self._save(journal, receipt)
            if receipt['status'] == 'APPLIED':
                self._release(plan)
            return deepcopy(receipt)

    def reconcile(self, plan):
        """Observe exact files; no effects are replayed or authorization restored."""
        self._validate(plan)
        with self._journal(plan, create=False) as journal:
            receipt = self._load(journal, plan)
            receipt['recorded_status'] = receipt['status']
            for index, (row, change) in enumerate(zip(receipt['files'], plan.changes)):
                try:
                    current = self._observe(change.path)
                    row['observed'] = 'BEFORE' if current == change.before else 'AFTER' if current == change.after else 'OTHER'
                    row['current_digest'] = _hash(current)
                    row['backups'] = []
                    for prefix in ('owned-before-', 'owned-after-'):
                        name = prefix + str(index)
                        raw = _read(journal, name, self._max_bytes)
                        if raw is not None:
                            row['backups'].append(dict(relative_path='.arexon-operations/'+plan.operation_id+'/'+name,digest=_hash(raw)))
                except (OSError, ValueError):
                    row.update(observed='UNAVAILABLE', current_digest=None)
                row['recorded_state'] = row['state']
                expected = {'APPLIED':'AFTER', 'ROLLED_BACK':'BEFORE'}.get(row['state'])
                if row['state'] in ('APPLYING','ROLLING_BACK','UNKNOWN','CONFLICT') or row['observed'] in ('OTHER','UNAVAILABLE') or (expected is not None and row['observed'] != expected):
                    row['execution_truth'] = 'UNKNOWN_REQUIRES_HOST_RECONCILIATION'
                    receipt['status'] = 'PARTIAL'
            if receipt['recorded_status'] in ('APPLIED','ROLLED_BACK') and any(row['state'] != receipt['recorded_status'] for row in receipt['files']):
                receipt['status'] = 'PARTIAL'
            receipt['scope'] = 'OBSERVATION_ONLY_NO_AUTOMATIC_REPLAY'
            return receipt

    def rollback(self, plan):
        """Restore only acknowledged owned after-state; preserve drift/unknown effects."""
        self._validate(plan)
        with self._journal(plan, create=False) as journal:
            receipt = self._load(journal, plan)
            for index in reversed(range(len(plan.changes))):
                change, row = plan.changes[index], receipt['files'][index]
                try:
                    current = self._observe(change.path)
                    if current == change.before:
                        row['state'] = 'ROLLED_BACK'
                    elif row['state'] == 'APPLIED' and current == change.after:
                        self._publish(change, journal, index, reverse=True)
                        row['state'] = 'ROLLED_BACK'
                    elif current is None and change.before is not None:
                        # Interrupted move-before-publication: restore only the
                        # exact retained inode into an absent destination. No
                        # arbitrary effect is replayed or new user file replaced.
                        original = 'owned-before-' + str(index)
                        if _read(journal, original, self._max_bytes) == change.before:
                            with self._parent(change.path) as (parent, name):
                                restored = self._restore_moved(journal, original, parent, name)
                            row['state'] = 'ROLLED_BACK' if restored else 'CONFLICT'
                        else:
                            row['state'] = 'UNKNOWN'
                    else:
                        row['state'] = 'CONFLICT' if current != change.after else 'UNKNOWN'
                    self._save(journal, receipt)
                except (OSError, ValueError):
                    row['state'] = 'UNKNOWN'
                    # Preserve diagnostics even when disk failure prevents a new journal.
                    receipt['journal_status'] = 'UNKNOWN_RECONCILE_REQUIRED'
            receipt['status'] = 'ROLLED_BACK' if all(row['state']=='ROLLED_BACK' for row in receipt['files']) else 'PARTIAL'
            try:
                self._save(journal, receipt)
            except (OSError, ValueError):
                receipt['journal_status'] = 'UNKNOWN_RECONCILE_REQUIRED'
            if receipt['status'] == 'ROLLED_BACK':
                self._release(plan)
            return deepcopy(receipt)

    def _release(self, plan):
        for change in plan.changes:
            if self._claims.get(change.path.casefold()) == plan.operation_id:
                self._claims.pop(change.path.casefold())


def delegation(assignments):
    """Exclusive write ownership data only; no native agents or permission grants."""
    _need(type(assignments) is list and 0 < len(assignments) <= 32)
    tasks, paths, output = set(), set(), []
    for row in assignments:
        _need(type(row) is dict and set(row) == {'task_id','owner','writes'})
        _name(row['task_id']);_name(row['owner'])
        _need(row['task_id'] not in tasks and type(row['writes']) is list and len(row['writes']) <= 32, 'TASK_CONFLICT')
        tasks.add(row['task_id'])
        claimed = []
        for path in row['writes']:
            _path(path)
            _need(path.casefold() not in paths, 'FILE_CONFLICT')
            paths.add(path.casefold());claimed.append(path)
        output.append(dict(task_id=row['task_id'],owner=row['owner'],writes=sorted(claimed),
                           native_execution='NOT_RUN',authority='HOST_OWNED_NO_NEW_GRANTS'))
    return output


def recipe(kind, *, owner, reviewer, callbacks):
    """Concrete sequential recipes executed only through a supplied trusted registry.

    The final verification result uses WorkflowEngine's artifact-bound review gate.
    A distinct reviewer must attest it after run(); no reviewer/agent is launched.
    """
    stages = {'research':('collect','analyze','verify'),
              'documentation':('inspect','draft','verify'),
              'business-analysis':('collect','analyze','validate'),
              'implementation':('inspect','modify','test')}
    _need(type(kind) is str and kind in stages)
    _name(owner);_name(reviewer)
    _need(owner != reviewer, 'SELF_REVIEW')
    names = stages[kind]
    _need(type(callbacks) is dict and set(callbacks) == set(names) and all(callable(fn) for fn in callbacks.values()), 'UNREGISTERED_CALLBACK')
    items = tuple(WorkItem(kind+'-'+name, owner, name,
        dependencies=() if index==0 else (kind+'-'+names[index-1],),
        acceptance=('complete',), requires_review=index==len(names)-1)
        for index,name in enumerate(names))
    return dict(items=items,callbacks=dict(callbacks),reviewer=reviewer,
                recipe=kind,review_scope='EXACT_FINAL_VERIFICATION_ARTIFACT_AND_DEPENDENCY_DIGESTS',
                execution='TRUSTED_IN_PROCESS_ONLY',native_agents='NOT_RUN')
