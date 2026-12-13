"""Bounded explicit-root metadata inventory; no content read or code execution."""
import hashlib
from dataclasses import dataclass
import os
import stat
from arexon.contracts.validation import ContractError
from arexon.policies import portable_path


@dataclass(frozen=True)
class Inventory:
    files: tuple
    directories: tuple
    identity_digest: str


def inventory(operation, capability, scope):
    operation.require(capability,'metadata.read',operation.project['root_id'],scope)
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
