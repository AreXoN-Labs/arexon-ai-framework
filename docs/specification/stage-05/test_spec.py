"""Finite contract/DDL experiments using synthetic data. No production implementation."""
import copy
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from spec_oracle import (MAX_BYTES, canonical, check, identity, registry, schema_check,
                         strict_json, validate_record)

ROOT = Path(__file__).parent
FIXTURES = json.loads((ROOT/'fixtures/valid-records.json').read_text())
if isinstance(FIXTURES, dict): FIXTURES = list(FIXTURES.values())
EXAMPLES = {r['record_type']:r for r in FIXTURES}
DDL = (ROOT/'sql/001-initial.sql').read_text()
PROJECT = EXAMPLES['Project']['project_id']
HASH = 'sha256:' + 'a'*64


class WireTests(unittest.TestCase):
    def mutated(self, kind, key, value):
        data = copy.deepcopy(EXAMPLES[kind]); data[key] = value
        with self.assertRaises((ValueError, UnicodeError)): validate_record(data)

    def test_all_shapes(self):
        for record in FIXTURES:
            with self.subTest(kind=record['record_type']):
                validate_record(strict_json(canonical(record)))

    def test_strict_ingress_negatives(self):
        for raw in (b'{"a":1,"a":2}', b'1.0', b'1e1', b'NaN', b'Infinity', b'9007199254740992',
                    b'\xef\xbb\xbf{}', b'"\xff"', b'"\\ud800"', b'{}{}', b'['*65+b'0'+b']'*65,
                    b' '* (MAX_BYTES+1)):
            with self.subTest(raw=raw[:40]):
                with self.assertRaises((ValueError,UnicodeError)): strict_json(raw)

    def test_bool_integer_unknown_version_fields(self):
        self.mutated('Project','revision', True)
        self.mutated('Project','revision', '1')
        self.mutated('Project','schema_version', '2.0')
        self.mutated('Project','unknown', 'ignored')
        self.mutated('Project','created_at', '2026-02-31T12:00:00.000000Z')
        self.mutated('Project','project_id', 'prj-'+'f'*32)

    def test_frozen_keyword_reference_fail_closed(self):
        schemas = registry()
        for node in ({'not':{}},{'$ref':'https://example.invalid/untrusted#/$defs/Code'},
                     {'type':'object','additionalProperties':True}):
            with self.subTest(node=node):
                with self.assertRaises(ValueError): schema_check(node, schemas)

    def test_canonical_identity(self):
        self.assertEqual(identity({'b':1,'a':'é'}), identity({'a':'é','b':1}))
        self.assertNotEqual(identity({'a':'é'}), identity({'a':'e\u0301'}))
        self.assertNotEqual(identity({'a':True}), identity({'a':1}))

    def test_telemetry_null_is_not_zero(self):
        self.mutated('TokenMeasurement','input_tokens',0)
        data = copy.deepcopy(EXAMPLES['TokenMeasurement'])
        data.update(measurement_kind='ESTIMATE', input_tokens=1)
        with self.assertRaisesRegex(ValueError, 'estimate mislabeled native'): validate_record(data)
        data.update(measurement_kind='NATIVE_OBSERVATION',input_tokens=1,cached_input_tokens=2,cache_is_input_subset=True)
        with self.assertRaisesRegex(ValueError, 'subset exceeds total'): validate_record(data)
        data = copy.deepcopy(EXAMPLES['TokenMeasurement']);data.update(measurement_kind='NATIVE_OBSERVATION',cost_micros=1)
        with self.assertRaisesRegex(ValueError, 'price provenance'): validate_record(data)

    def test_imported_request_never_declares_grant(self):
        data = copy.deepcopy(EXAMPLES['Permission']); data.update(record_class='REQUEST',decision='ALLOW_OBSERVED')
        with self.assertRaisesRegex(ValueError, 'request cannot declare grant'): validate_record(data)

    def test_permission_action_vocabulary(self):
        policy=json.loads((ROOT/'action-policy.json').read_text())
        allowed=[r['action_id'] for r in policy['actions']]
        schema=registry()['urn:arexon:contracts:1.0']['$defs']
        self.assertEqual(schema['Permission']['properties']['action']['enum'], allowed)
        for kind in ('Skill','Agent','Extension'):
            self.assertEqual(schema[kind]['properties']['requested_actions']['items']['enum'], allowed)
        for action in allowed:
            data=copy.deepcopy(EXAMPLES['Permission']);data['action']=action
            validate_record(data)  # Shape only; no action grants or execution.
        for legacy in ('execute.worker','publish.remote','artifact.write_owned','network.connect','secret.use','extension.activate','unknown.action'):
            data=copy.deepcopy(EXAMPLES['Permission']);data['action']=legacy
            with self.assertRaisesRegex(ValueError,'enum'): validate_record(data)
        table_ids=[line.split('|')[1].strip() for line in (ROOT/'security-specification.md').read_text().splitlines() if line.startswith('| ') and not line.startswith(('| Action','| ---'))]
        self.assertEqual(table_ids, allowed)

    def test_git_provenance_binding(self):
        from spec_oracle import check_git_observation
        raw=(ROOT/'fixtures/source.txt').read_bytes()
        entry={'repository_id':'public:original-fixture','object_format':'sha1','commit_oid':'a'*40,'tree_oid':'b'*40,'path':'docs/original.txt','blob_oid':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()}
        data=copy.deepcopy(EXAMPLES['Source']);data.update(source_kind='GIT_BLOB',git_provenance=entry,repository_revision=entry['commit_oid'],observation_scope='IMMUTABLE_GIT_OBJECT')
        check_git_observation(data,raw,entry)
        for field,value in [('git_provenance',None),('locator',''),('repository_revision',None)]:
            bad=copy.deepcopy(data);bad[field]=value
            with self.assertRaises(ValueError):validate_record(bad)
        for field in ('repository_id','commit_oid','tree_oid','path','blob_oid'):
            bad=copy.deepcopy(data);bad['git_provenance'][field]='c'*40 if field.endswith('oid') else 'other'
            with self.assertRaises(ValueError):check_git_observation(bad,raw,entry)
        with self.assertRaises(ValueError):check_git_observation(data,raw+b'changed',entry)
        wide=copy.deepcopy(entry);wide.update(object_format='sha256',commit_oid='a'*64,tree_oid='b'*64,blob_oid=hashlib.sha256(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
        data.update(git_provenance=wide,repository_revision=wide['commit_oid'])
        check_git_observation(data,raw,wide)
        bad=copy.deepcopy(data);bad['git_provenance']['tree_oid']='b'*40
        with self.assertRaisesRegex(ValueError,'object format'):validate_record(bad)

    def test_closed_manifest_and_raw_byte_coverage(self):
        from spec_oracle import validate_manifest
        raw=(ROOT/'fixtures/source.txt').read_bytes();manifest=json.loads((ROOT/'fixtures/reader-manifest.json').read_text())
        validate_manifest(manifest,raw,EXAMPLES['Source'])
        for key,value in [('ordinal',1),('offset',1),('byte_length',1),('chunk_digest',HASH)]:
            bad=copy.deepcopy(manifest);bad['pages'][0][key]=value
            with self.assertRaises(ValueError):validate_manifest(bad,raw,EXAMPLES['Source'])
        for bad in [dict(manifest,source_byte_length=0),dict(manifest,source_revision=2),dict(manifest,pages=[]),dict(manifest,unknown=True)]:
            with self.assertRaises(ValueError):validate_manifest(bad,raw,EXAMPLES['Source'])
        # A two-byte UTF8 code point cannot be split into individually invalid pages.
        raw='é'.encode();bad=copy.deepcopy(manifest);bad.update(source_byte_length=2,source_digest='sha256:'+hashlib.sha256(raw).hexdigest())
        bad['pages']=[{'ordinal':n,'offset':n,'byte_length':1,'chunk_digest':'sha256:'+hashlib.sha256(raw[n:n+1]).hexdigest()} for n in range(2)]
        expected=copy.deepcopy(EXAMPLES['Source']);expected.update(byte_length=2,digest=bad['source_digest'])
        with self.assertRaises(UnicodeError):validate_manifest(bad,raw,expected)

    def test_acceptance_sidecar_closed_operands(self):
        from spec_oracle import validate_acceptance
        plan=json.loads((ROOT/'fixtures/acceptance-plan.json').read_text());task=EXAMPLES['Task'];subjects={EXAMPLES['Source']['record_id']:EXAMPLES['Source']}
        validate_acceptance(plan,task,subjects)
        for key,value in [('kind','RUN_SHELL'),('subject_revision',99),('expected_digest',None),('literal','not allowed')]:
            bad=copy.deepcopy(plan);bad['checks'][0][key]=value
            with self.assertRaises(ValueError):validate_acceptance(bad,task,subjects)
        bad=copy.deepcopy(plan);bad['checks']+=bad['checks']
        with self.assertRaises(ValueError):validate_acceptance(bad,task,subjects)
        with self.assertRaises(ValueError):validate_acceptance(plan,task,{})

    def test_lifecycle_preserves_acceptance_baseline(self):
        from spec_oracle import validate_acceptance
        plan=json.loads((ROOT/'fixtures/acceptance-plan.json').read_text());baseline=EXAMPLES['Task'];subjects={EXAMPLES['Source']['record_id']:EXAMPLES['Source']}
        task=copy.deepcopy(baseline)
        for rev,state in [(2,'CLAIMED'),(3,'OBSERVED'),(4,'VERIFIED')]:
            task.update(revision=rev,state=state)
            validate_record(task);validate_acceptance(plan,task,subjects,baseline)
        # These are data-shape/history checks, not authorization to mint VERIFIED.
        changed=copy.deepcopy(task);changed['title']='different requirements'
        with self.assertRaisesRegex(ValueError,'acceptance semantics'):validate_acceptance(plan,changed,subjects,baseline)
        changed=copy.deepcopy(subjects);changed[EXAMPLES['Source']['record_id']]['revision']=2
        with self.assertRaisesRegex(ValueError,'source set'):validate_acceptance(plan,task,changed,baseline)
        changed=copy.deepcopy(task);changed['acceptance_ids']=['different-check']
        with self.assertRaisesRegex(ValueError,'acceptance semantics'):validate_acceptance(plan,changed,subjects,baseline)
        with self.assertRaisesRegex(ValueError,'acceptance baseline'):validate_acceptance(plan,task,subjects)

    def test_self_review_rejected(self):
        data = copy.deepcopy(EXAMPLES['VerificationResult'])
        data['author'] = data['reviewer']; data['independence']='ROLE_DISTINCT_OPERATOR_ATTESTED'
        with self.assertRaisesRegex(ValueError, 'self review'): validate_record(data)

    def test_resource_escape_rejected(self):
        data = copy.deepcopy(EXAMPLES['Extension'])
        resource = {'path':'../escape','digest':HASH,'byte_length':1,'kind':'GUIDANCE'}
        # Derive only actual shape from the normative schema; never invoke resources.
        if data['resources']: resource = copy.deepcopy(data['resources'][0]);resource['path']='../escape'
        data['resources']=[resource]
        with self.assertRaisesRegex(ValueError, 'resource path'): validate_record(data)

    def test_envelope_digest_and_exit(self):
        self.mutated('OperationEnvelope','exit_code',7)
        self.mutated('OperationEnvelope','data_digest',HASH)
        data = copy.deepcopy(EXAMPLES['OperationEnvelope']);child=copy.deepcopy(EXAMPLES['Project']);child['revision']=True
        data['records']=[child];data['data_digest']=None
        with self.assertRaises(ValueError): validate_record(data)

    def test_workflow_cycle(self):
        data=copy.deepcopy(EXAMPLES['Workflow'])
        if data['steps']:
            data['steps'][0]['depends_on']=[data['steps'][0]['step_id']]
            with self.assertRaises(ValueError): validate_record(data)
        else:
            # Schema and algorithm independently reject absent references/cycles.
            from spec_oracle import domain_check
            data['steps']=[{'step_id':'s','depends_on':['s']}]
            with self.assertRaises(ValueError): domain_check(data)


class SqlExperiments(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='arexon-spec-fixture-')
        self.addCleanup(self.temp.cleanup)
        self.db = self.connect(Path(self.temp.name)/'original.sqlite3')
        self.addCleanup(self.db.close)
        self.db.executescript('BEGIN IMMEDIATE;\n'+DDL)
        self.db.execute('PRAGMA application_id=0x4152584e')
        self.db.execute('PRAGMA user_version=1')
        self.db.execute('INSERT INTO schema_migrations VALUES(1,0,?,?)',(HASH,'2026-12-13T00:00:00.000000Z'))
        self.db.execute('COMMIT')
        self.db.execute('INSERT INTO projects VALUES(?,1,?,?,0,1)',(PROJECT,'synthetic-instance',HASH))

    def connect(self, path):
        db=sqlite3.connect(path,autocommit=True,timeout=0.1)
        self.assertEqual(db.execute('PRAGMA journal_mode=DELETE').fetchone()[0],'delete')
        db.execute('PRAGMA synchronous=FULL');db.execute('PRAGMA foreign_keys=ON');db.execute('PRAGMA trusted_schema=OFF')
        self.assertEqual(db.execute('PRAGMA foreign_keys').fetchone()[0],1)
        self.assertEqual(db.execute('PRAGMA trusted_schema').fetchone()[0],0)
        return db

    def insert(self, record):
        validate_record(record)
        self.db.execute('INSERT INTO records VALUES(?,?,?,?,?,?,?)',
                        (record['project_id'],record['record_id'],record['record_type'],record['schema_version'],record['revision'],canonical(record).decode(),identity(record)))

    def test_tables_semantic_body_and_edges(self):
        self.assertEqual(self.db.execute("SELECT count(*) FROM sqlite_schema WHERE type='table'").fetchone()[0],9)
        self.insert(EXAMPLES['Project']);self.insert(EXAMPLES['Source'])
        self.db.execute('INSERT INTO record_edges VALUES(?,?,?,?,?,?)',(PROJECT,EXAMPLES['Project']['record_id'],1,EXAMPLES['Source']['record_id'],1,'REQUIRES'))
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(),[])
        self.assertEqual(self.db.execute('PRAGMA integrity_check').fetchone()[0],'ok')

    def test_empty_store_intake_and_historical_versions(self):
        from spec_oracle import validate_acceptance,validate_manifest
        self.assertEqual(self.db.execute('SELECT count(*) FROM records').fetchone()[0],0)
        raw=(ROOT/'fixtures/source.txt').read_bytes();source=copy.deepcopy(EXAMPLES['Source'])
        self.assertEqual(source['digest'],'sha256:'+hashlib.sha256(raw).hexdigest())
        self.insert(EXAMPLES['Project']);self.insert(source)
        task=copy.deepcopy(EXAMPLES['Task']);self.insert(task)
        self.db.execute('INSERT INTO record_edges VALUES(?,?,?,?,?,?)',(PROJECT,task['record_id'],1,source['record_id'],1,'REQUIRES'))
        plan=json.loads((ROOT/'fixtures/acceptance-plan.json').read_text())
        validate_acceptance(plan,task,{source['record_id']:source})
        validate_manifest(json.loads((ROOT/'fixtures/reader-manifest.json').read_text()),raw,source)
        newer=copy.deepcopy(source);newer.update(revision=2,locator='project://fixture/changed.txt')
        self.insert(newer)
        self.assertEqual(self.db.execute('SELECT revision FROM record_heads WHERE record_id=?',(source['record_id'],)).fetchone()[0],2)
        old=self.db.execute('SELECT r.body_json FROM record_edges e JOIN records r ON r.project_id=e.project_id AND r.record_id=e.to_id AND r.revision=e.to_revision WHERE e.from_id=?',(task['record_id'],)).fetchone()[0]
        self.assertEqual(json.loads(old)['locator'],source['locator'])
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute('INSERT INTO record_edges VALUES(?,?,?,?,?,?)',(PROJECT,task['record_id'],1,source['record_id'],99,'OBSERVES'))
        # Contract walk only, not a released CLI or authenticated runtime admission.

    def test_foreign_project_and_missing_edges(self):
        self.insert(EXAMPLES['Project'])
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute('INSERT INTO record_edges VALUES(?,?,?,?,?,?)',(PROJECT,EXAMPLES['Project']['record_id'],1,'missing',1,'REQUIRES'))
        data=copy.deepcopy(EXAMPLES['Source']);data['project_id']='prj-'+'f'*32
        with self.assertRaises(sqlite3.IntegrityError): self.insert(data)

    def test_sql_header_and_digest_constraints(self):
        rec=EXAMPLES['Source']
        for body,digest in ((canonical(rec).decode(),'invalid'),('{}',HASH)):
            with self.subTest(body=body[:20]):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.db.execute('INSERT INTO records VALUES(?,?,?,?,?,?,?)',(PROJECT,rec['record_id'],'Source','1.0',1,body,digest))

    def test_strict_sql_coercion_not_json_validation(self):
        self.db.execute('CREATE TABLE coercion_fixture(value INTEGER) STRICT')
        self.db.execute('INSERT INTO coercion_fixture VALUES(?)',('1',))
        self.assertEqual(self.db.execute('SELECT value FROM coercion_fixture').fetchone()[0],1)
        data=copy.deepcopy(EXAMPLES['Project']);data['revision']='1'
        with self.assertRaises(ValueError): validate_record(data)

    def test_migration_transaction_rolls_back(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            self.db.execute('CREATE TABLE rollback_fixture(value INTEGER) STRICT')
            self.db.execute('INSERT INTO schema_migrations VALUES(1,0,?,?)',(HASH,'fixture'))
        except sqlite3.IntegrityError:
            self.db.execute('ROLLBACK')
        self.assertEqual(self.db.execute("SELECT name FROM sqlite_schema WHERE name='rollback_fixture'").fetchall(),[])
        self.assertEqual(self.db.execute('SELECT count(*) FROM schema_migrations').fetchone()[0],1)

    def test_generation_compare_and_swap(self):
        sql='UPDATE projects SET generation=generation+1 WHERE project_id=? AND generation=? AND fence=?'
        self.assertEqual(self.db.execute(sql,(PROJECT,0,1)).rowcount,1)
        self.assertEqual(self.db.execute(sql,(PROJECT,0,1)).rowcount,0)
        self.assertEqual(self.db.execute(sql,(PROJECT,1,2)).rowcount,0)

    def test_append_revision_compare_and_swap(self):
        query=(ROOT/'sql/append-record.sql').read_text();rec=copy.deepcopy(EXAMPLES['Source'])
        params={k:rec[k] for k in ('project_id','record_id','record_type','schema_version','revision')}
        params.update(body_json=canonical(rec).decode(),body_digest=identity(rec),expected_revision=0,expected_generation=0,expected_fence=1)
        self.db.execute('BEGIN IMMEDIATE')
        self.assertEqual(self.db.execute(query,params).rowcount,1)
        self.assertEqual(self.db.execute(query,params).rowcount,0)
        self.assertEqual(self.db.execute('UPDATE projects SET generation=generation+1 WHERE project_id=? AND generation=0 AND fence=1',(PROJECT,)).rowcount,1)
        self.db.execute('COMMIT')
        rec['revision']=2;params.update(revision=2,body_json=canonical(rec).decode(),body_digest=identity(rec),expected_revision=1)
        self.assertEqual(self.db.execute(query,params).rowcount,0) # stale project generation
        params.update(expected_generation=1,expected_fence=2)
        self.assertEqual(self.db.execute(query,params).rowcount,0) # stale writer fence
        params['expected_fence']=1
        self.assertEqual(self.db.execute(query,params).rowcount,1)
        self.assertEqual(self.db.execute('SELECT count(*) FROM records WHERE record_id=?',(rec['record_id'],)).fetchone()[0],2)

    def test_idempotency_scope_unique(self):
        sql='INSERT INTO operations VALUES(?,?,?,?,?,?,?,NULL,NULL)'
        self.db.execute(sql,(PROJECT,'op1','same-key',HASH,0,1,'INTENT'))
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(sql,(PROJECT,'op2','same-key','sha256:'+'b'*64,0,1,'INTENT'))
        # A future service must compare scope and return prior/conflict; SQL uniqueness alone is not reconciliation.

    def test_epoch_does_not_restore_live_authority(self):
        self.insert(EXAMPLES['Project'])
        self.db.execute('INSERT INTO eligibility VALUES(?,?,?,?,?,?)',(PROJECT,PROJECT,1,'old-epoch',HASH,'CURRENT'))
        self.assertEqual(self.db.execute("SELECT count(*) FROM eligibility WHERE status='CURRENT' AND checked_epoch=?",('new-epoch',)).fetchone()[0],0)

    def test_new_backup_with_owned_artifacts(self):
        self.insert(EXAMPLES['Project'])
        raw=b'original public synthetic artifact'; obj=Path(self.temp.name)/'object';obj.write_bytes(raw)
        object_hash=hashlib.sha256(raw).hexdigest()
        target=Path(self.temp.name)/'backup.sqlite3'
        self.assertFalse(target.exists())
        with closing(sqlite3.connect(target,autocommit=True)) as destination:
            # Fixture has no concurrent writer/GC. Product must establish maintenance exclusion.
            self.db.backup(destination)
            self.assertEqual(destination.execute('PRAGMA integrity_check').fetchone()[0],'ok')
            self.assertEqual(destination.execute('PRAGMA foreign_key_check').fetchall(),[])
            for (body,dig) in destination.execute('SELECT body_json,body_digest FROM records'):
                rec=strict_json(body.encode());validate_record(rec);self.assertEqual(identity(rec),dig)
        copied=Path(self.temp.name)/'backup-object';copied.write_bytes(obj.read_bytes())
        self.assertEqual(hashlib.sha256(copied.read_bytes()).hexdigest(),object_hash)
        self.assertEqual(self.db.execute('PRAGMA user_version').fetchone()[0],1)


if __name__ == '__main__':
    unittest.main()
