import gzip
from io import BytesIO
from pathlib import Path
import subprocess
import tempfile
import unittest
from zipfile import ZipFile

from tools import check_delivery_privacy as privacy


def zipped(member, data, *, comment=b''):
    buffer = BytesIO()
    with ZipFile(buffer, 'w') as archive:
        archive.writestr(member, data)
        archive.comment = comment
    return buffer.getvalue()


class PublicationPrivacyTests(unittest.TestCase):
    def test_scans_only_new_commits_and_checks_both_identities(self):
        public = '100+example@users.noreply.github.com'
        private = 'person@example.test'
        with tempfile.TemporaryDirectory() as name:
            def git(*args):
                return subprocess.check_output(
                    ['git', '-C', name, *args], stderr=subprocess.DEVNULL,
                ).decode().strip()

            def commit(author, committer, message='fixture'):
                git('-c', 'user.name=Example', '-c', f'user.email={committer}',
                    '-c', 'commit.gpgsign=false', 'commit', '--allow-empty',
                    '--author', f'Example <{author}>', '-m', message)
                return git('rev-parse', 'HEAD')

            git('init')
            base = commit(private, private)
            clean = commit(public, public)
            author = commit(private, public)
            committer = commit(public, private)
            head = commit(public, public, f'fixture\n\nCo-authored-by: Example <{private}>')
            issue = lambda start, end: list(privacy.commit_issues(Path(name), start, end, set()))
            self.assertEqual(issue(base, clean), [])
            self.assertCountEqual(
                issue(base, head),
                [f'{author[:12]}:author', f'{committer[:12]}:committer', f'{head[:12]}:trailers'],
            )

            git('checkout','-b','example-branch',clean)
            topic = commit(public, public)
            git('checkout','--detach',head)
            git('-c','user.name=Example','-c',f'user.email={public}',
                '-c','commit.gpgsign=false','merge','--no-ff','-m','synthetic merge',topic)
            merge = git('rev-parse','HEAD')
            self.assertTrue(privacy.exact_merge_author(Path(name),merge,public.encode()))
            self.assertFalse(privacy.exact_merge_author(
                Path(name),merge,b'101+other@users.noreply.github.com'))
            self.assertFalse(privacy.exact_merge_author(Path(name),clean,public.encode()))

    def test_reads_archive_comments_and_nested_wheel_metadata(self):
        wheel = zipped('example.dist-info/METADATA', b'Author-email: person@example.test')
        raw = zipped('example.whl', wheel, comment=b'/Users/sample/private')
        self.assertEqual(privacy.zip_issues(raw, set()), {'email', 'owner-path'})
        self.assertEqual(privacy.zip_issues(zipped('../example', b''), set()), {'unsafe-member-path'})

    def test_requires_matching_embedded_zip_and_reads_windows_resources(self):
        public = zipped('bundle.json', b'{}')
        contact = 'person@example.test'.encode('utf-16-le')
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            exe = root / 'setup.exe'
            archive = root / 'setup.zip'
            archive.write_bytes(public)
            for padding in (b'', b'\x00'):
                exe.write_bytes(b'MZ' + padding + contact + public)
                self.assertEqual(privacy.artifact_issues(exe, set(), archive), {'email'})
            exe.write_bytes(b'MZ' + public + public)
            with self.assertRaises(ValueError):
                privacy.artifact_issues(exe, set(), archive)

    def test_native_payload_rejects_appledouble_and_nonpadding_trailers(self):
        def entry(name, data=b''):
            name = name.encode() + b'\0'
            header = b'070707' + b'0' * 53 + f'{len(name):06o}{len(data):011o}'.encode()
            return header + name + data

        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / 'Payload'
            trailer = entry('TRAILER!!!')
            path.write_bytes(gzip.compress(entry('./Example/install.command') + trailer))
            self.assertEqual(privacy.pkg_payload_issues(path, set()), set())
            path.write_bytes(gzip.compress(entry('./Example/._install.command') + trailer))
            self.assertEqual(privacy.pkg_payload_issues(path, set()), {'pkg-appledouble-metadata'})
            path.write_bytes(gzip.compress(trailer + entry('unexpected')))
            with self.assertRaisesRegex(ValueError, 'trailer'):
                privacy.pkg_payload_issues(path, set())
