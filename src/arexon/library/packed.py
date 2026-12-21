"""Bounded inert native guidance packs; no ECC lookup, imports or model calls.

Canonical Markdown bodies are losslessly embedded in eight reviewed JSON data
assets. C09 admits the complete installed payload separately. This pure adapter
acquires only selected assets from its trusted reader and never executes content.
Original text is the currently supported intake; adapted/external material needs
its own rights-qualified format rather than self-declaring original MIT here.
"""
import re
from copy import deepcopy

from arexon.contracts.validation import canonical, identity, strict_json
from arexon.extensions.catalog import GuidanceCatalog
from arexon.library import SkillLibrary, _digest, _need, _original_frontmatter


_KINDS = {
    'SKILL': ('specialist-', 'skills', 'SKILL.md', 'specialists'),
    'AGENT': ('agent-', 'agents', 'AGENT.md', 'agents'),
    'PROCEDURE': ('procedure-', 'procedures', 'PROCEDURE.md', 'procedures'),
    'COMMAND': ('command-', 'commands', 'COMMAND.md', 'commands'),
    'RULE': ('rule-', 'rules', 'RULE.md', 'rules'),
    'TEMPLATE': ('template-', 'templates', 'TEMPLATE.md', 'templates'),
    'WORKFLOW': ('workflow-', 'workflows', 'WORKFLOW.md', 'workflows'),
}
_ASSETS = frozenset('bundles/part-' + str(index).zfill(2) + '.json' for index in range(8))
_CONTROL_CHARACTERS = re.compile(r'[\x00-\x1f]')
_FIELDS = frozenset(('id','kind','domain','description','requires','activation','acceptance',
                    'license_expression','authors','origin','design_references','path','digest','asset','byte_length'))


def _text(value, maximum):
    return type(value) is str and 0 < len(value) <= maximum and _CONTROL_CHARACTERS.search(value) is None


def _strings(value, maximum, width):
    return type(value) is list and 1 <= len(value) <= maximum and all(_text(v,width) for v in value) and len(set(value)) == len(value)


