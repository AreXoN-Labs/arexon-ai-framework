"""Real owned SQLite metadata snapshots using existing C06, no copied grants."""
import sys,tempfile,json,unittest,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from arexon.cli.recovery import ProjectRecovery
class RecoveryTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name).resolve();self.root=self.base/'source';self.root.mkdir();self.parent=self.base/'owned';self.parent.mkdir(mode=0o700)
  self.project=copy.deepcopy(next(r for r in json.loads((ROOT/'docs/specification/stage-05/fixtures/valid-records.json').read_bytes()) if r['record_type']=='Project'));self.target=self.parent/'state';self.host=ProjectRecovery(self.root,self.target,self.project)
 def test_inspection_is_read_only_and_initialize_is_explicit(self):
  with self.assertRaises(ValueError):self.host.inspect()
  self.assertFalse(self.target.exists());self.host.initialize();self.assertEqual(self.host.inspect()['records'],1)
  with self.assertRaises(ValueError):self.host.initialize()
 def test_real_checkpoint_verify_restore_preserves_history_without_current_grants(self):
  self.host.initialize();snap=self.parent/'snapshot';manifest=self.host.checkpoint(snap);self.assertEqual(self.host.read_manifest(snap),manifest);self.assertTrue(self.host.verify_snapshot(snap,manifest));restored=self.host.restore_snapshot(snap,manifest,self.parent/'restored')
  self.assertEqual(restored['activation'],'UNREGISTERED');self.assertFalse(restored['grants_restored']);self.assertNotEqual(restored['project']['origin_instance_id'],self.project['origin_instance_id']);self.assertEqual(restored['state']['records'],1);self.assertEqual(restored['state']['historical_eligibility'],'UNVERIFIED')
 def test_changed_manifest_corrupt_payload_and_existing_destination_fail(self):
  self.host.initialize();snap=self.parent/'snapshot';manifest=self.host.checkpoint(snap)
  bad=dict(manifest,database_digest='sha256:'+'1'*64)
  with self.assertRaises(ValueError):self.host.verify_snapshot(snap,bad)
  existing=self.parent/'keep';existing.mkdir(mode=0o700);(existing/'user').write_text('keep')
  with self.assertRaises(ValueError):self.host.restore_snapshot(snap,manifest,existing)
  self.assertEqual((existing/'user').read_text(),'keep');file=snap/'state.sqlite3';file.write_bytes(file.read_bytes()+b'corrupt')
  with self.assertRaises(ValueError):self.host.verify_snapshot(snap,manifest)
 def test_unknown_operation_never_means_safe_external_replay(self):
  self.host.initialize();r=self.host.operation_status('op-'+'a'*32);self.assertEqual(r['status'],'UNAVAILABLE');self.assertEqual(r['external_replay'],'NOT_AUTHORIZED')
 def test_foreign_project_and_source_state_overlap_are_denied(self):
  self.host.initialize();foreign=dict(self.project,project_id='prj-'+'f'*32,record_id='prj-'+'f'*32)
  with self.assertRaises(ValueError):ProjectRecovery(self.root,self.target,foreign).inspect()
  with self.assertRaises(ValueError):ProjectRecovery(self.root,self.root/'state',self.project).initialize()
if __name__=='__main__':unittest.main()
