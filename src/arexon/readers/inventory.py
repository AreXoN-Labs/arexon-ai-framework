"""Bounded explicit-root metadata inventory; no content read or code execution."""
import hashlib
from dataclasses import dataclass
import os
import stat
from arexon.contracts.validation import ContractError
from arexon.policies import portable_path
from arexon.readers import windows_entry

_WINDOWS_EXECUTABLE = frozenset({'.bat', '.cmd', '.com', '.cpl', '.dll', '.exe', '.hta',
                                 '.js', '.jse', '.lnk', '.msi', '.ps1', '.psm1', '.py',
                                 '.pyw', '.scr', '.sh', '.vbs', '.vbe', '.wsf', '.wsh'})


@dataclass(frozen=True)
class Inventory:
    files: tuple
    directories: tuple
    identity_digest: str


def _windows_inventory(operation):
    root = operation._windows_root
    backend = root.backend
    files, directories, identities = [], [], []
    count = 0

    def walk(path, handle, prefix, depth):
        nonlocal count
        operation.check_current()
        if depth > 32:
            raise ContractError('INCOMPLETE')
        before = backend.source_metadata(handle)
        identities.append((prefix, before))
        with os.scandir(path) as entries:
            for entry in entries:
                operation.check_current()
                count += 1
                if count > 4096:
                    raise ContractError('INCOMPLETE')
                locator = prefix + entry.name
                portable_path(locator)
                directory = entry.is_dir(follow_symlinks=False)
                child_path, child = windows_entry(backend, path, entry.name, directory=directory)
                try:
                    if directory:
                        directories.append(locator)
                        walk(child_path, child, locator + '/', depth + 1)
                    else:
                        info = backend.source_metadata(child)
                        if info[4] != 1:
                            raise ContractError('DENIED')
                        files.append((locator, child_path.suffix.lower() in _WINDOWS_EXECUTABLE))
                        identities.append((locator, info))
                finally:
                    backend.close_handle(child)
        if before != backend.source_metadata(handle):
            raise ContractError('DRIFT')

    walk(root.path, root.handles[-1], '', 0)
    return files, directories, identities


def inventory(operation, capability, scope):
    operation.require(capability,'metadata.read',operation.project['root_id'],scope)
    if os.name == 'nt':
        try:
            files, directories, identities = _windows_inventory(operation)
        except OSError:
            raise ContractError('DENIED') from None
        operation.require(capability, 'metadata.read', operation.project['root_id'], scope)
        return Inventory(tuple(sorted(files)), tuple(sorted(directories)),
                         hashlib.sha256(repr(sorted(identities)).encode('utf-8')).hexdigest())
    files=[];directories=[];identities=[];count=0
    def walk(fd,prefix,depth):
        nonlocal count
        operation.check_current()
        if depth>32:raise ContractError('INCOMPLETE')
        before=os.fstat(fd)
        identities.append((prefix,before.st_dev,before.st_ino,before.st_mtime_ns,before.st_ctime_ns))
        with os.scandir(fd) as entries:
            names=[]
            for entry in entries:
                count+=1
                if count>4096:raise ContractError('INCOMPLETE')
                path=prefix+entry.name;portable_path(path)
                info=entry.stat(follow_symlinks=False)
                if stat.S_ISLNK(info.st_mode) or getattr(info,'st_file_attributes',0)&0x400:raise ContractError('DENIED')
                names.append((entry.name,path,info))
        for name,path,info in sorted(names):
            operation.check_current()
            if stat.S_ISDIR(info.st_mode):
                child=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
                try:
                    current=os.fstat(child)
                    if (current.st_dev,current.st_ino)!=(info.st_dev,info.st_ino):raise ContractError('DRIFT')
                    directories.append(path);walk(child,path+'/',depth+1)
                finally:os.close(child)
            elif stat.S_ISREG(info.st_mode) and info.st_nlink==1:
                files.append((path,bool(info.st_mode&0o111)))
                identities.append((path,info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns))
            else:raise ContractError('DENIED')
        after=os.fstat(fd)
        if (before.st_dev,before.st_ino,before.st_mtime_ns,before.st_ctime_ns)!=(after.st_dev,after.st_ino,after.st_mtime_ns,after.st_ctime_ns):raise ContractError('DRIFT')
    fd=os.dup(operation._root_fd)
    try:
        walk(fd,'',0)
        root=os.stat(operation._root,follow_symlinks=False)
        if (root.st_dev,root.st_ino)!=operation._root_identity:raise ContractError('DRIFT')
        operation.require(capability,'metadata.read',operation.project['root_id'],scope)
        return Inventory(tuple(sorted(files)),tuple(sorted(directories)),hashlib.sha256(repr(sorted(identities)).encode('utf-8')).hexdigest())
    except OSError:raise ContractError('DENIED') from None
    finally:os.close(fd)