class PackedLibrary(SkillLibrary):
    """Progressive metadata disclosure and freshly verified decoded-data cache.

    Inherits the existing non-overwriting project import contract. Its returned
    body-first/catalog-last changes require explicit publication_order when applied
    with OwnedChanges, exactly like the original32 library. Identity includes all
    activation, acceptance, origin and asset pins, not just displayed descriptions.
    """
    def __init__(self, manifest, reader):
        _need(type(manifest) is bytes and 0 < len(manifest) <= 1048576 and callable(reader))
        value = strict_json(manifest)
        _need(type(value) is dict and set(value) == {'format_version','library_id','license_expression','entries','assets'})
        _need(value['format_version'] == '2.0' and value['library_id'] == 'arexon-native-v2' and value['license_expression'] == 'MIT')
        assets = value['assets']
        _need(type(assets) is dict and set(assets) == _ASSETS)
        for asset in assets.values():
            _need(type(asset) is dict and set(asset) == {'digest','byte_length'})
            _need(type(asset['digest']) is str and re.fullmatch(r'sha256:[0-9a-f]{64}',asset['digest']))
            _need(type(asset['byte_length']) is int and 0 < asset['byte_length'] <= 262144)
        rows = value['entries']
        _need(type(rows) is list and 1 <= len(rows) <= 1024)
        self._table = {}
        for row in rows:
            _need(type(row) is dict and set(row) == _FIELDS)
            key,kind = row['id'],row['kind']
            _need(type(kind) is str and kind in _KINDS)
            prefix,directory,filename,unused = _KINDS[kind]
            _need(type(key) is str and len(key) <= 63 and re.fullmatch(re.escape(prefix)+r'[a-z][a-z0-9-]*',key) and key not in self._table)
            _need(row['path'] == directory+'/'+key+'/'+filename)
            _need(_text(row['domain'],48) and re.fullmatch(r'[a-z][a-z0-9-]*(/[a-z][a-z0-9-]*)?',row['domain']))
            _need(_text(row['description'],256 if kind == 'AGENT' else 512))
            _need(_strings(row['activation'],8,512) and _strings(row['acceptance'],8,512))
            _need(_strings(row['authors'],8,128) and row['origin'] == 'ORIGINAL' and row['license_expression'] == 'MIT')
            refs = row['design_references']
            _need(type(refs) is list and len(refs) <= 4 and all(type(ref) is str for ref in refs) and len(set(refs)) == len(refs))
            _need(all(re.fullmatch(r'https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/(blob|tree)/[0-9a-f]{40}(?:/[A-Za-z0-9_./-]+)?',ref) for ref in refs))
            _need(type(row['asset']) is str and row['asset'] in _ASSETS)
            _need(type(row['byte_length']) is int and 0 < row['byte_length'] <= 16384)
            self._table[key] = deepcopy(row)
        self._catalog = GuidanceCatalog(self._rows(), project=value['library_id'])
        # Dependencies acquire inert guidance only. A role is always an explicit
        # model/host choice, never selected or launched through a dependency edge.
        _need(all(self._table[key]['kind'] != 'AGENT' for row in self._table.values() for key in row['requires']))
        self.digest = identity(value)
        self._assets = deepcopy(assets)
        self._reader = reader
        self._cache = {}
        self._cache_hits = self._cache_misses = self._asset_reads = 0

    def _rows(self):
        rows = []
        for row in sorted(self._table.values(),key=lambda value:value['id']):
            target = _KINDS[row['kind']][3]
            rows.append(dict(id=row['id'],kind='AGENT' if row['kind'] == 'AGENT' else 'SKILL',
                path='guidance/'+target+'/'+row['id']+'.md',description=row['description'],
                digest=row['digest'],requires=row['requires'],mandatory=False))
        return rows

    def domains(self, *, prefix=None):
        roots = {row['domain'].split('/')[0] for row in self._table.values()}
        _need(prefix is None or type(prefix) is str and prefix in roots)
        groups = {}
        for row in self._table.values():
            if prefix is not None and row['domain'].split('/')[0] != prefix:
                continue
            key = row['domain'].split('/')[0] if prefix is None else row['domain']
            groups.setdefault(key,[]).append(row)
        return dict(library_digest=self.digest,total=len(self._table),
            domains=[dict(id=domain,count=len(values),subdomains=any(row['domain'] != domain for row in values),
                          kinds=sorted({row['kind'] for row in values})) for domain,values in sorted(groups.items())],
            instruction_bodies='NOT_ACQUIRED',actual_token_usage=None)

    def catalog(self, *, domain=None, kind=None, offset=0, limit=50, expected=None):
        known_domains = {row['domain'] for row in self._table.values()} | {row['domain'].split('/')[0] for row in self._table.values()}
        _need(domain is None or type(domain) is str and domain in known_domains)
        _need(kind is None or type(kind) is str and kind in _KINDS)
        view = identity(dict(library=self.digest,domain=domain,kind=kind))
        _need(expected is None or expected == view)
        _need(type(offset) is int and offset >= 0 and type(limit) is int and 1 <= limit <= 100)
        _need(offset == 0 or expected == view)
        keys = sorted(row['id'] for row in self._table.values() if
                      (domain is None or row['domain'] == domain or row['domain'].startswith(domain+'/')) and
                      (kind is None or row['kind'] == kind))
        _need(offset <= len(keys))
        selected = keys[offset:offset+limit]
        end = offset+len(selected)
        return dict(library_digest=self.digest,view_digest=view,total=len(keys),entries=self._catalog.rows(ids=selected),
            routing={key:dict(kind=self._table[key]['kind'],domain=self._table[key]['domain'],activation=deepcopy(self._table[key]['activation'])) for key in selected},
            next_offset=end if end < len(keys) else None,quality='CONTENT_CANDIDATE_NOT_PARITY_QUALIFICATION',
            provenance='ORIGINAL_MIT_WITH_DESIGN_REFERENCES',instruction_bodies='NOT_ACQUIRED')

    def describe(self, key):
        _need(type(key) is str and key in self._table)
        return dict(library_digest=self.digest,entry=deepcopy(self._table[key]),
                    provenance_assurance='REVIEWED_ARTIFACT_REQUIRED_NOT_AUTHENTICATED_BY_METADATA')

    def select(self, decision, *, task):
        _need(type(decision) is dict and decision.get('catalog_digest') == self.digest)
        result = self._catalog.select(dict(decision,catalog_digest=self._catalog.digest),task=task)
        return dict(result,catalog_digest=self.digest,library_digest=self.digest)

    def _acquire(self, asset):
        self._asset_reads += 1
        try:
            raw = self._reader(asset)
        except Exception:
            raise ValueError('Selected library asset unavailable') from None
        pin = self._assets[asset]
        _need(type(raw) is bytes and len(raw) == pin['byte_length'] and _digest(raw) == pin['digest'])
        if asset in self._cache:
            # Always re-acquire/verify exact current bytes before using decoded data.
            self._cache_hits += 1
            return self._cache[asset]
        value = strict_json(raw)
        _need(type(value) is dict and set(value) == {'format_version','entries'} and value['format_version'] == '1.0')
        records = value['entries']
        _need(type(records) is list and len(records) <= 128)
        table = {}
        for record in records:
            _need(type(record) is dict and set(record) == {'id','text'})
            key,text = record['id'],record['text']
            _need(type(key) is str and key in self._table and key not in table and self._table[key]['asset'] == asset)
            _need(type(text) is str and '\0' not in text)
            body = text.encode('utf-8',errors='strict')
            row = self._table[key]
            _need(len(body) == row['byte_length'] and _digest(body) == row['digest'])
            _original_frontmatter(body,row)
            table[key] = body
        _need(set(table) == {row['id'] for row in self._table.values() if row['asset'] == asset})
        self._cache[asset] = table
        self._cache_misses += 1
        return table

    def selected_body_reader(self):
        """Share exact asset checks for one rule selection and its dependencies."""
        verified = {}

        def acquire(asset):
            if asset not in verified:
                verified[asset] = self._acquire(asset)
            return verified[asset]

        def read(key):
            row = self._catalog._table[key]
            return self._materialize([key], acquire)['bodies'][row['path']]

        return read

    def materialize(self, selected):
        return self._materialize(selected, self._acquire)

    def _materialize(self, selected, acquire):
        _need(type(selected) is list and 1 <= len(selected) <= 128 and all(type(key) is str for key in selected) and len(set(selected)) == len(selected))
        _need(all(key in self._table for key in selected))
        closure = set(selected)
        pending = list(selected)
        while pending:
            for key in self._table[pending.pop()]['requires']:
                if key not in closure:
                    closure.add(key)
                    pending.append(key)
        _need(len(closure) <= 128 and sum(self._table[key]['byte_length'] for key in closure) <= 262144)
        assets = {asset:acquire(asset) for asset in sorted({self._table[key]['asset'] for key in closure})}
        rows = self._catalog.rows(ids=sorted(closure))
        bodies = {row['path']:assets[self._table[row['id']]['asset']][row['id']] for row in rows}
        return dict(library_digest=self.digest,entries=rows,bodies=bodies,
            observations=dict(requested=len(selected),selected=len(rows),instruction_bytes=sum(map(len,bodies.values())),
                              actual_token_usage=None,agents_launched=0),
            integrity_scope='SELECTED_ASSETS_ONLY_C09_ADMITS_FULL_PAYLOAD_SEPARATELY')

    def statistics(self):
        return dict(available_entries=len(self._table),
                    available_by_kind={kind:sum(row['kind']==kind for row in self._table.values()) for kind in _KINDS},
                    cache_hits=self._cache_hits,cache_misses=self._cache_misses,asset_reads=self._asset_reads,
                    cached_assets=len(self._cache),cached_instruction_bytes=sum(len(raw) for values in self._cache.values() for raw in values.values()),
                    actual_token_usage=None)

    def verify_all(self):
        """Explicit data integrity inspection, never all-skill outcome qualification."""
        for asset in sorted(self._assets):
            self._acquire(asset)
        return dict(status='PASS_DATA_INTEGRITY_ONLY',library_digest=self.digest,
            entries=len(self._table),instruction_bytes=sum(row['byte_length'] for row in self._table.values()),
            specialist_skills=sum(row['kind'] == 'SKILL' for row in self._table.values()),
            agent_roles=sum(row['kind'] == 'AGENT' for row in self._table.values()),
            procedures=sum(row['kind'] == 'PROCEDURE' for row in self._table.values()),
            command_templates=sum(row['kind'] == 'COMMAND' for row in self._table.values()),
            programming_rules=sum(row['kind'] == 'RULE' for row in self._table.values()),
            project_templates=sum(row['kind'] == 'TEMPLATE' for row in self._table.values()),
            workflow_blueprints=sum(row['kind'] == 'WORKFLOW' for row in self._table.values()),
            instructions_delivered='NOT_RUN',outcome_effectiveness='NOT_QUALIFIED',actual_token_usage=None)
