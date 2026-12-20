"""Acquire the signed OpenAI terminal components in AreXoN-owned storage."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile

VERSION = '0.179.0'
DMG = 'https://github.com/openai/codex/releases/download/rust-v0.179.0/codex-aarch64-apple-darwin.dmg'
DMG_SHA256 = 'afc24b70c7020ef93158f86c25a6fe47865540d9bfc66cb2d37e2f19827df7e7'
TEAM = '2DC432GLL2'
TERMINAL_FILES = ('bin/codex', 'bin/codex-exec-server', 'bin/codex-code-mode-host', 'codex-path/rg')
PACKAGE = {'layoutVersion': 1, 'version': VERSION, 'target': 'aarch64-apple-darwin',
           'variant': 'codex', 'entrypoint': 'bin/codex', 'execServer': 'bin/codex-exec-server',
           'resourcesDir': 'codex-resources', 'pathDir': 'codex-path'}


def vendor_run(*command):
    result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=180,
                            env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin','LC_ALL':'C'}, check=False)
    if result.returncode:
        raise ValueError(f'{Path(command[0]).name} did not accept the Codex media or binary')
    return result.stdout + result.stderr


def verify_code(path):
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError('Expected an ordinary Codex file')
    vendor_run('/usr/bin/codesign','--verify','--strict','--all-architectures',
               f'-R=anchor apple generic and certificate leaf[subject.OU] = "{TEAM}"',str(path))


def verify_media(dmg):
    with dmg.open('rb') as stream:
        if os.fstat(stream.fileno()).st_size > 250_000_000:
            raise ValueError('Official Codex media exceeds its bound')
        if hashlib.file_digest(stream,'sha256').hexdigest() != DMG_SHA256:
            raise ValueError('Official Codex media digest mismatch')
    verify_code(dmg)
    result = vendor_run('/usr/sbin/spctl','--assess','--type','open','--context',
                        'context:primary-signature','--verbose=2',str(dmg))
    if b'source=Notarized Developer ID' not in result:
        raise ValueError('macOS did not attest notarization for the official Codex media')


@contextmanager
def read_only_mount(dmg, target):
    target.mkdir()
    vendor_run('/usr/bin/hdiutil','attach','-readonly','-nobrowse','-mountpoint',str(target),str(dmg))
    try:
        yield target
    finally:
        vendor_run('/usr/bin/hdiutil','detach',str(target))


def verify_layout(directory):
    manifest = directory/'codex-package.json'
    if (manifest.resolve(strict=True) != manifest or not manifest.is_file()
            or manifest.stat().st_size > 4096 or json.loads(manifest.read_bytes()) != PACKAGE):
        raise ValueError('Unexpected Codex terminal package layout')
def installed_client(client_directory):
    target = client_directory/VERSION
    if not os.path.lexists(target):
        return None
    for place in (client_directory,target,target/'bin',target/'codex-path'):
        info = place.lstat()
        if (place.resolve(strict=True) != place or not stat.S_ISDIR(info.st_mode)
                or info.st_uid != os.getuid() or info.st_mode & 0o022):
            raise ValueError('Managed Codex directories are not safely owned')
    verify_layout(target)
    for name in TERMINAL_FILES:
        verify_code(target/name)
    return str(target/'bin/codex')


def acquire(client_directory):
    # The caller admits this private directory and holds the installation lock.
    existing = installed_client(client_directory)
    if existing is not None:
        print(f'Codex {VERSION} is already available in this setup.')
        return existing
    with tempfile.TemporaryDirectory(prefix='.codex-',dir=client_directory) as work:
        scratch = Path(work)
        dmg = scratch/'Codex.dmg'
        print(f'Downloading the official Codex {VERSION} disk image.',flush=True)
        vendor_run('/usr/bin/curl','-q','--fail','--silent','--show-error','--location',
                   '--proto','=https','--proto-redir','=https','--connect-timeout','15',
                   '--max-time','150','--max-filesize','250000000','--output',str(dmg),DMG)
        print('Checking Codex SHA-256, Developer ID and Apple notarization.',flush=True)
        verify_media(dmg)
        staged = scratch/'client'
        (staged/'bin').mkdir(parents=True)
        (staged/'codex-path').mkdir()
        (staged/'codex-resources').mkdir()
        with read_only_mount(dmg,scratch/'mounted') as mounted:
            verify_layout(mounted)
            manifest = mounted/'codex-package.json'
            for name in TERMINAL_FILES:
                source = mounted/name
                if source.stat().st_size > 310_000_000:
                    raise ValueError('Codex terminal executable exceeds its bound')
                verify_code(source)
                destination = staged/name
                shutil.copyfile(source,destination)
                destination.chmod(0o700)
                verify_code(destination)
            shutil.copyfile(manifest,staged/manifest.name)
        staged.rename(client_directory/VERSION)
    return installed_client(client_directory)
