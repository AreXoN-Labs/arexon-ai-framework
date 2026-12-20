"""Owner-operated explicit project notes using the existing cited memory."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat


def open_memory(adapter, root, state, sources, *, load=True):
    from arexon.cli.local import ACTOR, CONFIG, POLICY
    from arexon.context.workspace_memory import WorkspaceMemory
    from arexon.contracts.validation import identity

    root = Path(root).absolute()
    state = Path(state).absolute()
    info = state.lstat()
    if (root.resolve(strict=True) != root or state.resolve(strict=True) != state
        or not root.is_dir() or not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
        or info.st_mode & 0o077 or state.is_relative_to(root) or root.is_relative_to(state)):
        raise ValueError('Use a private state directory separate from the project')
    if any(os.path.lexists(parent/'.git') for parent in (state,*state.parents)):
        raise ValueError('Place explicit memory outside Git worktrees and shared project mirrors')
    if not sources or len(sources) > 24 or len(set(sources)) != len(sources):
        raise ValueError('Select 1–24 distinct current project sources')
    project = adapter._catalog_project(root)
    scope = identity(dict(project_id=project['project_id'],purpose='owner-explicit-project-facts-v1'))
    create = WorkspaceMemory.open if load else WorkspaceMemory
    return create(project,root,state,owner=ACTOR,permission_scope=scope,source_paths=sources,
                                actor=ACTOR,policy_digest=POLICY,config_digest=CONFIG)


def remember(memory, path):
    from arexon.contracts.validation import strict_json
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor,'rb') as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError('Facts must be in an ordinary JSON file')
        data = stream.read(32769)
    if len(data)>32768:
        raise ValueError('Facts file exceeds 32 KiB')
    facts = strict_json(data)
    if not isinstance(facts,list) or not 1<=len(facts)<=20:
        raise ValueError('Supply 1–20 explicit facts')
    entries = set()
    for fact in facts:
        if (not isinstance(fact,dict) or set(fact)!={'id','text','sources'}
            or not isinstance(fact['id'],str) or not 1<=len(fact['id'])<=128 or fact['id'] in entries
            or not isinstance(fact['text'],str) or not 1<=len(fact['text'].strip())<=1000
            or not isinstance(fact['sources'],list) or not 1<=len(fact['sources'])<=24):
            raise ValueError('Invalid or duplicate explicit fact')
        entries.add(fact['id'])
    if hasattr(memory, 'remember_many'):
        memory.remember_many(facts)
    else:
        for fact in facts:
            memory.remember(fact['id'],fact['text'],paths=fact['sources'])
    return memory.save()


def search(memory, query, sources):
    result = memory.search(query,limit=10)
    path_by_id = {'file:'+hashlib.sha256(path.encode('utf-8')).hexdigest():path for path in sources}
    ids = {pin['source_id'] for entry in result['entries'] for pin in entry['sources']}
    return dict(result,cited_sources={key:path_by_id[key] for key in sorted(ids)})


def main(argv, adapter):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--app',type=Path,required=True)
    parser.add_argument('--project-root',type=Path,required=True)
    parser.add_argument('--state-dir',type=Path,required=True)
    parser.add_argument('--source',action='append',required=True)
    sub = parser.add_subparsers(dest='operation',required=True)
    seed = sub.add_parser('remember');seed.add_argument('facts',type=Path)
    lookup = sub.add_parser('search');lookup.add_argument('query')
    lookup.add_argument('--relevant',action='store_true',help='Check the cited sources of lexical matches only')
    recall = sub.add_parser('recall');recall.add_argument('entry_ids',nargs='+')
    sub.add_parser('checkpoints')
    restore = sub.add_parser('restore');restore.add_argument('--expected-digest',required=True)
    args = parser.parse_args(argv)
    try:
        adapter.admit(args.app)
        if args.operation in ('remember','restore'):
            disk=os.statvfs(args.state_dir)
            if disk.f_bavail*disk.f_frsize - (13*8*1024*1024+9)//10 < 30*2**30:
                raise ValueError('The destination would fall below 30 GiB free')
        memory=open_memory(adapter,args.project_root,args.state_dir,args.source,load=False)
        recall_method = 'recall' if args.operation!='recall' or len(args.entry_ids)==1 else 'recall_many'
        required = {'recall':recall_method,'checkpoints':'checkpoints','restore':'checkpoints'}
        if args.operation=='search' and args.relevant:required['search']='search_relevant'
        if args.operation in required and not hasattr(memory,required[args.operation]):
            raise ValueError('This memory operation requires a newer admitted payload')
        if args.operation=='remember':
            result=remember(memory,args.facts)
        elif args.operation=='search':
            result=memory.search_relevant(args.query) if args.relevant else search(memory,args.query,args.source)
        elif args.operation=='recall':
            result=memory.recall(args.entry_ids[0]) if recall_method=='recall' else memory.recall_many(args.entry_ids)
        elif args.operation=='restore':
            result=memory.restore_previous(expected_digest=args.expected_digest)
        else:
            result=memory.checkpoints()
    except ImportError:
        parser.exit(2,'The admitted profile does not ship project memory\n')
    except (OSError,ValueError,TypeError) as error:
        parser.exit(2,str(error)+'\n')
    print(json.dumps(result,ensure_ascii=False))
    return 0
