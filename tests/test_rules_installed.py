"""Actual intelligent-rules C09/FILE/CLI checks. No simulated AI or token claims.

Direct retained Python -I -S -B, explicit AREXON_BASELINE_APP. No SKIP fallback.
Owned temporary fixtures only. The original654 suite/log is a separate baseline.
"""
from collections import Counter
import hashlib
import importlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COUNTS=dict(SKILL=360,AGENT=90,COMMAND=120,RULE=150,PROCEDURE=40,TEMPLATE=40,WORKFLOW=40)

def digest(raw):return 'sha256:'+hashlib.sha256(raw).hexdigest()


class RulesInstalledTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (sys.flags.isolated and sys.flags.no_site) or sys.flags.optimize:raise RuntimeError('Actual C09 retained -I -S -B required')
        cls.app=Path(os.environ['AREXON_BASELINE_APP']).resolve()
        spec=importlib.util.spec_from_file_location('rules_installed_daily',ROOT/'tools/daily.py');cls.daily=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.daily);cls.daily.admit(cls.app)

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='arexon-rules-',dir='/private/tmp');self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve()/'project';self.root.mkdir(mode=0o700)
        (self.root/'guide.md').write_bytes(b'Original explicit user guidance must be retained.\n')
        (self.root/'pyproject.toml').write_text('[project]\nname="owned-rule-fixture"\n')

    def call(self,args,exit_code=0):
        result=subprocess.run([sys.executable,'-I','-S','-B',str(ROOT/'tools/daily.py'),'--app',str(self.app),'--project-root',str(self.root),*args],capture_output=True,timeout=60)
        self.assertEqual(result.returncode,exit_code,result.stderr.decode()+result.stdout.decode())
        return json.loads(result.stdout)

    def context(self,job):
        context=json.loads((job/'context.json').read_bytes());request=json.loads((job/'request.json').read_bytes());sources={r['record_id']:r for r in request['packet']['catalog']['sources']};observed={};pages={}
        for frame in context['frames']:
            key=frame['source_id'];source=sources[key];body=observed.setdefault(key,bytearray());chunk=frame['text'].encode();source_pages=pages.setdefault(key,[])
            self.assertEqual(frame['ordinal'],len(source_pages));self.assertEqual(frame['offset'],len(body));self.assertEqual(frame['byte_length'],len(chunk));self.assertEqual(frame['chunk_digest'],digest(chunk));self.assertEqual(frame['source_digest'],source['digest']);self.assertEqual(frame['source_revision'],source['revision'])
            source_pages.append({field:frame[field] for field in ('ordinal','offset','byte_length','chunk_digest')});body.extend(chunk)
        self.assertEqual(set(observed),set(sources))
        for key,body in observed.items():
            source=sources[key];self.assertEqual(digest(body),source['digest']);self.assertEqual(bytes(body),(self.root/source['locator']).read_bytes())
            self.assertEqual(len(body),source['byte_length'])
            sidecar=dict(format_version='1.0',source_id=key,source_revision=source['revision'],source_digest=digest(body),source_byte_length=len(body),page_bytes=16384,pages=pages[key])
            pin=digest(json.dumps(sidecar,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
            self.assertEqual({frame['plan_digest'] for frame in context['frames'] if frame['source_id']==key},{pin})
        self.assertIn('guide.md',{s['locator'] for s in sources.values()})
        names={row['name'] for row in request['packet']['catalog']['skills']}|{row['name'] for row in request['packet']['catalog']['agents']}
        self.assertTrue(set(context['rules']['mandatory_ids'])<=names)
        self.assertIsNone(context['rules']['actual_token_usage']);self.assertEqual(context['performance']['tokens']['status'],'UNAVAILABLE')
        self.assertNotIn('selected_entries',context['rules']);self.assertNotIn('entries',context['rules'])
        return context,sources

    def test_installed_module_origin_and_all_840_lossless_bodies(self):
        for name in ('arexon.library.rule_management','arexon.library.packed','arexon.workflows.operations'):
            self.assertTrue(Path(importlib.import_module(name).__file__).resolve().is_relative_to(self.app))
        library=self.daily.specialist_library(self.app);result=library.verify_all()
        self.assertEqual(result['entries'],840);self.assertEqual(library.statistics()['available_by_kind'],COUNTS)
        self.assertEqual(result['instructions_delivered'],'NOT_RUN');self.assertEqual(result['outcome_effectiveness'],'NOT_QUALIFIED')
        source=json.loads((ROOT/'src/arexon/library/source-manifest.json').read_bytes());self.assertEqual(len(source['entries']),840)
        canonical={row['id']:row for row in source['entries']};observed={}
        manifest=json.loads((self.app/'arexon/library/catalog-v2.json').read_bytes())
        for path,pin in manifest['assets'].items():
            raw=(self.app/'arexon/library'/path).read_bytes();self.assertEqual(digest(raw),pin['digest'])
            for row in json.loads(raw)['entries']:
                self.assertNotIn(row['id'],observed);body=row['text'].encode();expected=canonical[row['id']]
                self.assertEqual(body,(ROOT/'src/arexon/library'/expected['path']).read_bytes());self.assertEqual(digest(body),expected['digest']);observed[row['id']]=body
        self.assertEqual(set(observed),set(canonical));self.assertEqual(Counter(row['kind'] for row in canonical.values()),COUNTS)

    def test_automatic_rules_and_explicit_instruction_reach_exact_prepared_frames(self):
        before=set(self.root.iterdir());plan=self.call(['rules','Fix the SQL filter','--source','queries.sql'])
        self.assertEqual(set(self.root.iterdir()),before);self.assertIn('rule-sql-parameter-data-boundary',plan['mandatory_ids'])
        self.assertLess(len(plan['selected_ids']),40)
        job=self.root.parent/'job';self.call(['prepare','Fix the SQL filter','--instruction','guide.md','--source','queries.sql','--guidance-license','MIT','--output',str(job)])
        context,sources=self.context(job)
        self.assertIn('rule-sql-parameter-data-boundary',context['rules']['mandatory_ids'])
        self.assertIn('guidance/rules/rule-sql-parameter-data-boundary.md',{r['locator'] for r in sources.values()})
        self.assertEqual(context['native_resources']['available_by_kind'],COUNTS)
        self.assertEqual(context['native_resources']['agents_launched'],0)

    def test_custom_conflict_is_nonzero_before_guidance_or_job_writes(self):
        (self.root/'guidance').mkdir();(self.root/'guidance/custom.md').write_text('Own contradictory instruction.')
        rule=dict(id='rule-custom',path='guidance/custom.md',description='Own conflict.',level='MANDATORY',priority=1000,languages=[],technologies=[],intents=[],requires=[],conflicts=['rule-permission-not-inferred'])
        (self.root/'guidance/custom.json').write_text(json.dumps(dict(format_version='1.0',source='PROJECT',license_expression='MIT',rules=[rule])))
        before={str(p.relative_to(self.root)):p.read_bytes() for p in self.root.rglob('*') if p.is_file()};job=self.root.parent/'conflict-job'
        from arexon.library.rule_management import RuleSelectionError
        with self.assertRaises(RuleSelectionError) as caught:self.daily.rule_selection(self.app,self.root,'Fix Python',custom=['guidance/custom.json'],explicit_paths=['guide.md'])
        self.assertEqual(caught.exception.diagnostics['status'],'CONFLICT');self.assertIn(['rule-custom','rule-permission-not-inferred'],caught.exception.diagnostics['pairs'])
        failure=self.call(['prepare','Fix Python','--instruction','guide.md','--guidance-license','MIT','--custom-rules','guidance/custom.json','--output',str(job)],1)
        self.assertEqual(failure['rule_diagnostics']['status'],'CONFLICT');self.assertIn(['rule-custom','rule-permission-not-inferred'],failure['rule_diagnostics']['pairs'])
        self.assertFalse(job.exists());self.assertEqual(before,{str(p.relative_to(self.root)):p.read_bytes() for p in self.root.rglob('*') if p.is_file()})
        self.assertFalse((self.root/'.arexon-operations').exists())

    def test_existing_mandatory_custom_dependency_is_preserved_in_actual_context(self):
        self.call(['init']);manifest_path=self.root/'guidance/catalog.json';value=json.loads(manifest_path.read_bytes())
        for key,text,requires in [('guide-leaf','A separately required leaf.',[]),('rule-own','Own parent guidance.',['guide-leaf'])]:
            path='guidance/'+key+'.md';(self.root/path).write_text(text)
            value['entries'].append(dict(id=key,kind='SKILL',path=path,description='Own guidance.',requires=requires,mandatory=key=='rule-own'))
        manifest_path.write_text(json.dumps(value))
        rule=dict(id='rule-own',path='guidance/rule-own.md',description='Own rule.',level='MANDATORY',priority=999,languages=[],technologies=[],intents=[],requires=[],conflicts=[])
        (self.root/'guidance/own.json').write_text(json.dumps(dict(format_version='1.0',source='USER',license_expression='MIT',rules=[rule])))
        job=self.root.parent/'custom-job';self.call(['prepare','Update Python code','--instruction','guide.md','--guidance-license','MIT','--custom-rules','guidance/own.json','--output',str(job)])
        context,sources=self.context(job);paths={row['locator'] for row in sources.values()}
        self.assertTrue({'guidance/rule-own.md','guidance/guide-leaf.md'}<=paths)
        self.assertIn('rule-own',context['rules']['mandatory_ids'])

    def test_installed_cache_rechecks_actual_file_bytes(self):
        from arexon.extensions.catalog import GuidanceCatalog
        from arexon.library.rule_management import RuleManager,RuleSelectionError
        path='guide.md';raw=(self.root/path).read_bytes()
        row=dict(id='rule-owned',kind='SKILL',path=path,description='Own invariant.',digest=digest(raw),requires=[],mandatory=False)
        policy=dict(format_version='1.0',rules=[dict(id='rule-owned',level='MANDATORY',priority=10,languages=[],technologies=[],intents=[],requires=[],conflicts=[],source='PROJECT')])
        manager=RuleManager(GuidanceCatalog([row],project='owned-installed'),policy,lambda path:self.daily.read_project_bytes(self.root,path,16384))
        manager.select('Work');self.assertEqual(manager.select('Work')['cache'],'HIT')
        (self.root/path).write_bytes(b'Edited actual fixture source.')
        with self.assertRaises(RuleSelectionError):manager.select('Work')
        self.assertEqual(manager.statistics()['rejected_operations'],1)


if __name__=='__main__':unittest.main(verbosity=2)
