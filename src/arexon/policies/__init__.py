"""C02 process-local policy. Only reviewed host code may construct TrustedOperation.

This separates authorization from OS isolation and authentication: an external
operator must admit the actual actor, roots and current ceiling. JSON never does so.
"""
import os
import re
import stat
import time
from arexon.contracts.validation import ContractError, canonical, identity, validate_record

ACTIONS = frozenset(('runtime.inspect','project.resolve','source.read','source.retain','metadata.read',
                     'state.read','state.write','state.create','evidence.attach','evidence.evaluate',
                     'review.attest','config.trust','export.prepare','publication.send','install.apply','execution.launch'))
# Later action names are recognized but their execution is not provided by BP02.
EXECUTABLE = frozenset(('project.resolve','source.read','metadata.read','state.read','state.write','state.create'))


class PolicyError(ContractError):
    def __init__(self, reason):
        self.reason=reason  # Fixed core strings only; no input payloads.
        super().__init__('DENIED')


def denied(reason='Invalid trusted scope or capability'):
    raise PolicyError(reason)


def portable_path(value):
    """Strict portable ASCII subset; unsupported Unicode/case aliases are not normalized."""
    if (type(value) is not str or len(value)>2048 or not value
            or any(not re.fullmatch(r'[A-Za-z0-9_-][A-Za-z0-9_.-]*', part) or part.endswith(('.', ' '))
                   or part.split('.')[0].upper() in {'CON','PRN','AUX','NUL',*[f'COM{i}' for i in range(10)],*[f'LPT{i}' for i in range(10)]}
                   for part in value.split('/'))):
        denied()
    return value.split('/')


class Capability:
    __slots__ = ('_operation','_key','_scope','_generation')
    def __init__(self, operation, key, scope, token):
        if token is not operation._mint:
            denied()
        self._operation, self._key, self._scope = operation, key, scope
        self._generation = operation._generation
    def __reduce__(self):
        raise TypeError('Capabilities cannot be serialized')
    def __copy__(self):
        raise TypeError('Capabilities cannot be copied')
    __deepcopy__ = lambda self, memo: self.__copy__()


class TrustedOperation:
    """Trusted in-process host entry, never a deserializer or a Markdown/config loader.

    grants/host_ceiling are exact (action, resource, source/config scope digest)
    triples authenticated outside this process. No wildcards or privilege inference.
    Caller protects root/runtime against hostile concurrent writes. POSIX source
    reads use anchored no-follow descriptors; Windows reads fail closed in BP02.
    """
    def __init__(self, *, project, root, actor, grants=(), host_ceiling=(), policy_digest,
                 config_digest, deadline_ms=1000, repository=None):
        validate_record(project)
        if project['record_type'] != 'Project':
            denied()
        if type(deadline_ms) is not int or not 1<=deadline_ms<=600000:
            raise ContractError()
        if type(actor) is not str or not actor or len(actor)>128:
            denied()
        for value in (policy_digest,config_digest):
            if type(value) is not str or re.fullmatch('sha256:[0-9a-f]{64}',value) is None:
                raise ContractError()
        self.project_bytes = canonical(project)
        self.project = project.copy()
        self.actor = actor
        self.policy_digest, self.config_digest = policy_digest, config_digest
        self.repository = repository
        self._binding = (actor,policy_digest,config_digest,repository)
        self._deadline = time.monotonic() + deadline_ms/1000
        self._generation, self._mint, self._closed, self._cancelled = 0, object(), False, False
        self._issued = set()
        self._grants, self._ceiling = frozenset(grants), frozenset(host_ceiling)
        for key in self._grants | self._ceiling:
            if type(key) is not tuple or len(key)!=3 or key[0] not in ACTIONS or type(key[1]) is not str or not key[1] or type(key[2]) is not str or re.fullmatch('sha256:[0-9a-f]{64}',key[2]) is None:
                raise ContractError()
        self._root = os.fspath(root)
        if not os.path.isabs(self._root):
            denied()
        self._root_fd = None
        self._state_root = None
        self._root_identity = None
        if os.name == 'posix' and os.open in os.supports_dir_fd and hasattr(os,'O_NOFOLLOW'):
            fd=os.open('/',os.O_RDONLY|os.O_DIRECTORY)
            try:
                for part in self._root.split('/')[1:]:
                    if part in ('','.','..'):denied()
                    child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
                    os.close(fd);fd=child
                self._root_fd=fd
                info=os.fstat(fd);self._root_identity=(info.st_dev,info.st_ino)
            except BaseException:
                os.close(fd)
                raise
        elif os.name == 'nt' and any(
                action in ('state.read', 'state.write', 'state.create')
                for action, _, _ in self._grants & self._ceiling):
            from arexon.state import _directory, _directory_identity
            root = _directory(self._root)
            try:
                self._root_identity = _directory_identity(root)
                self._state_root = root
            except BaseException:
                root.close()
                raise
        # The Windows state root admits only the state actions, never source reads.

    def __enter__(self):
        try:
            self.check_current()
            return self
        except BaseException:
            self.close()
            raise
    def __exit__(self, *exc):
        self.close()
    def __reduce__(self):
        raise TypeError('Operations cannot be serialized')
    def close(self):
        if not self._closed:
            self._closed=True
            self._issued.clear()
            if self._root_fd is not None:os.close(self._root_fd)
            if self._state_root is not None:self._state_root.close()
    def revoke(self):
        self._generation+=1
        self._issued.clear()
    def cancel(self):
        self._cancelled=True
        self.revoke()
    def check_current(self):
        if (self._closed or self._cancelled or time.monotonic()>=self._deadline or canonical(self.project)!=self.project_bytes
                or (self.actor,self.policy_digest,self.config_digest,self.repository)!=self._binding):
            denied()
        if self._root_fd is not None:
            info=os.fstat(self._root_fd)
            if (info.st_dev,info.st_ino)!=self._root_identity:denied()
        if self._state_root is not None:
            from arexon.state import _directory_identity
            if _directory_identity(self._state_root) != self._root_identity:
                denied()
        return True
    def authorize(self, action, resource, scope, request=None):
        self.check_current()
        if action not in ACTIONS:raise ContractError('UNSUPPORTED')
        key=(action,resource,scope)
        if action not in EXECUTABLE:raise ContractError('UNSUPPORTED')
        if key not in self._grants:denied('No explicit operator grant')
        if key not in self._ceiling:denied('Current host ceiling forbids the operation')
        if request is not None:
            validate_record(request)
            if (request['record_type']!='Permission' or request['record_class']!='REQUEST'
                    or request['decision']!='PENDING' or request['actor']['actor_id']!=self.actor
                    or request['project_id']!=self.project['project_id']
                    or request['instance_id']!=self.project['origin_instance_id']
                    or request['policy_digest']!=self.policy_digest
                    or (request['action'],request['resource_id'],request['scope_digest'])!=key):
                denied()
        cap=Capability(self,key,scope,self._mint);self._issued.add(cap)
        return cap
    def require(self, cap, action, resource, scope):
        self.check_current()
        key=(action,resource,scope)
        if (type(cap) is not Capability or cap not in self._issued or cap._operation is not self
                or cap._key!=key or cap._scope!=scope or cap._generation!=self._generation
                or key not in self._grants or key not in self._ceiling):
            denied()
        if self._root_fd is None and (self._state_root is None or
                action not in ('state.read', 'state.write', 'state.create')):
            raise ContractError('UNAVAILABLE')
    def resolve(self, cap):
        self.require(cap,'project.resolve',self.project['root_id'],identity(self.project))
        return self.project.copy()
