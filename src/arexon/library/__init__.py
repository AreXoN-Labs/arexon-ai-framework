"""Original specialist guidance, selectively materialized by an admitted host.

No discovery, executable plugins, permissions, model calls or filesystem IO. A
trusted caller supplies the pinned manifest and exact-source reader, then applies
returned changes using the existing ownership-aware lifecycle. References record
design research, not copied expression, source authentication or quality claims.
"""
import hashlib
import json
import re
from copy import deepcopy

from arexon.contracts.validation import strict_json
from arexon.extensions.catalog import GuidanceCatalog
from arexon.workflows.operations import Change


def _need(value):
    if not value:
        raise ValueError('Invalid, conflicting or incomplete specialist library')


def _digest(raw):
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2).encode() + b'\n'


def _original_frontmatter(raw, row):
    """Closed original-bundle header subset, not a general external YAML loader.

    Legacy original32 bodies omit the optional license header; their reviewed MIT
    declaration remains in the bundle and repository license. An explicit contrary
    license, duplicate field or different identity/purpose cannot be concealed by
    recomputing hashes. This consistency check does not authenticate authorship.
    """
    text = raw.decode('utf-8',errors='strict')
    _need('\0' not in text and text.startswith('---\n') and '\n---\n' in text[4:])
    header = text[4:].split('\n---\n',1)[0]
    _need(len(header.encode()) <= 4096)
    fields = {}
    for line in header.splitlines():
        _need(': ' in line)
        key,value = line.split(': ',1)
        _need(key in {'name','description','license'} and key not in fields)
        if value.startswith('"'):
            value = strict_json(value.encode())
        _need(type(value) is str and bool(value))
        fields[key] = value
    _need({'name','description'} <= set(fields))
    _need(fields['name'] == row['id'] and fields['description'] == row['description'])
    _need(fields.get('license','MIT') == 'MIT')


