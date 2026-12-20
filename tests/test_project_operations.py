"""Real owned temporary filesystem operations; no other project or Git writes."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from arexon.workflows.operations import Change, OwnedChanges, OperationError, recipe, delegation


class ProjectOperationsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.manager = OwnedChanges(self.root, 'author')
        self.addCleanup(self.manager.close)

    def test_evidence_after_restart_requires_no_plan_and_preserves_drift(self):
        target=self.root/'config.txt'
        target.write_bytes(b'old')
        plan=self.manager.plan('inspect-change',[Change('config.txt',b'old',b'new')])
        self.assertEqual(self.manager.apply(plan)['status'],'APPLIED')
        self.manager.close()
        journal=self.root/'.arexon-operations/inspect-change/journal.json'
        original=journal.read_bytes()
        with OwnedChanges(self.root,'author') as reader:
            completed=reader.evidence('inspect-change')
            self.assertEqual((completed['status'],completed['files'][0]['observed']),('APPLIED','AFTER'))
            self.assertNotIn('old',str(completed))
            with self.assertRaises(OperationError) as outside:
                reader.evidence('inspect-change',allowed_paths={'other.txt'})
            self.assertEqual(outside.exception.code,'EVIDENCE_SCOPE')
            target.write_bytes(b'user edit')
            partial=reader.evidence('inspect-change')
            self.assertEqual((partial['status'],partial['recorded_status'],partial['files'][0]['observed']),
                             ('PARTIAL','APPLIED','OTHER'))
            self.assertEqual(target.read_bytes(),b'user edit')
            self.assertEqual(journal.read_bytes(),original)
            changed=original.replace(b'config.txt',b'other.txt')
            journal.write_bytes(changed)
            with self.assertRaises(OperationError) as caught:reader.evidence('inspect-change')
            self.assertEqual(caught.exception.code,'JOURNAL_DRIFT')

    def test_pending_journal_does_not_claim_success_on_matching_after_bytes(self):
        plan=self.manager.plan('inspect-pending',[Change('config.txt',None,b'written')])
        self.manager.apply(plan)
        path=self.root/'.arexon-operations/inspect-pending/journal.next'
        path.write_bytes(b'incomplete')
        observed=self.manager.evidence('inspect-pending')
        self.assertTrue(observed['pending_journal_write'])
        self.assertEqual(observed['status'],'PARTIAL')
        self.assertEqual(path.read_bytes(),b'incomplete')

    def test_apply_and_rollback_exact_files_with_receipts(self):
        (self.root/'a.txt').write_bytes(b'before')
        p = self.manager.plan('op-one', [Change('a.txt', b'before', b'after'), Change('new.txt', None, b'new')])
        self.assertFalse((self.root/'.arexon-operations').exists())
        self.assertEqual(self.manager.apply(p)['status'], 'APPLIED')
        self.assertEqual((self.root/'a.txt').read_bytes(), b'after')
        self.assertEqual(self.manager.rollback(p)['status'], 'ROLLED_BACK')
        self.assertEqual((self.root/'a.txt').read_bytes(), b'before')
        self.assertFalse((self.root/'new.txt').exists())

    def test_drift_never_overwrites_user_content(self):
        (self.root/'a').write_bytes(b'old')
        p=self.manager.plan('op-one', [Change('a', b'old', b'ours')])
        (self.root/'a').write_bytes(b'user')
        self.assertNotEqual(self.manager.apply(p)['status'], 'APPLIED')
        self.assertEqual((self.root/'a').read_bytes(), b'user')

    def test_rollback_preserves_changed_and_unrelated_files(self):
        p=self.manager.plan('op-one', [Change('new', None, b'ours')])
        self.manager.apply(p)
        (self.root/'new').write_bytes(b'user')
        (self.root/'other').write_bytes(b'unrelated')
        self.assertEqual(self.manager.rollback(p)['status'], 'PARTIAL')
        self.assertEqual((self.root/'new').read_bytes(), b'user')
        self.assertEqual((self.root/'other').read_bytes(), b'unrelated')

    def test_failed_second_publication_can_roll_back_owned_first_file(self):
        (self.root/'a').write_bytes(b'a');(self.root/'b').write_bytes(b'b')
        def event(phase,path):
            if phase=='BEFORE_PUBLISH' and path=='b':raise OSError('private fault')
        manager=OwnedChanges(self.root,'author',on_event=event);self.addCleanup(manager.close)
        p=manager.plan('op-one',[Change('a',b'a',b'A'),Change('b',b'b',b'B')])
        report=manager.apply(p)
        self.assertEqual(report['status'],'PARTIAL')
        self.assertNotIn('private fault',str(report))
        self.assertEqual(manager.rollback(p)['status'],'ROLLED_BACK')
        self.assertEqual((self.root/'a').read_bytes(),b'a')
        self.assertEqual((self.root/'b').read_bytes(),b'b')

    def test_recovery_requires_fresh_host_root_and_exact_plan(self):
        p=self.manager.plan('op-one',[Change('a',None,b'a')]);self.manager.apply(p)
        other=OwnedChanges(self.root,'author');self.addCleanup(other.close)
        recovered=other.plan('op-one',[Change('a',None,b'a')],recovery=True)
        self.assertEqual(other.reconcile(recovered)['files'][0]['observed'],'AFTER')
        self.assertEqual(other.rollback(recovered)['status'],'ROLLED_BACK')
        with self.assertRaises(OperationError):other.apply(p)

    def test_reapply_never_blindly_replays(self):
        p=self.manager.plan('op-one',[Change('a',None,b'a')]);self.manager.apply(p)
        with self.assertRaises(OperationError):self.manager.apply(p)
        self.assertEqual((self.root/'a').read_bytes(),b'a')

    def test_rejects_escape_symlink_hardlink_and_missing_parent(self):
        (self.root/'real').write_bytes(b'x');(self.root/'link').symlink_to(self.root/'real')
        import os
        os.link(self.root/'real',self.root/'hard')
        for path in ('../escape','.git/config','/absolute','link','hard','missing/child'):
            with self.subTest(path=path),self.assertRaises(OperationError):
                self.manager.plan('op-one',[Change(path,b'x',b'y')])

    def test_cross_plan_and_case_conflicts_reject(self):
        self.manager.plan('op-one',[Change('a',None,b'a')])
        with self.assertRaises(OperationError):self.manager.plan('op-two',[Change('A',None,b'b')])
        with self.assertRaises(OperationError):self.manager.plan('op-three',[Change('a',None,b'a'),Change('a',None,b'b')])

    def test_cooperating_writer_gets_busy_not_unbounded_wait(self):
        other=OwnedChanges(self.root,'author');self.addCleanup(other.close)
        q=other.plan('op-two',[Change('b',None,b'b')]);seen=[]
        def event(phase,path):
            if phase=='BEFORE_PUBLISH':
                with self.assertRaises(OperationError) as caught:other.apply(q)
                seen.append(caught.exception.code)
        manager=OwnedChanges(self.root,'author',on_event=event);self.addCleanup(manager.close)
        p=manager.plan('op-one',[Change('a',None,b'a')]);manager.apply(p)
        self.assertEqual(seen,['BUSY'])

    def test_deletion_is_reversible_and_replacement_before_publish_is_detected(self):
        (self.root/'a').write_bytes(b'original')
        p=self.manager.plan('op-one',[Change('a',b'original',None)])
        self.manager.apply(p);self.assertFalse((self.root/'a').exists())
        self.manager.rollback(p);self.assertEqual((self.root/'a').read_bytes(),b'original')
        def event(phase,path):
            if phase=='BEFORE_PUBLISH':(self.root/path).write_bytes(b'user')
        manager=OwnedChanges(self.root,'author',on_event=event);self.addCleanup(manager.close)
        p=manager.plan('op-two',[Change('a',b'original',b'changed')])
        self.assertEqual(manager.apply(p)['status'],'PARTIAL')
        self.assertEqual((self.root/'a').read_bytes(),b'user')

    def test_bounds_and_external_effect_truth_are_explicit(self):
        manager=OwnedChanges(self.root,'author',max_bytes=2);self.addCleanup(manager.close)
        with self.assertRaises(OperationError):manager.plan('large',[Change('a',None,b'123')])
        p=self.manager.plan('op-one',[Change('a',None,b'a')])
        self.assertEqual(self.manager.apply(p)['external_effects'],'UNKNOWN_NOT_OBSERVED')

    def test_recipes_and_delegation_use_registered_callbacks_only(self):
        from arexon.workflows.engine import WorkflowEngine,WorkResult
        callbacks={x:lambda ctx:WorkResult(b'done',{'complete':True}) for x in ('collect','analyze','verify')}
        blue=recipe('research',owner='author',reviewer='reviewer',callbacks=callbacks)
        engine=WorkflowEngine(blue['items'],blue['callbacks'])
        self.assertEqual(engine.run()['status'],'PARTIAL')
        last=blue['items'][-1].item_id
        engine.review(last,reviewer='reviewer',evidence_digest=engine.report()['items'][last]['evidence_digest'],accepted=True,assurance='SELF_DECLARED')
        self.assertEqual(engine.report()['status'],'PASS')
        with self.assertRaises(OperationError):delegation([dict(task_id='a',owner='one',writes=['same']),dict(task_id='b',owner='two',writes=['same'])])
        with self.assertRaises(OperationError):recipe('research',owner='a',reviewer='a',callbacks=callbacks)

    def test_concurrent_target_creation_is_preserved_with_original_backup(self):
        import threading
        ready=threading.Event();written=threading.Event()
        (self.root/'a').write_bytes(b'old')
        def writer():
            if ready.wait(2):
                (self.root/'a').write_bytes(b'user replacement');written.set()
        thread=threading.Thread(target=writer);thread.start();self.addCleanup(thread.join,2)
        def event(phase,path):
            if phase=='AFTER_MOVE':ready.set();self.assertTrue(written.wait(2))
        manager=OwnedChanges(self.root,'author',on_event=event);self.addCleanup(manager.close)
        p=manager.plan('concurrent',[Change('a',b'old',b'ours')])
        self.assertEqual(manager.apply(p)['status'],'PARTIAL')
        self.assertEqual((self.root/'a').read_bytes(),b'user replacement')
        self.assertEqual((self.root/'.arexon-operations/concurrent/owned-before-0').read_bytes(),b'old')
        self.assertEqual(manager.rollback(p)['status'],'PARTIAL')
        self.assertEqual((self.root/'a').read_bytes(),b'user replacement')

    def test_interrupted_move_recovers_exact_inode_without_replay(self):
        (self.root/'a').write_bytes(b'old')
        original_inode=(self.root/'a').stat().st_ino
        def event(phase,path):
            if phase=='AFTER_MOVE':raise KeyboardInterrupt()
        manager=OwnedChanges(self.root,'author',on_event=event);self.addCleanup(manager.close)
        p=manager.plan('interrupted',[Change('a',b'old',b'new')])
        with self.assertRaises(KeyboardInterrupt):manager.apply(p)
        self.assertFalse((self.root/'a').exists())
        recovered=OwnedChanges(self.root,'author');self.addCleanup(recovered.close)
        p=recovered.plan('interrupted',[Change('a',b'old',b'new')],recovery=True)
        self.assertEqual(recovered.reconcile(p)['status'],'PARTIAL')
        self.assertEqual(recovered.rollback(p)['status'],'ROLLED_BACK')
        self.assertEqual((self.root/'a').stat().st_ino,original_inode)
        self.assertEqual((self.root/'a').read_bytes(),b'old')

    def test_late_open_descriptor_writes_remain_in_retained_inode(self):
        (self.root/'a').write_bytes(b'old')
        with (self.root/'a').open('r+b') as external:
            p=self.manager.plan('late-write',[Change('a',b'old',b'ours')])
            self.manager.apply(p)
            external.seek(0);external.write(b'USER LATE');external.flush()
            self.assertEqual(self.manager.rollback(p)['status'],'PARTIAL')
        backup=self.root/'.arexon-operations/late-write/owned-before-0'
        self.assertEqual(backup.read_bytes(),b'USER LATE')
        self.assertEqual((self.root/'a').read_bytes(),b'ours')

    def test_existing_mode_and_original_inode_survive_rollback(self):
        import stat
        path=self.root/'a';path.write_bytes(b'old');path.chmod(0o640);inode=path.stat().st_ino
        p=self.manager.plan('mode',[Change('a',b'old',b'new')]);self.manager.apply(p)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode),0o640)
        self.manager.rollback(p);self.assertEqual(path.stat().st_ino,inode)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode),0o640)

    def test_callback_error_codes_cannot_export_private_messages(self):
        def event(phase,path):raise OperationError('private custom callback detail')
        manager=OwnedChanges(self.root,'author',on_event=event);self.addCleanup(manager.close)
        p=manager.plan('error',[Change('a',None,b'a')]);report=manager.apply(p)
        self.assertNotIn('private custom',str(report))

    def test_journal_drift_cannot_change_exact_recovery_scope(self):
        import json
        p=self.manager.plan('tamper',[Change('a',None,b'a')]);self.manager.apply(p)
        path=self.root/'.arexon-operations/tamper/journal.json';receipt=json.loads(path.read_bytes())
        receipt['files'][0]['path']='other';path.write_text(json.dumps(receipt))
        recovered=OwnedChanges(self.root,'author');self.addCleanup(recovered.close)
        with self.assertRaises(OperationError):
            recovered.plan('tamper',[Change('a',None,b'a')],recovery=True)
        self.assertEqual((self.root/'a').read_bytes(),b'a')

    def test_unrelated_metadata_directory_is_preserved(self):
        directory=self.root/'.arexon-operations';directory.mkdir();(directory/'user').write_bytes(b'user')
        p=self.manager.plan('op-one',[Change('a',None,b'a')])
        with self.assertRaises(OperationError):self.manager.apply(p)
        self.assertFalse((self.root/'a').exists())
        self.assertEqual((directory/'user').read_bytes(),b'user')

    def test_new_target_created_during_rollback_is_not_overwritten(self):
        (self.root/'a').write_bytes(b'old')
        manager=OwnedChanges(self.root,'author');self.addCleanup(manager.close)
        p=manager.plan('rollback-race',[Change('a',b'old',b'new')]);manager.apply(p)
        def event(phase,path):
            if phase=='AFTER_MOVE':(self.root/path).write_bytes(b'concurrent user')
        manager._event=event
        self.assertEqual(manager.rollback(p)['status'],'PARTIAL')
        self.assertEqual((self.root/'a').read_bytes(),b'concurrent user')
        self.assertEqual((self.root/'.arexon-operations/rollback-race/owned-before-0').read_bytes(),b'old')
        self.assertEqual((self.root/'.arexon-operations/rollback-race/owned-after-0').read_bytes(),b'new')

    def test_changed_root_and_closed_manager_do_not_grant_another_root(self):
        p=self.manager.plan('op-one',[Change('a',None,b'a')])
        self.manager.close()
        with self.assertRaises(OperationError):self.manager.apply(p)
        other=self.root/'second';other.mkdir()
        manager=OwnedChanges(other,'author');self.addCleanup(manager.close)
        with self.assertRaises(OperationError):manager.apply(p)
        self.assertFalse((other/'a').exists())

    def test_reconcile_downgrades_external_revert_of_applied_files(self):
        (self.root/'a').write_bytes(b'old')
        p=self.manager.plan('revert',[Change('a',b'old',b'new')]);self.manager.apply(p);(self.root/'a').write_bytes(b'old')
        receipt=self.manager.reconcile(p)
        self.assertEqual(receipt['recorded_status'],'APPLIED');self.assertEqual(receipt['status'],'PARTIAL');self.assertEqual(receipt['files'][0]['observed'],'BEFORE')

    def test_reconcile_downgrades_post_rollback_reapplication(self):
        (self.root/'a').write_bytes(b'old');p=self.manager.plan('reapply',[Change('a',b'old',b'new')]);self.manager.apply(p);self.manager.rollback(p);(self.root/'a').write_bytes(b'new')
        receipt=self.manager.reconcile(p)
        self.assertEqual(receipt['recorded_status'],'ROLLED_BACK');self.assertEqual(receipt['status'],'PARTIAL');self.assertEqual(receipt['files'][0]['observed'],'AFTER')

    def test_reconcile_partial_mixture_keeps_fresh_observations(self):
        (self.root/'a').write_bytes(b'a');(self.root/'b').write_bytes(b'b');p=self.manager.plan('mixed',[Change('a',b'a',b'A'),Change('b',b'b',b'B')]);self.manager.apply(p);(self.root/'a').write_bytes(b'a')
        receipt=self.manager.reconcile(p);self.assertEqual(receipt['status'],'PARTIAL');self.assertEqual([x['observed'] for x in receipt['files']],['BEFORE','AFTER']);self.assertEqual((self.root/'b').read_bytes(),b'B')

    def test_unknown_conflict_or_pending_row_cannot_inherit_terminal_success(self):
        import json
        for number,state in enumerate(('UNKNOWN','CONFLICT','PENDING')):
            path='a'+str(number);(self.root/path).write_bytes(b'old');p=self.manager.plan('status-'+str(number),[Change(path,b'old',b'new')]);self.manager.apply(p)
            journal=self.root/'.arexon-operations'/p.operation_id/'journal.json';value=json.loads(journal.read_bytes());value['files'][0]['state']=state;journal.write_text(json.dumps(value))
            receipt=self.manager.reconcile(p);self.assertEqual(receipt['recorded_status'],'APPLIED');self.assertEqual(receipt['status'],'PARTIAL');self.assertEqual((self.root/path).read_bytes(),b'new')

    def test_all_recipes_have_final_distinct_review_boundary(self):
        for kind,names in [('research',('collect','analyze','verify')),('documentation',('inspect','draft','verify')),('business-analysis',('collect','analyze','validate')),('implementation',('inspect','modify','test'))]:
            blue=recipe(kind,owner='author',reviewer='reviewer',callbacks={name:lambda ctx:None for name in names})
            self.assertEqual([x.callback_key for x in blue['items']],list(names))
            self.assertTrue(blue['items'][-1].requires_review)
        with self.assertRaises(OperationError):
            recipe('research',owner='author',reviewer='reviewer',callbacks={'collect':'import code'})

    def test_invalid_root_and_changed_root_are_closed_failures(self):
        for root in (None,b'/bytes','relative'):
            with self.assertRaises(OperationError):OwnedChanges(root,'author')
        child=self.root/'child';child.mkdir()
        with OwnedChanges(child,'author') as manager:
            p=manager.plan('move',[Change('a',None,b'a')])
            child.rename(self.root/'renamed')
            with self.assertRaises(OperationError):manager.apply(p)
            self.assertFalse((self.root/'renamed/a').exists())

if __name__=='__main__':unittest.main()
