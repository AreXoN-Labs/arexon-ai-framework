"""Validate FS-P02 bounded accounting; never certify legal rights or execute inputs.

Uses only the standard library. --self-test checks fail-closed data invariants on
in-memory copies. Full SPDX JSON Schema validation is a separate, unexecuted gate.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

class InventoryError(ValueError):
    """Inconsistent or incomplete bounded audit data."""


def require(condition, message):
    if not condition:
        raise InventoryError(message)


def validate(register, bom, appendix):
    components = register['components']
    ids = {c['id'] for c in components}
    require(len(ids) == len(components), 'Duplicate component ID')
    require(register['status'] == 'PARTIAL' and register['FND_L05'] == 'OPEN_PARTIAL', 'Inventory invariant failed')
    required = {'name', 'version_status', 'roles', 'origin', 'license_declared', 'license_concluded', 'redistribution', 'obligations', 'notice_status', 'source_availability', 'evidence', 'qualification'}
    notice_ids = {n['sha256'] for n in register['license_texts']}
    for c in components:
        require(required <= c.keys() and all((c[k] for k in required)), c['id'])
        require('version' in c and 'required_notices' in c, 'Inventory invariant failed')
        if c['version'] is None:
            require(c['version_status'] == 'UNKNOWN_NOT_INFERRED', c['id'])
        if 'OS_PROVIDED' in c['roles']:
            require(c['in_retained_runtime'] is False, 'Inventory invariant failed')
            require(c['in_current_framework_wheel'] is False, 'Inventory invariant failed')
            require(c['redistribution'] == 'NOT_REDISTRIBUTED_NO_BUNDLING_PERMISSION_INFERRED', 'Inventory invariant failed')
        for ref in c['required_notices']:
            require(ref == 'repository:LICENSE' or ref in notice_ids, (c['id'], ref))
    for ref in notice_ids:
        marker = 'SHA256 ' + ref + '\nSOURCES '
        require(marker in appendix, 'Missing exact notice text')
        body = appendix.split(marker, 1)[1].split('=' * 72 + '\n', 1)[1]
        body = body.split('\n' + '=' * 72 + '\nSHA256 ', 1)[0]
        require(hashlib.sha256(body[:-1].encode()).hexdigest() == ref, 'Notice text changed')
    members = register['members']
    keys = {(m['container'], m['path']) for m in members}
    require(len(keys) == len(members), 'Duplicate artifact member')
    for m in members:
        require(m['container'] in ids and m['owner'] in ids, 'Inventory invariant failed')
        require(m['path'] and (not m['path'].startswith('/')) and ('..' not in Path(m['path']).parts), 'Inventory invariant failed')
        require('sha256' in m or 'link' in m, 'Inventory invariant failed')
    counts = register['completeness']
    require(sum((m['container'] == 'cpython' for m in members)) == counts['runtime_file_links'] == 8426, 'Inventory invariant failed')
    require(sum((m['container'] == 'framework' for m in members)) == counts['product_wheel_members'] == 31, 'Inventory invariant failed')
    require(sum((m['container'] not in {'cpython', 'framework'} for m in members)) == counts['nested_archive_members'] == 872, 'Inventory invariant failed')
    require(sum(('OS_PROVIDED' in c['roles'] for c in components)) == counts['loaded_external_OS_images'] == 389, 'Inventory invariant failed')
    require(counts['loaded_owned_images'] + counts['loaded_external_OS_images'] == counts['loaded_images'] == 411, 'Inventory invariant failed')
    require(sum(('OWNED_RUNTIME_NATIVE_IMAGE' in c['roles'] for c in components)) == counts['native_outputs'] == 73, 'Inventory invariant failed')
    require(sum((c['id'].startswith('pip-') for c in components)) == counts['pip_vendor_manifest_components'] == 18, 'Inventory invariant failed')
    for edge in register['relationships']:
        require(edge['subject'] in ids and edge['object'] in ids, 'Inventory invariant failed')
    require(bom['spdxVersion'] == 'SPDX-2.3' and bom['dataLicense'] == 'CC0-1.0', 'Inventory invariant failed')
    require(bom['SPDXID'] == 'SPDXRef-DOCUMENT', 'Inventory invariant failed')
    expected = {'SPDXRef-' + i for i in ids}
    actual = {p['SPDXID'] for p in bom['packages']}
    require(len(actual) == len(bom['packages']) and actual == expected, 'Inventory invariant failed')
    require(all((p['filesAnalyzed'] is False for p in bom['packages'])), 'Inventory invariant failed')
    for edge in bom['relationships']:
        require(edge['spdxElementId'] in actual | {'SPDXRef-DOCUMENT'}, 'Inventory invariant failed')
        require(edge['relatedSpdxElement'] in actual, 'Inventory invariant failed')
    expected_edges = {('SPDXRef-' + e['subject'], e['relationship'], 'SPDXRef-' + e['object']) for e in register['relationships']}
    actual_edges = {(e['spdxElementId'], e['relationshipType'], e['relatedSpdxElement']) for e in bom['relationships'] if e['spdxElementId'] != 'SPDXRef-DOCUMENT'}
    require(expected_edges == actual_edges, 'SPDX/register edge direction mismatch')
    return {'status': 'PASS_BOUNDED_ACCOUNTING', 'components': len(components), 'artifact_members': len(members), 'license_texts': len(notice_ids), 'rights': 'PARTIAL_FND_L05_OPEN', 'SPDX_full_schema': 'NOT_RUN'}

def self_test(register, bom, appendix):

    def rejected(change):
        r, b = (copy.deepcopy(register), copy.deepcopy(bom))
        change(r, b)
        try:
            validate(r, b, appendix)
        except InventoryError:
            return
        raise InventoryError('Invalid data was accepted')
    rejected(lambda r, b: r['members'].pop())
    rejected(lambda r, b: r['components'].append(copy.deepcopy(r['components'][0])))
    rejected(lambda r, b: r['components'][0]['required_notices'].append('missing-text'))
    rejected(lambda r, b: next((c for c in r['components'] if 'OS_PROVIDED' in c['roles'])).update(in_retained_runtime=True))
    rejected(lambda r, b: b['packages'].pop())
    def reversed_edge(r, b):
        e = b['relationships'][1]
        e['spdxElementId'], e['relatedSpdxElement'] = e['relatedSpdxElement'], e['spdxElementId']
    rejected(reversed_edge)
    print('PASS: 6 negative accounting/notice/OS-scope/SBOM invariants; no artifact executed')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    register = json.loads((ROOT / 'docs/legal/fs-p02-components.json').read_text())
    bom = json.loads((ROOT / 'docs/legal/fs-p02-sbom.spdx.json').read_text())
    appendix = (ROOT / 'docs/legal/fs-p02-license-texts.txt').read_text()
    print(json.dumps(validate(register, bom, appendix), indent=2))
    if args.self_test:
        self_test(register, bom, appendix)
if __name__ == '__main__':
    main()
