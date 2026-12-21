#!/usr/bin/env python3
"""Check newly published Git identities and Lite installer metadata without logging values."""
import argparse
import gzip
from io import BytesIO
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile
import zipfile
import zlib

OID = re.compile(r'[0-9a-f]{40}')
NOREPLY = re.compile(rb'(?:[0-9]+\+)?[a-z0-9-]+@users\.noreply\.github\.com', re.I)
EMAIL = re.compile(rb'[a-z0-9.!#$%&\x27*+/=?^_`{|}~-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+', re.I)
OWNER_PATH = re.compile(
    rb'(?:/Users/|/home/|[A-Z]:[\\/](?:Users|Documents and Settings)[\\/])'
    rb'(?!example(?:[\\/]|\b))[^\x00\s]+', re.I)
CREDENTIAL = re.compile(
    rb'-----BEGIN (?:OPENSSH |RSA |EC |DSA |ENCRYPTED )?PRIVATE KEY-----'
    rb'|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|AKIA[A-Z0-9]{16}')
IDENTITY = re.compile(rb'([^<>\r\n]+) <([^<>\r\n]+)> [0-9]+ [+-][0-9]{4}')
ARTIFACT_LIMIT = 128 * 1024**2
METADATA_LIMIT = 1024**2
METADATA_FILES = {'metadata', 'pkg-info', 'wheel', 'record', 'bundle.json', 'distribution',
                  'packageinfo', 'bom', 'info.plist', 'artifact-manifest.json', 'sha256sums'}


def allowed(email, explicit):
    return (NOREPLY.fullmatch(email) is not None
            or email.lower() in {b'noreply@github.com', b'github-actions[bot]@users.noreply.github.com'}
            or email.lower() in explicit)


def metadata_issues(raw, explicit, *, binary=False):
    variants = [raw]
    if binary:
        # Windows executable resource strings can begin at either byte alignment.
        variants.extend(raw[offset:].decode('utf-16-le', errors='ignore').encode() for offset in (0,1))
    issues = set()
    for data in variants:
        if any(not allowed(match.group(), explicit) for match in EMAIL.finditer(data)):
            issues.add('email')
        if OWNER_PATH.search(data):
            issues.add('owner-path')
        if CREDENTIAL.search(data):
            issues.add('credential-pattern')
    return issues


def git(repo, *args):
    return subprocess.check_output(['git', '--no-replace-objects', '-C', str(repo), *args], stderr=subprocess.DEVNULL, timeout=30)


def commit_issues(repo, left, right, explicit):
    if not all(OID.fullmatch(ref) for ref in (left,right)):
        raise ValueError('Provide exact Git commit identifiers')
    commits = git(repo, 'rev-list', f'{left}..{right}', '--').splitlines()
    for oid in commits:
        text = git(repo, 'cat-file', 'commit', oid.decode())
        envelope, _, message = text.partition(b'\n\n')
        headers = envelope.splitlines()
        for role in (b'author',b'committer'):
            rows = [line[len(role)+1:] for line in headers if line.startswith(role+b' ')]
            match = IDENTITY.fullmatch(rows[0]) if len(rows)==1 else None
            if (match is None or not allowed(match[2],explicit)
                    or not match[1].decode('utf-8', errors='replace').isprintable()
                    or metadata_issues(match[1],explicit)):
                yield f'{oid.decode()[:12]}:{role.decode()}'
        trailers = subprocess.check_output(
            ['git', '-C', str(repo), 'interpret-trailers', '--parse'],
            input=message, stderr=subprocess.DEVNULL, timeout=30,
        )
        if metadata_issues(trailers,explicit):
            yield f'{oid.decode()[:12]}:trailers'



def exact_merge_author(repo, oid, expected):
    if not OID.fullmatch(oid) or NOREPLY.fullmatch(expected) is None:
        raise ValueError('Provide an exact merge SHA and GitHub noreply address')
    header = git(repo, 'cat-file', 'commit', oid).partition(b'\n\n')[0].splitlines()
    authors = [IDENTITY.fullmatch(line[7:]) for line in header if line.startswith(b'author ')]
    return (sum(line.startswith(b'parent ') for line in header) == 2
            and len(authors) == 1 and authors[0] is not None
            and authors[0][2].lower() == expected.lower())

def bounded(path, limit):
    if not path.is_file() or path.is_symlink() or path.stat().st_size>limit:
        raise ValueError('Missing, redirected or oversized metadata input')
    with path.open('rb') as stream:
        raw = stream.read(limit+1)
    if len(raw)>limit:
        raise ValueError('Oversized metadata input')
    return raw


def zip_issues(raw, explicit, *, nested=False):
    findings = set()
    with zipfile.ZipFile(BytesIO(raw)) as archive:
        members = archive.infolist()
        if (len(members)>4096 or sum(member.file_size for member in members)>ARTIFACT_LIMIT
                or len({member.filename for member in members})!=len(members)):
            raise ValueError('ZIP inventory limit or duplicate member')
        findings.update(metadata_issues(archive.comment,explicit))
        for member in members:
            name = member.filename
            path = PurePosixPath(name)
            if path.is_absolute() or '..' in path.parts or re.match(r'^[a-zA-Z]:',name) or '\\' in name:
                findings.add('unsafe-member-path')
            findings.update(metadata_issues(name.encode()+b'\n'+member.comment,explicit))
            findings.update(metadata_issues(member.extra,explicit,binary=True))
            if member.is_dir():
                continue
            if path.suffix.lower()=='.whl' and not nested:
                findings.update(zip_issues(archive.read(member),explicit,nested=True))
            elif path.name.lower() in METADATA_FILES:
                if member.file_size>METADATA_LIMIT:
                    raise ValueError('ZIP metadata exceeds its bound')
                findings.update(metadata_issues(archive.read(member),explicit))
    return findings


