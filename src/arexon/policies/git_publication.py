"""Read-only publication preview for an explicit local Git commit range."""

import hashlib
import os
from pathlib import Path
import re
import selectors
import subprocess
import time

from arexon.contracts.validation import MAX_BYTES, identity, require
from arexon.policies.publication import preview_publication


_OID = re.compile(r'[0-9a-f]{40}')
_OBJECT_TYPES = {b'commit', b'tree', b'blob', b'tag'}


def _git(root, *args, limit=MAX_BYTES, deadline):
    if time.monotonic() >= deadline:
        return None
    # Avoid caller-injected worktrees, replacement refs and partial-clone fetches.
    env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
    env.update(GIT_OPTIONAL_LOCKS='0', GIT_NO_REPLACE_OBJECTS='1', GIT_NO_LAZY_FETCH='1',
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
               GIT_LITERAL_PATHSPECS='1')
    with subprocess.Popen(['git', '-C', str(root), *args], env=env,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as process, selectors.DefaultSelector() as ready:
        ready.register(process.stdout, selectors.EVENT_READ)
        deadline = min(deadline, time.monotonic() + 15)
        raw = bytearray()
        try:
            while len(raw) <= limit:
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not ready.select(remaining):
                    return None
                chunk = os.read(process.stdout.fileno(), min(65536, limit + 1 - len(raw)))
                if not chunk:
                    return bytes(raw) if process.wait(timeout=max(0, deadline - time.monotonic())) == 0 else None
                raw.extend(chunk)
        except subprocess.TimeoutExpired:
            return None
        finally:
            if process.poll() is None:
                process.kill()
        return None


def preview_git(root, *, base, head, destination, canaries=()):
    """Bind the binary outgoing diff and newly reachable raw Git objects.

    Missing or oversized views are explicitly incomplete. The binary diff
    covers staged commit bytes and paths, with no external diff/conversion.
    A preview scans only a descendant range of two immutable commit IDs.
    """
    require(type(base) is str and _OID.fullmatch(base) and
            type(head) is str and _OID.fullmatch(head), 'INVALID_INPUT exact commit IDs')
    require(type(destination) is str and 0 < len(destination) <= 256, 'INVALID_INPUT destination label')
    root = Path(root).resolve(strict=True)
    deadline = time.monotonic() + 60

    def run(*args, limit=MAX_BYTES):
        return _git(root, *args, limit=limit, deadline=deadline)

    def expired():
        return time.monotonic() >= deadline

    top = run('rev-parse', '--show-toplevel', limit=4096)
    require(top == os.fsencode(root) + b'\n', 'INVALID_INPUT expected exact Git checkout root')
    require(run('rev-parse', '--is-shallow-repository', limit=10) == b'false\n',
            'INCOMPLETE complete Git history required')
    require(all(run('cat-file', '-t', object_id, limit=10) == b'commit\n'
                for object_id in (base, head)), 'INVALID_INPUT expected commit')
    require(run('merge-base', '--is-ancestor', base, head, limit=1) == b'',
            'CONFLICT base must be an ancestor of head')
    commands = {}
    entries = []
    views = []
    unavailable = 0

    def add(view, subject, command):
        nonlocal unavailable
        raw = run(*command)
        if raw is None:
            unavailable += 1
            return False
        subject_digest = identity(subject)
        entries.append(dict(view=view, subject_digest=subject_digest,
                            byte_digest='sha256:'+hashlib.sha256(raw).hexdigest()))
        commands[subject_digest] = command
        return True

    direct = ('diff', '--binary', '--full-index', '--no-ext-diff', '--no-textconv',
              '--no-renames', base, head, '--')
    if add('OUTGOING_CONTENT', ['diff', base, head], direct):
        content_inventory = 'BINARY_DIFF'
    else:
        unavailable = 0
        names = run('diff', '--name-only', '-z', '--no-renames', base, head, '--')
        if names is None or names and not names.endswith(b'\0'):
            unavailable = 1
        else:
            paths = names.split(b'\0')[:-1]
            require(len(paths) <= 4096 and len(paths) == len(set(paths)) and all(paths),
                    'INCOMPLETE Git path inventory')
            for index, name in enumerate(paths):
                if expired():
                    unavailable += len(paths) - index
                    break
                add('OUTGOING_CONTENT', ['diff', base, head, name.hex()], (*direct, os.fsdecode(name)))
        content_inventory = 'PARTITIONED_BY_LITERAL_PATH'
    if not unavailable:
        views.append('OUTGOING_CONTENT')
    remaining_entries = 4096-len(entries)
    history = run('rev-list', '--objects', '--no-object-names', head, '^'+base,
                  limit=remaining_entries*41)
    before = unavailable
    if history is None:
        unavailable += 1
    else:
        ids = history.decode('ascii').splitlines()
        require(len(ids) <= remaining_entries and len(ids) == len(set(ids)) and
                all(_OID.fullmatch(value) for value in ids), 'INCOMPLETE Git object inventory')
        for index, object_id in enumerate(ids):
            if expired():
                unavailable += len(ids) - index
                break
            kind = run('cat-file', '-t', object_id, limit=10)
            if kind is None or kind.strip() not in _OBJECT_TYPES:
                unavailable += 1
                continue
            add('OUTGOING_HISTORY', ['object', object_id],
                ('cat-file', kind.strip().decode('ascii'), object_id))
        if unavailable == before:
            views.append('OUTGOING_HISTORY')
    report = preview_publication(
        inventory=entries, expected_inventory_digest=identity(entries),
        destination_digest=identity({'label': destination, 'base': base, 'head': head}),
        read_exact=lambda row: run(*commands[row['subject_digest']]),
        complete_views=tuple(views), canaries=canaries, is_cancelled=expired)
    return dict(report, base=base, head=head, inventory_unavailable=unavailable,
                outgoing_content_inventory=content_inventory)