class SkillLibrary:
    """Immutable metadata with dependency closure and selected-byte verification.

    Catalog metadata is cheap; full instructions are acquired only for selected
    skills and their transitive dependencies. Skill IDs never select or launch an
    agent. Existing project guidance and the host's approval rules retain priority.
    """
    def __init__(self, manifest, reader):
        _need(type(manifest) is bytes and len(manifest) <= 262144 and callable(reader))
        value = strict_json(manifest)
        _need(type(value) is dict and set(value) == {'format_version', 'library_id', 'license_expression', 'entries'})
        _need(value['format_version'] == '1.0' and value['library_id'] == 'arexon-specialists-v1' and value['license_expression'] == 'MIT')
        entries = value['entries']
        _need(type(entries) is list and 1 <= len(entries) <= 128)
        self._table = {}
        for row in entries:
            _need(type(row) is dict and set(row) == {'id', 'description', 'requires', 'path', 'digest', 'references'})
            key = row['id']
            _need(type(key) is str and re.fullmatch(r'specialist-[a-z][a-z0-9-]{0,48}', key) is not None and key not in self._table)
            _need(row['path'] == 'skills/' + key + '/SKILL.md')
            _need(type(row['description']) is str and 0 < len(row['description']) <= 256)
            refs = row['references']
            _need(type(refs) is list and len(refs) <= 4 and all(type(ref) is str for ref in refs) and len(set(refs)) == len(refs))
            _need(all(type(ref) is str and re.fullmatch(r'https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/blob/[0-9a-f]{40}/[A-Za-z0-9_./-]+', ref) for ref in refs))
            self._table[key] = deepcopy(row)
        # Reuse the same graph, identifier, duplicate-path and digest validation as
        # the model-visible catalog; a second selector would diverge over time.
        self._catalog = GuidanceCatalog(self._rows(), project=value['library_id'])
        self.digest = self._catalog.digest
        self._reader = reader

    def _rows(self):
        return [dict(id=row['id'], kind='SKILL', path='guidance/specialists/' + row['id'] + '.md',
                     description=row['description'], digest=row['digest'],
                     requires=row['requires'], mandatory=False)
                for row in sorted(self._table.values(), key=lambda row: row['id'])]

    def catalog(self):
        """Metadata only; this method never invokes the source reader."""
        return dict(library_digest=self.digest, entries=self._catalog.rows(),
                    provenance='ORIGINAL_MIT_WITH_DESIGN_REFERENCES',
                    quality='CONTENT_CANDIDATE_NOT_PARITY_QUALIFICATION')

    def materialize(self, selected):
        _need(type(selected) is list and 1 <= len(selected) <= 128 and all(type(key) is str for key in selected) and len(set(selected)) == len(selected))
        _need(all(type(key) is str and key in self._table for key in selected))
        closure = set(selected)
        pending = list(selected)
        while pending:
            for key in self._table[pending.pop()]['requires']:
                if key not in closure:
                    closure.add(key)
                    pending.append(key)
        _need(len(closure) <= 128)
        bodies = {}
        for key in sorted(closure):
            row = self._table[key]
            raw = self._reader(row['path'])
            _need(type(raw) is bytes and 0 < len(raw) <= 16384 and _digest(raw) == row['digest'])
            _original_frontmatter(raw,row)
            bodies['guidance/specialists/' + key + '.md'] = raw
        _need(sum(map(len, bodies.values())) <= 262144)
        rows = [row for row in self._catalog.rows() if row['id'] in closure]
        return dict(library_digest=self.digest, entries=rows, bodies=bodies,
                    observations=dict(requested=len(selected), selected=len(rows),
                        instruction_bytes=sum(map(len, bodies.values())),
                        actual_token_usage=None, agents_launched=0))

    def import_changes(self, existing_manifest, existing_files, selected):
        """Exact owned changes; conflicting IDs/paths/user edits are never replaced.

        The caller acquires existing bytes with its admitted project reader. A
        changed library needs an explicit migration; this import is not an updater.
        Pass the returned paths as OwnedChanges.plan(publication_order=...) to
        publish the catalog last; its default lexical order is unsuitable here.
        Multi-file atomicity is not claimed.
        """
        _need(type(existing_manifest) is bytes and len(existing_manifest) <= 1048576 and type(existing_files) is dict)
        previous = strict_json(existing_manifest)
        _need(type(previous) is dict and set(previous) == {'format_version', 'license_expression', 'entries'})
        _need(previous['format_version'] == '1.0' and previous['license_expression'] == 'MIT')
        entries = previous['entries']
        _need(type(entries) is list and 1 <= len(entries) <= 1024)
        fields = {'id', 'kind', 'path', 'description', 'requires', 'mandatory'}
        _need(all(type(row) is dict and set(row) == fields for row in entries))
        _need(all(type(row['path']) is str for row in entries))
        _need(all(row['path'] in existing_files and type(existing_files[row['path']]) is bytes for row in entries))
        _need(all(0 < len(existing_files[row['path']]) <= 1048576 for row in entries))
        existing_bytes=sum(len(existing_files[row['path']]) for row in entries)
        _need(existing_bytes <= 4*1048576)
        prior = GuidanceCatalog([dict(row, digest=_digest(existing_files[row['path']])) for row in entries], project='import-target')
        prior_rows = {row['id']: row for row in prior.rows()}
        prior_paths = {row['path'].casefold() for row in prior_rows.values()}
        bundle = self.materialize(selected)
        changes = []
        for row in bundle['entries']:
            key, path = row['id'], row['path']
            if key in prior_rows:
                _need(prior_rows[key] == row and existing_files[path] == bundle['bodies'][path])
                continue
            _need(path.casefold() not in prior_paths and path not in existing_files)
            changes.append(Change(path, None, bundle['bodies'][path]))
            entries.append({field: deepcopy(row[field]) for field in fields})
        _need(len(entries) <= 1024)
        if changes:
            _need(existing_bytes+sum(len(change.after) for change in changes) <= 4*1048576)
            manifest=_json(previous)
            if len(manifest)>1048576:
                manifest=json.dumps(previous,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()+b'\n'
            _need(len(manifest)<=1048576)
            changes.append(Change('guidance/catalog.json', existing_manifest, manifest))
        _need(len(changes) <= 32)  # Existing transaction bound; import large bundles in explicit batches.
        return tuple(changes), dict(bundle['observations'], library_digest=self.digest,
                                    changed_files=len(changes), imported=len(changes)-1 if changes else 0)