def pkg_payload_issues(path, explicit):
    """Check the gzip/odc payload emitted by the current macOS installer builder."""
    findings = set()
    remaining = ARTIFACT_LIMIT
    with gzip.open(path, 'rb') as payload:
        def read(size):
            nonlocal remaining
            if size > remaining:
                raise ValueError('Expanded PKG payload exceeds its bound')
            raw = payload.read(size)
            if len(raw) != size:
                raise ValueError('Truncated PKG payload')
            remaining -= size
            return raw

        for _ in range(4096):
            header = read(76)
            if header[:6] != b'070707':
                raise ValueError('Unsupported PKG payload format')
            lengths = header[59:76]
            if not re.fullmatch(rb'[0-7]{17}', lengths):
                raise ValueError('Invalid PKG entry bounds')
            name_size,file_size = int(lengths[:6],8),int(lengths[6:],8)
            if not 1 < name_size <= 4096:
                raise ValueError('Invalid PKG entry name length')
            name = read(name_size)
            if not name.endswith(b'\0') or b'\0' in name[:-1]:
                raise ValueError('Invalid PKG entry name')
            name = name[:-1]
            if name == b'TRAILER!!!':
                padding = payload.read(min(remaining+1,4097))
                if file_size or len(padding)>min(remaining,4096) or any(padding) or payload.read(1):
                    raise ValueError('Invalid PKG payload trailer')
                return findings
            findings.update(metadata_issues(name,explicit))
            if name.startswith(b'/') or b'..' in name.split(b'/'):
                findings.add('unsafe-member-path')
            if name.rsplit(b'/',1)[-1].startswith(b'._'):
                findings.add('pkg-appledouble-metadata')
            while file_size:
                block = min(file_size,65536)
                read(block)
                file_size -= block
    raise ValueError('PKG member inventory exceeds its bound')


def artifact_issues(path, explicit, windows_zip=None):
    raw = bounded(path,ARTIFACT_LIMIT)
    issues = metadata_issues(path.name.encode(),explicit)
    suffix = path.suffix.lower()
    if suffix in ('.zip','.whl'):
        return issues | zip_issues(raw,explicit)
    if suffix=='.exe':
        if windows_zip is None or not raw.startswith(b'MZ'):
            raise ValueError('A Windows EXE requires its exact embedded ZIP')
        body = bounded(windows_zip,ARTIFACT_LIMIT)
        if raw.count(body)!=1:
            raise ValueError('The EXE did not contain exactly one copy of the input ZIP')
        return issues | zip_issues(body,explicit) | metadata_issues(raw.replace(body,b'',1),explicit,binary=True)
    if suffix=='.pkg':
        with tempfile.TemporaryDirectory(prefix='arexon-package-metadata-') as name:
            snapshot = Path(name)/'candidate.pkg'
            snapshot.write_bytes(raw)
            root = Path(name)/'expanded'
            subprocess.run(['/usr/sbin/pkgutil','--expand',str(snapshot),str(root)],
                           check=True,capture_output=True,timeout=60)
            components = list(root.rglob('*'))
            if not any(item.name=='Distribution' and item.is_file() for item in components):
                raise ValueError('Native installer has no distribution metadata')
            if not any(item.name=='Payload' and item.is_file() for item in components):
                raise ValueError('Native installer has no component payload')
            for item in components:
                if item.is_symlink():
                    raise ValueError('Native installer metadata contains a link')
                issues.update(metadata_issues(item.relative_to(root).as_posix().encode(),explicit))
                if item.is_file() and item.name=='Payload':
                    if item.stat().st_size>ARTIFACT_LIMIT:
                        raise ValueError('Compressed PKG payload exceeds its bound')
                    issues.update(pkg_payload_issues(item,explicit))
                elif item.is_file() and item.name.lower() in METADATA_FILES:
                    issues.update(metadata_issues(bounded(item,METADATA_LIMIT),explicit,binary=item.name=='Bom'))
        return issues
    raise ValueError('Unsupported delivery artifact')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path.cwd())
    parser.add_argument('--commits', nargs=2, metavar=('BASE','HEAD'))
    parser.add_argument('--merge-author', nargs=2, metavar=('MERGE','EXPECTED_NOREPLY'))
    parser.add_argument('--artifact', type=Path, action='append', default=[])
    parser.add_argument('--windows-zip', type=Path)
    parser.add_argument('--allow-email', action='append', default=[],
                        help='One explicitly approved public address, matched exactly')
    args=parser.parse_args()
    if not (args.commits or args.artifact or args.merge_author):
        parser.error('Select a Git range, a delivery artifact, or both')
    explicit={address.lower().encode() for address in args.allow_email}
    findings=[]
    try:
        if args.commits:
            findings.extend(commit_issues(args.repo,*args.commits,explicit))
        if args.merge_author and not exact_merge_author(args.repo,args.merge_author[0],args.merge_author[1].encode()):
            findings.append('merge:author-mismatch')
        for index,path in enumerate(args.artifact,1):
            flags=artifact_issues(path,explicit,args.windows_zip)
            findings.extend(f'artifact#{index}:{flag}' for flag in sorted(flags))
    except (OSError,ValueError,RuntimeError,EOFError,zipfile.BadZipFile,zlib.error,subprocess.SubprocessError) as error:
        # Exception messages from external input can contain sensitive bytes.
        print(f'BLOCKED: metadata intake could not be completed ({type(error).__name__})')
        return 2
    if findings:
        print('FAIL: ' + ', '.join(findings))
        return 1
    print(f'PASS: selected metadata scope, {len(args.artifact)} delivery artifacts')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
