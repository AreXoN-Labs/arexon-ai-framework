#!/usr/bin/env python3
"""Build a disposable BP04 interpreter with pinned upstream SQLite.

Only the hosted product workflow uses this runtime. The stock interpreter
remains available to the below-floor native research workflow.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile
from zipfile import ZipFile


PYTHON_SOURCE = {
    '3.12.16': 'b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c',
    '3.13.18': 'abb0102e6d4ae027509bcb82327d9dd85515b44a3ba8ad538cfc5e9847029f68',
    '3.14.11': '700b6544c39dab58dcde2d9358e77a3408995aa1bf9fa6eb51105432fe4e6335',
}
SQLITE_VERSION = '3.55.0'
SQLITE_SOURCE_ID = '2026-12-07 14:18:39 c63252be05c68d554991a6c822b67595ea358916c16f2c27d1c611000e56a985'
SQLITE_AMALGAMATION = 'd1ae05ff834bde94ce8d795034d3727ea12fae09711b96703539ba580b824214'
SQLITE_WINDOWS = '5f7a30b2c16df8173222e9f2d32713ee894c0b8bc71e378d5880043ed3820a14'
SQLITE_SITE = 'https://sqlite.org/2026'


def download(url, output, algorithm, digest, maximum):
    subprocess.run(
        ['curl', '--disable', '--fail', '--silent', '--show-error', '--location',
         '--proto', '=https', '--proto-redir', '=https', '--max-time', '60',
         '--max-filesize', str(maximum), '--output', str(output), url],
        check=True, timeout=70)
    payload = output.read_bytes()
    if len(payload) > maximum or hashlib.new(algorithm, payload).hexdigest() != digest:
        raise ValueError(f'Native build input failed integrity verification: {output.name}')


def extract_zip_member(archive, member, output, maximum):
    with ZipFile(archive) as source:
        info = source.getinfo(member)
        if info.file_size > maximum or stat.S_ISLNK(info.external_attr >> 16):
            raise ValueError(f'Unexpected upstream archive member: {member}')
        with source.open(info) as original, output.open('xb') as target:
            shutil.copyfileobj(original, target)


def run(argv, cwd, environment):
    subprocess.run(argv, cwd=cwd, env=environment, check=True, timeout=480)


def build_posix(version, work, prefix):
    amalgamation = work / 'sqlite-amalgamation.zip'
    download(f'{SQLITE_SITE}/sqlite-amalgamation-3550000.zip', amalgamation,
             'sha3_256', SQLITE_AMALGAMATION, 4_000_000)
    sqlite = work / 'sqlite'
    sqlite.mkdir()
    for name in ('sqlite3.c', 'sqlite3.h'):
        extract_zip_member(amalgamation, f'sqlite-amalgamation-3550000/{name}',
                           sqlite / name, 12_000_000)

    archive = work / f'Python-{version}.tar.xz'
    download(f'https://www.python.org/ftp/python/{version}/{archive.name}', archive,
             'sha256', PYTHON_SOURCE[version], 32_000_000)
    with tarfile.open(archive, 'r:xz') as source:
        source.extractall(work, filter='data')
    source = work / f'Python-{version}'

    home = work / 'build-home'
    home.mkdir()
    env = {
        'PATH': os.defpath,
        'HOME': str(home),
        'LC_ALL': 'C',
        'TMPDIR': str(home),
        'LIBSQLITE3_CFLAGS': f'-I{sqlite}',
        'LIBSQLITE3_LIBS': f'{sqlite / "libsqlite3.a"} -lm',
        'CONFIG_SITE': '/dev/null',
    }
    run(['cc', '-O2', '-fPIC', '-DSQLITE_THREADSAFE=1', '-DSQLITE_OMIT_LOAD_EXTENSION',
         '-c', 'sqlite3.c', '-o', 'sqlite3.o'], sqlite, env)
    run(['ar', 'rcs', 'libsqlite3.a', 'sqlite3.o'], sqlite, env)
    run(['./configure', f'--prefix={prefix}', '--without-ensurepip'], source, env)
    run(['make', '-j2'], source, env)
    run(['make', 'altinstall', 'COMPILEALL_OPTS=-j1'], source, env)
    return prefix / 'bin' / ('python' + version.rsplit('.', 1)[0])


def prepare_windows(work, prefix):
    archive = work / 'sqlite-dll-win-x64.zip'
    download(f'{SQLITE_SITE}/sqlite-dll-win-x64-3550000.zip', archive,
             'sha3_256', SQLITE_WINDOWS, 2_000_000)
    candidate = work / 'sqlite3.dll'
    extract_zip_member(archive, 'sqlite3.dll', candidate, 4_000_000)
    stock = Path(sys.base_prefix).resolve(strict=True)
    def exclude(directory, names):
        # Keep the vendor bytecode inventory and Lib/venv/scripts launcher
        # templates. Exclude only the top-level tooling or replaced DLL.
        relative = Path(directory).relative_to(stock)
        excluded = {
            Path('.'): {'scripts', 'sqlite3.dll'},
            Path('Lib'): {'site-packages'},
            Path('DLLs'): {'sqlite3.dll'},
        }.get(relative, set())
        return {name for name in names if name.casefold() in excluded}

    shutil.copytree(stock, prefix, ignore=exclude)
    shutil.copyfile(candidate, prefix / 'DLLs' / candidate.name)
    executable = prefix / 'python.exe'
    # Populate any missing early startup caches before runtime admission.
    subprocess.run([str(executable), '-I', '-S', '-c', 'pass'],
                   check=True, timeout=30)
    return executable


CHECK = """
import hashlib, json, os, platform, sqlite3, sys
from pathlib import Path

