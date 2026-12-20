from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from arexon.contracts.validation import ContractError
from arexon.policies.git_publication import preview_git


class GitPublicationInventoryTests(unittest.TestCase):
    def test_partitions_oversized_diff_without_dropping_literal_paths(self):
        with TemporaryDirectory() as work:
            root = Path(work)

            def git(*args):
                return subprocess.check_output(
                    ['git', '-C', work, '-c', 'user.name=Fixture',
                     '-c', 'user.email=fixture@example.invalid', *args], stderr=subprocess.DEVNULL,
                ).decode().strip()

            git('init','-q')
            git('commit','--allow-empty','-qm','Empty fixture')
            base = git('rev-parse','HEAD')
            (root/'[literal].txt').write_text(('x'*64+'\n')*9000+'SYNTH_WITNESS\n')
            (root/'another.txt').write_text(('y'*64+'\n')*9000)
            git('add','--','.')
            git('commit','-qm','Qualified two-file range')
            result = preview_git(root,base=base,head=git('rev-parse','HEAD'),destination='test-only',
                                 canaries=(b'SYNTH_WITNESS',))
            self.assertTrue(result['complete'])
            self.assertEqual(result['outgoing_content_inventory'],'PARTITIONED_BY_LITERAL_PATH')
            self.assertEqual(sum(row['view']=='OUTGOING_CONTENT' for row in result['entries']),2)
            self.assertTrue(any(row['view']=='OUTGOING_CONTENT' and 'CANARY' in row['findings']
                                for row in result['entries']))

    def test_reads_real_diff_objects_and_intermediate_history(self):
        with TemporaryDirectory() as work:
            root = Path(work)
            def git(*args):
                return subprocess.check_output(
                    ['git', '-C', work, '-c', 'user.name=Fixture', '-c',
                     'user.email=fixture@example.invalid', *args], stderr=subprocess.DEVNULL,
                ).decode().strip()

            git('init', '-q')
            path = root/'draft.txt'
            path.write_text('starter\n')
            git('add', 'draft.txt')
            git('commit', '-qm', 'Start fixture')
            base = git('rev-parse', 'HEAD')
            marker = 'SYNTHETIC_PUBLICATION_MARKER'
            path.write_text(marker+'\n')
            git('add', 'draft.txt')
            git('commit', '-qm', 'Intermediate fixture')
            path.write_text('final clean text\n')
            git('add', 'draft.txt')
            git('commit', '-qm', 'Final fixture')
            head = git('rev-parse', 'HEAD')
            result = preview_git(root, base=base, head=head,
                                 destination='test-only', canaries=(marker.encode(),))
            (root/'nested').mkdir()
            with self.assertRaises(ContractError):
                preview_git(root/'nested', base=base, head=head, destination='test-only')
            self.assertTrue(result['complete'])
            self.assertEqual(result['status'], 'BLOCKED')
            self.assertTrue(any(row['view']=='OUTGOING_HISTORY' and 'CANARY' in row['findings']
                                for row in result['entries']))
            self.assertFalse(any(row['view']=='OUTGOING_CONTENT' and 'CANARY' in row['findings']
                                 for row in result['entries']))
            self.assertNotIn(marker, str(result))
            self.assertNotIn('draft.txt', str(result))
            self.assertEqual(git('rev-parse', 'HEAD'), head)
            self.assertEqual(result['publication'], 'NOT_PERFORMED')
