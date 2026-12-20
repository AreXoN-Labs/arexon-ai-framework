"""Bounded model-visible guidance catalog. Decisions are data, never authority.

The host supplies an approved catalog and verifies FILE bytes independently. This
module neither discovers files nor calls a model; source bodies are not cataloged.
"""
import hashlib
import json
import re
from copy import deepcopy

_FIELDS={'id','kind','path','description','digest','requires','mandatory'}
_ID=re.compile(r'[a-z][a-z0-9-]{0,63}\Z')
_HASH=re.compile(r'sha256:[0-9a-f]{64}\Z')
_MAX_PAYLOAD_BYTES = 8 * 1024 * 1024

def _need(value):
    if not value:raise ValueError('Invalid, stale or incomplete guidance decision')

def _text(value,limit):
    return type(value) is str and 0<len(value)<=limit and not any(ord(c)<32 for c in value)

def task_digest(task):
    _need(type(task) is str and bool(task.strip()) and len(task)<=16000)
    return 'sha256:'+hashlib.sha256(task.encode('utf-8')).hexdigest()

class GuidanceCatalog:
    """Immutable project-bound metadata, deterministic closure and pinned pages."""
    def __init__(self,rows,*,project):
        _need(_text(project,256) and type(rows) is list and 1<=len(rows)<=4096)
        table={};paths=set()
        for original in rows:
            _need(type(original) is dict and set(original)==_FIELDS)
            row=deepcopy(original);key=row['id'];path=row['path']
            _need(type(key) is str and _ID.fullmatch(key) and key not in table)
            _need(row['kind'] in ('SKILL','AGENT') and _text(row['description'],256 if row['kind']=='AGENT' else 2048))
            _need(type(path) is str and 0<len(path)<=1024 and '\\' not in path)
            _need(all(p and p not in ('.','..') and not p.startswith('.') and ':' not in p and not any(ord(c)<32 for c in p) for p in path.split('/')))
            _need(path.casefold() not in paths);paths.add(path.casefold())
            _need(type(row['digest']) is str and _HASH.fullmatch(row['digest']))
            _need(type(row['mandatory']) is bool and type(row['requires']) is list and len(row['requires'])<=4096)
            _need(all(type(k) is str and _ID.fullmatch(k) for k in row['requires']))
            _need(len(set(row['requires']))==len(row['requires']))
            row['requires']=sorted(row['requires']);table[key]=row
        for row in table.values():
            # Dependencies must exist and cannot silently select an agent.
            _need(all(key in table and table[key]['kind']=='SKILL' for key in row['requires']))
        # Iterative graph traversal avoids recursion limits on valid large catalogs.
        done=set()
        for key in sorted(table):
            stack=[(key,False)];active=set()
            while stack:
                current,exit_node=stack.pop()
                if exit_node:active.remove(current);done.add(current);continue
                if current in done:continue
                _need(current not in active);active.add(current);stack.append((current,True))
                stack.extend((k,False) for k in reversed(table[current]['requires']))
        self._rows=tuple(table[k] for k in sorted(table));self._table=table
        payload=json.dumps(dict(version='guidance-catalog-v1',project=project,entries=self._rows),sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
        _need(len(payload) <= _MAX_PAYLOAD_BYTES)
        self._payload_without_project = len(payload) - self._encoded_project_size(project)
        self.digest='sha256:'+hashlib.sha256(payload).hexdigest()

    @staticmethod
    def _encoded_project_size(project):
        return len(json.dumps(project, ensure_ascii=False).encode('utf-8'))

    def _validate_project_binding(self, project):
        # The entries are already validated. Only the encoded project field can
        # change the canonical payload length when those entries are identical.
        _need(_text(project, 256))
        _need(self._payload_without_project + self._encoded_project_size(project) <= _MAX_PAYLOAD_BYTES)

    def rows(self, *, ids=None):
        rows = self._rows if ids is None else [self._table[key] for key in ids]
        return deepcopy(list(rows))
    def page(self,*,offset=0,limit=50,expected=None):
        _need(type(offset) is int and 0<=offset<=len(self._rows) and type(limit) is int and 1<=limit<=100)
        _need(expected is None or expected==self.digest)
        _need(offset==0 or expected==self.digest)
        entries=deepcopy(list(self._rows[offset:offset+limit]));end=offset+len(entries)
        return dict(catalog_digest=self.digest,total=len(self._rows),entries=entries,next_offset=end if end<len(self._rows) else None)
    def select(self,decision,*,task):
        _need(type(decision) is dict and set(decision)=={'catalog_digest','task_digest','skills','agents','confidence','reason'})
        _need(decision['task_digest']==task_digest(task))
        _need(decision['catalog_digest']==self.digest and decision['confidence']=='HIGH' and _text(decision['reason'],2048))
        selected=set()
        for field,kind in (('skills','SKILL'),('agents','AGENT')):
            values=decision[field];_need(type(values) is list and len(values)<=4096)
            _need(all(type(k) is str and k in self._table and self._table[k]['kind']==kind for k in values))
            _need(len(values)==len(set(values)));selected.update(values)
        selected.update(r['id'] for r in self._rows if r['mandatory'])
        pending=list(selected)
        while pending:
            key=pending.pop()
            for dep in self._table[key]['requires']:
                if dep not in selected:selected.add(dep);pending.append(dep)
        _need(bool(selected))
        rows=[deepcopy(self._table[k]) for k in sorted(selected)]
        return dict(catalog_digest=self.digest,task_digest=task_digest(task),skill_ids=[r['id'] for r in rows if r['kind']=='SKILL'],agent_ids=[r['id'] for r in rows if r['kind']=='AGENT'],paths=[r['path'] for r in rows],entries=rows)
