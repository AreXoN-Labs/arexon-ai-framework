#!/usr/bin/env python3
"""Wrap a verified online Lite archive in the native user-home Installer."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as XML
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lifecycle
import macos_delivery as delivery

ROOT = 'AreXoN Lite macOS arm64'
SETUP = Path('Library/Application Support/AreXoN Lite Setup')
LAB = Path('Library/Application Support/AreXoN Lite PKG Lab')
IDENTIFIER = 'org.arexon.lite.setup'
COMMANDS = {'INSTALL.command', 'UPDATE.command', 'ROLLBACK.command', 'UNINSTALL.command'}


def archive_contents(source, pin):
    raw = delivery.read(source, 128 * 1024**2)
    if delivery.digest(raw) != pin:
        raise ValueError('The ZIP does not match the independently verified SHA-256')
    contents = {}
    total = 0
    with zipfile.ZipFile(BytesIO(raw)) as archive:
        for entry in archive.infolist():
            parts = entry.filename.split('/')
            mode = entry.external_attr >> 16
            total += entry.file_size
            if (len(contents) >= 128 or total > 128 * 1024**2 or entry.is_dir()
                    or parts[0] != ROOT or len(parts) < 2
                    or any(not re.fullmatch(r'[A-Za-z0-9._+ -]+', part)
                           or part in ('.', '..') for part in parts[1:])
                    or not stat.S_ISREG(mode)):
                raise ValueError(f'Unsupported archive entry: {entry.filename}')
            path = PurePosixPath(*parts[1:]).as_posix()
            if path in contents or path.endswith('.pkg'):
                raise ValueError('The native wrapper requires the download-first ZIP')
            contents[path] = archive.read(entry)
    required = COMMANDS | {'INSTALL.md', 'LICENSE', 'THIRD-PARTY-NOTICES.md', 'bundle.json', 'SHA256SUMS'}
    if not required <= contents.keys():
        raise ValueError('The ZIP is missing required setup files')
    checks = ''.join(f'{hashlib.sha256(body).hexdigest()}  {name}\n'
                     for name, body in sorted(contents.items()) if name != 'SHA256SUMS').encode()
    if checks != contents['SHA256SUMS']:
        raise ValueError('The ZIP internal file inventory differs')
    manifest = json.loads(contents['bundle.json'])
    version = manifest['version']
    if (not re.fullmatch(r'[0-9][A-Za-z0-9.+]{0,80}', version)
            or not re.fullmatch(r'[a-f0-9]{40}', manifest['source'])):
        raise ValueError('Invalid ZIP version or source revision')
    wheel = manifest['wheel']
    if not re.fullmatch(r'arexon_ai_framework-[A-Za-z0-9.+]+-py3-none-any\.whl', wheel):
        raise ValueError('Invalid application wheel name')
    adapters = lifecycle.DAILY_ADAPTER_FILES + delivery.EXTRA_COMPONENTS
    if set(contents) != required | {wheel} | {'adapter/'+name for name in adapters}:
        raise ValueError('The ZIP contains missing or unexpected delivery files')
    if delivery.digest(contents[wheel]) != manifest['sha256']:
        raise ValueError('The application wheel differs from the ZIP manifest')
    if {name: delivery.digest(contents['adapter/'+name]) for name in adapters} != manifest['adapter']:
        raise ValueError('The adapter inventory differs from the ZIP manifest')
    return contents, manifest


def distribution(version, identifier=IDENTIFIER, *, lab=False):
    doc = XML.Element('installer-gui-script', minSpecVersion='2')
    title = 'AreXoN Lite Isolated PKG Lab' if lab else 'AreXoN Lite Setup'
    XML.SubElement(doc, 'title').text = f'{title} {version}'
    XML.SubElement(doc, 'options', {'hostArchitectures': 'arm64', 'customize': 'never',
                                    'allow-external-scripts': 'false'})
    XML.SubElement(doc, 'domains', {'enable_anywhere': 'false', 'enable_currentUserHome': 'true',
                                    'enable_localSystem': 'false'})
    available_kb = ((30 * 1024**3 + 256 * 1024**2) + 999) // 1000
    XML.SubElement(doc, 'volume-check', script='checkSpace()')
    XML.SubElement(doc, 'script').text = (
        'function checkSpace() { '
        f'if (my.target.availableKilobytes >= {available_kb}) return true; '
        'my.result.type = "Fatal"; '
        'my.result.message = "Setup requires 30 GiB free after its storage reserve."; return false; }'
    )
    for page in ('welcome', 'readme', 'license', 'conclusion'):
        XML.SubElement(doc, page, {'file': page + '.txt', 'mime-type': 'text/plain'})
    choices = XML.SubElement(doc, 'choices-outline')
    XML.SubElement(choices, 'line', choice='setup')
    choice = XML.SubElement(doc, 'choice', id='setup', title=title+' Files')
    XML.SubElement(choice, 'pkg-ref', id=identifier)
    XML.SubElement(doc, 'pkg-ref', id=identifier).text = 'setup.pkg'
    return XML.tostring(doc, encoding='utf-8', xml_declaration=True)


def build(source, pin, output, lab_id=None):
    if sys.platform != 'darwin':
        raise ValueError('The native builder requires macOS')
    contents, manifest = archive_contents(source, pin)
    destination = output.absolute()
    if destination.exists() or destination.is_symlink() or destination.suffix != '.pkg':
        raise ValueError('Choose a new PKG output path')
    delivery.storage(destination.parent, 256 * 1024**2)
    version = manifest['version']
    if lab_id is not None and not re.fullmatch(r'[a-z0-9][a-z0-9-]{5,39}', lab_id):
        raise ValueError('Use a distinct lowercase lab identifier')
    setup_path = LAB/lab_id/version if lab_id else SETUP/version
    identifier = f'{IDENTIFIER}.lab.{lab_id}' if lab_id else IDENTIFIER
    with tempfile.TemporaryDirectory(prefix='arexon-native-', dir=destination.parent) as temp:
        work = Path(temp)
        payload = work/'root'
        setup = payload/setup_path
        resources = work/'resources'
        resources.mkdir()
        (resources/'license.txt').write_bytes(contents['LICENSE'])
        if lab_id:
            setup.mkdir(parents=True)
            inert = delivery.read(source,128 * 1024**2)
            if delivery.digest(inert) != pin:
                raise ValueError('The ZIP changed before assembly')
            delivery.write_new(setup/'REHEARSAL.zip',inert,0o644)
            delivery.write_new(setup/'LAB.txt',(
                f'Isolated staging test {lab_id} for {version}.\n'
                f'REHEARSAL.zip SHA-256 {pin.removeprefix("sha256:")}\n'
                'The archive is inert. Use the separate lab procedure with private HOME and CODEX_HOME.\n'
            ).encode(),0o644)
            (resources/'welcome.txt').write_text(
                'This isolated probe writes only an inert ZIP and a note below its own lab folder.\n'
                'It contains no scripts. It does not activate AreXoN Lite or configure Codex.\n',
                encoding='utf-8')
            (resources/'readme.txt').write_text(
                f'Native staging target: ~/{setup_path}\n'
                'Continue only if this visible lab identifier is the one you decided to test.\n',
                encoding='utf-8')
            (resources/'conclusion.txt').write_text(
                f'Lab staging is complete at ~/{setup_path}. Leave the ZIP unopened.\n'
                'Follow the supplied isolated activation test after verifying that folder.\n',
                encoding='utf-8')
        else:
            for name, data in contents.items():
                target = setup/name
                target.parent.mkdir(parents=True, exist_ok=True)
                delivery.write_new(target,data,0o755 if name in COMMANDS else 0o644)
            (resources/'welcome.txt').write_text(
                'This native Installer places the complete AreXoN Lite setup in your home folder.\n'
                'It leaves active AreXoN and Codex installations alone.\n', encoding='utf-8')
            (resources/'readme.txt').write_text(
                'Setup includes the full 840-resource library. After this wizard, open INSTALL.command\n'
                'for a first install or UPDATE.command for an existing guided installation. Setup checks\n'
                'Python and SQLite, obtains Python from its publisher when needed, and offers optional\n'
                'Codex project registration. Memory and the Dashboard remain available in the manager.\n',
                encoding='utf-8')
            (resources/'conclusion.txt').write_text(
                'Setup files are ready. Open Finder > Go > Go to Folder and enter:\n\n'
                f'~/{setup_path}\n\n'
                'Open INSTALL.command or UPDATE.command. ROLLBACK.command and UNINSTALL.command use '
                'the same owned lifecycle and preserve project records.\n', encoding='utf-8')
        definition = work/'Distribution.xml'
        definition.write_bytes(distribution(version,identifier,lab=bool(lab_id)))
        native_version = re.match(r'^\d+\.\d+\.\d+', version)
        if native_version is None:
            raise ValueError('The application version has no native package version')
        subprocess.run(['/usr/bin/pkgbuild', '--root', str(payload), '--identifier', identifier,
                        '--install-location', '/', '--version', native_version.group(), str(work/'setup.pkg')],
                       check=True, stdout=sys.stderr, timeout=60)
        subprocess.run(['/usr/bin/productbuild', '--distribution', str(definition), '--resources',
                        str(resources), '--package-path', str(work), str(destination)],
                       check=True, stdout=sys.stderr, timeout=60)
    native = delivery.read(destination, 128 * 1024**2)
    return dict(status='UNSIGNED_NATIVE_LAB' if lab_id else 'UNSIGNED_NATIVE_SETUP', version=version, source_revision=manifest['source'],
                zip_sha256=pin, pkg_sha256=delivery.digest(native), pkg_bytes=len(native),
                target='CURRENT_USER_HOME', setup_directory=str(setup_path), package_identifier=identifier)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--lab-id',help='Stage an inert test archive under a separate user-home lab ID')
    args = parser.parse_args()
    try:
        result = build(args.archive,'sha256:'+args.sha256,args.output,args.lab_id)
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, subprocess.SubprocessError) as error:
        parser.exit(2, f'macOS native setup: {error}\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