prefix, python, version, expected_source, expected_dll = sys.argv[1:]
if Path(sys.base_prefix).resolve() != Path(prefix).resolve():
    raise RuntimeError('Interpreter escaped private runtime')
if platform.python_version() != python or sqlite3.sqlite_version != version:
    raise RuntimeError('Native runtime version mismatch')
if os.name == 'nt':
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    handle = kernel.GetModuleHandleW
    handle.argtypes = [wintypes.LPCWSTR]
    handle.restype = wintypes.HMODULE
    module = kernel.GetModuleFileNameW
    module.argtypes = [wintypes.HMODULE, wintypes.LPWSTR, wintypes.DWORD]
    module.restype = wintypes.DWORD
    name = ctypes.create_unicode_buffer(32768)
    dll = handle('sqlite3.dll')
    count = module(dll, name, len(name)) if dll else 0
    expected = Path(prefix, 'DLLs', 'sqlite3.dll')
    if not 0 < count < len(name) or Path(name.value).resolve() != expected.resolve():
        raise RuntimeError('Unexpected SQLite loader identity')
    if hashlib.sha256(expected.read_bytes()).hexdigest() != expected_dll:
        raise RuntimeError('SQLite DLL identity changed')
with sqlite3.connect(':memory:', autocommit=True) as db:
    source = db.execute('SELECT sqlite_source_id()').fetchone()[0]
    options = sorted(row[0] for row in db.execute('PRAGMA compile_options'))
    if os.name != 'nt' and not {'THREADSAFE=1', 'OMIT_LOAD_EXTENSION'} <= set(options):
        raise RuntimeError('Unexpected SQLite compile options')
    if source != expected_source:
        raise RuntimeError('Unexpected SQLite source identity')
print(json.dumps({'python': python, 'sqlite': version, 'source_id': source,
                  'compile_options': options}))
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work-dir', required=True, type=Path)
    parser.add_argument('--github-env', required=True, type=Path)
    args = parser.parse_args()
    version = '.'.join(map(str, sys.version_info[:3]))
    if version not in PYTHON_SOURCE or sys.platform not in ('darwin', 'linux', 'win32'):
        raise ValueError('Unsupported hosted product cell')
    work = args.work_dir.resolve()
    if any(ch.isspace() for ch in str(work)):
        raise ValueError('Hosted compiler work directory contains whitespace')
    work.mkdir(mode=0o700)
    prefix = work / 'python'
    executable = prepare_windows(work, prefix) if os.name == 'nt' else build_posix(version, work, prefix)
    dll = work / 'sqlite3.dll'
    digest = hashlib.sha256(dll.read_bytes()).hexdigest() if os.name == 'nt' else ''
    backend = work / 'setuptools-84.2.1-py3-none-any.whl'
    download('https://files.pythonhosted.org/packages/ef/55/6dc6d6bb953bdfc52519a0059592c52b6e3b8ad51cf8256dffceb55b0610/setuptools-84.2.1-py3-none-any.whl',
             backend, 'sha256', 'ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2',
             2_097_152)
    result = subprocess.run(
        [str(executable), '-I', '-S', '-B', '-c', CHECK,
         str(prefix), version, SQLITE_VERSION, SQLITE_SOURCE_ID, digest],
        check=True, capture_output=True, timeout=30, text=True)
    observed = json.loads(result.stdout)
    print(json.dumps(observed, sort_keys=True))
    with args.github_env.open('a', encoding='utf-8') as stream:
        stream.write(f'BP04_PYTHON={executable.as_posix()}\n')
        stream.write(f'BP04_BUILD_BACKEND={backend.as_posix()}\n')


if __name__ == '__main__':
    main()
