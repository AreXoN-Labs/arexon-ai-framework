"""SOURCE adapter rule composition with real owned FILE reads/writes; no AI claims."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from arexon.extensions.catalog import task_digest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('rule_daily',ROOT/'tools/daily.py');daily=importlib.util.module_from_spec(spec);spec.loader.exec_module(daily)
spec=importlib.util.spec_from_file_location('rule_packer',ROOT/'tools/pack_library.py');packer=importlib.util.module_from_spec(spec);spec.loader.exec_module(packer)


class RuleDailyTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name).resolve();self.root=self.base/'project';self.root.mkdir();self.app=self.base/'app';library=self.app/'arexon/library';library.mkdir(parents=True)
        entries=[];bodies={};policies=[]
        for name,language in (('global',None),('python','python')):
            key='rule-'+name;description='Own '+name+' fixture rule.';path='rules/'+key+'/RULE.md'
            raw=('---\nname: '+key+'\ndescription: "'+description+'"\nlicense: MIT\n---\n\n'+description+'\n').encode();bodies[path]=raw
            entries.append(dict(id=key,kind='RULE',domain='engineering/rules',description=description,requires=[],activation=['Fixture applicable task.'],acceptance=['Retain declared invariant.'],license_expression='MIT',authors=['AreXoN Labs'],origin='ORIGINAL',design_references=[],path=path,digest='sha256:'+hashlib.sha256(raw).hexdigest()))
            policies.append(dict(id=key,level='MANDATORY',priority=100,languages=[language] if language else [],technologies=[],intents=[],requires=[],conflicts=[],source='BUNDLED'))
        assets,_=packer.assemble(entries,bodies.__getitem__)
        for path,raw in assets.items():
            target=library/path;target.parent.mkdir(exist_ok=True,parents=True);target.write_bytes(raw)
        (library/'rule-policy.json').write_text(json.dumps(dict(format_version='1.0',rules=policies)))
        (library/'project-quality.md').write_bytes(b'Preserve current project rules and permissions.\n')

    def test_select_detects_project_manifest_without_changing_project(self):
        (self.root/'pyproject.toml').write_text('[project]\nname="owned-fixture"\n')
        before=set(self.root.iterdir());result=daily.rule_selection(self.app,self.root,'Fix the function')
        self.assertEqual(result['mandatory_ids'],['arexon-scope','rule-global','rule-python']);self.assertEqual(set(self.root.iterdir()),before)
        self.assertIsNone(result['actual_token_usage']);self.assertEqual(result['instructions_delivered'],'NOT_RUN')

    def test_empty_model_choice_is_augmented_and_original_project_mandatory_survives(self):
        daily.init_guidance(self.app,self.root);catalog=daily.project_catalog(self.root)
        original=catalog.select(dict(catalog_digest=catalog.digest,task_digest=task_digest('Fix Python code'),skills=[],agents=[],confidence='HIGH',reason='No optional guidance chosen.'),task='Fix Python code')
        selection,paths,rules=daily.apply_task_rules(self.app,self.root,'Fix Python code',original,original['paths'])
        self.assertEqual(set(selection['skill_ids']),{'arexon-scope','rule-global','rule-python'})
        self.assertTrue(all(row['mandatory'] for row in selection['entries']))
        for row in selection['entries']:self.assertEqual('sha256:'+hashlib.sha256((self.root/row['path']).read_bytes()).hexdigest(),row['digest'])

    def test_custom_user_and_project_rules_are_inert_and_preserve_scope(self):
        daily.init_guidance(self.app,self.root)
        custom=[]
        for source in ('USER','PROJECT'):
            key='rule-'+source.lower();body='guidance/'+key+'.md';(self.root/body).write_text('Own '+source+' required invariant.\n')
            policy=dict(id=key,path=body,description='Own required rule.',level='MANDATORY',priority=999,languages=[],technologies=[],intents=[],requires=['rule-global'],conflicts=[])
            path='guidance/'+source.lower()+'.json';(self.root/path).write_text(json.dumps(dict(format_version='1.0',source=source,license_expression='MIT',rules=[policy])));custom.append(path)
        result=daily.rule_selection(self.app,self.root,'Update Python code',custom=custom)
        self.assertEqual(set(result['mandatory_ids']),{'arexon-scope','rule-global','rule-python','rule-user','rule-project'})
        self.assertEqual(len(result['entries']),5)
        self.assertFalse((self.root/'guidance/rules').exists())
        catalog=daily.project_catalog(self.root);choice=catalog.select(dict(catalog_digest=catalog.digest,task_digest=task_digest('Update Python code'),skills=[],agents=[],confidence='HIGH',reason='Custom task rules supplied separately.'),task='Update Python code')
        selection,_,_=daily.apply_task_rules(self.app,self.root,'Update Python code',choice,choice['paths'],rule_custom=custom)
        self.assertTrue({'rule-user','rule-project'}<=set(selection['skill_ids']))

    def test_conflict_or_linked_manifest_fails_before_rule_import(self):
        daily.init_guidance(self.app,self.root);path=self.root/'guidance/rule-custom.md';path.write_text('Conflicting custom rule.')
        definition=dict(id='rule-custom',path='guidance/rule-custom.md',description='Conflicting.',level='MANDATORY',priority=1000,languages=[],technologies=[],intents=[],requires=[],conflicts=['rule-global'])
        manifest='guidance/custom.json';(self.root/manifest).write_text(json.dumps(dict(format_version='1.0',license_expression='MIT',source='PROJECT',rules=[definition])))
        before=(self.root/'guidance/catalog.json').read_bytes()
        with self.assertRaises(ValueError):daily.apply_task_rules(self.app,self.root,'Update Python',None,['guide.md'],rule_custom=[manifest])
        self.assertEqual((self.root/'guidance/catalog.json').read_bytes(),before);self.assertFalse((self.root/'guidance/rules').exists())
        outside=self.base/'outside.toml';outside.write_text('[project]\nname="outside"\n');(self.root/'pyproject.toml').symlink_to(outside)
        with self.assertRaises(ValueError):daily.rule_selection(self.app,self.root,'Work')

    def test_old_profile_reports_unavailable_without_module_fallback(self):
        (self.app/'arexon/library/rule-policy.json').unlink()
        with self.assertRaisesRegex(ValueError,'not shipped'):daily.rule_selection(self.app,self.root,'Work')



    def test_existing_project_mandatory_conflict_is_checked_before_effects(self):
        daily.init_guidance(self.app,self.root);daily.import_specialists(self.app,self.root,['rule-python'])
        path=self.root/'guidance/catalog.json';value=json.loads(path.read_bytes());next(row for row in value['entries'] if row['id']=='rule-python')['mandatory']=True;path.write_text(json.dumps(value))
        policy_path=self.app/'arexon/library/rule-policy.json';policy=json.loads(policy_path.read_bytes());policy['rules'][1]['level']='OPTIONAL';policy['rules'][0]['conflicts']=['rule-python'];policy_path.write_text(json.dumps(policy))
        before=path.read_bytes()
        with self.assertRaises(ValueError):daily.apply_task_rules(self.app,self.root,'Update CSS',None,['guidance/arexon-scope.md'])
        self.assertEqual(path.read_bytes(),before);self.assertFalse((self.root/'guidance/rules/rule-global.md').exists())

    def test_explicit_instruction_mode_retains_every_existing_project_mandatory(self):
        daily.init_guidance(self.app,self.root);daily.import_specialists(self.app,self.root,['rule-python'])
        path=self.root/'guidance/catalog.json';value=json.loads(path.read_bytes());next(row for row in value['entries'] if row['id']=='rule-python')['mandatory']=True;path.write_text(json.dumps(value))
        policy_path=self.app/'arexon/library/rule-policy.json';policy=json.loads(policy_path.read_bytes());policy['rules'][1]['level']='OPTIONAL';policy_path.write_text(json.dumps(policy))
        selection,_,_=daily.apply_task_rules(self.app,self.root,'Update CSS',None,['guidance/arexon-scope.md'])
        self.assertIn('rule-python',selection['skill_ids']);self.assertTrue(next(r for r in selection['entries'] if r['id']=='rule-python')['mandatory'])

    def test_stale_host_choice_rejects_before_import(self):
        daily.init_guidance(self.app,self.root);catalog=daily.project_catalog(self.root)
        selection=catalog.select(dict(catalog_digest=catalog.digest,task_digest=task_digest('Fix Python'),skills=[],agents=[],confidence='HIGH',reason='Explicit host choice.'),task='Fix Python')
        (self.root/'guidance/arexon-scope.md').write_bytes(b'Owner changed current scope.');before=(self.root/'guidance/catalog.json').read_bytes()
        with self.assertRaises(ValueError):daily.apply_task_rules(self.app,self.root,'Fix Python',selection,selection['paths'])
        self.assertEqual((self.root/'guidance/catalog.json').read_bytes(),before);self.assertFalse((self.root/'guidance/rules').exists())

    def test_final_delivery_count_rejects_before_any_import(self):
        daily.init_guidance(self.app,self.root);definitions=[]
        for index in range(64):
            key='rule-custom-'+str(index);path='guidance/'+key+'.md';(self.root/path).write_text('Distinct required invariant '+str(index))
            definitions.append(dict(id=key,path=path,description='Own required rule.',level='MANDATORY',priority=100,languages=[],technologies=[],intents=[],requires=[],conflicts=[]))
        manifest='guidance/custom.json';(self.root/manifest).write_text(json.dumps(dict(format_version='1.0',license_expression='MIT',source='PROJECT',rules=definitions)))
        before=(self.root/'guidance/catalog.json').read_bytes()
        with self.assertRaises(ValueError):daily.apply_task_rules(self.app,self.root,'Fix Python',None,['guidance/arexon-scope.md'],rule_custom=[manifest])
        self.assertEqual((self.root/'guidance/catalog.json').read_bytes(),before);self.assertFalse((self.root/'guidance/rules').exists())


    def test_custom_redeclaration_cannot_remove_catalog_dependency(self):
        daily.init_guidance(self.app,self.root);path=self.root/'guidance/catalog.json';value=json.loads(path.read_bytes())
        for key,text,requires in [('guide-leaf','Required leaf guidance.',[]),('rule-own','Own required parent.',['guide-leaf'])]:
            target='guidance/'+key+'.md';(self.root/target).write_text(text)
            value['entries'].append(dict(id=key,kind='SKILL',path=target,description='Own guidance.',requires=requires,mandatory=key=='rule-own'))
        path.write_text(json.dumps(value))
        definition=dict(id='rule-own',path='guidance/rule-own.md',description='Own rule.',level='MANDATORY',priority=100,languages=[],technologies=[],intents=[],requires=[],conflicts=[])
        manifest='guidance/custom.json';(self.root/manifest).write_text(json.dumps(dict(format_version='1.0',license_expression='MIT',source='PROJECT',rules=[definition])))
        result=daily.rule_selection(self.app,self.root,'Update Python code',custom=[manifest])
        self.assertIn('guide-leaf',result['selected_ids']);self.assertIn('guide-leaf',next(r for r in result['selected_entries'] if r['id']=='rule-own')['requires'])

    def test_incomplete_bundled_policy_and_changed_imported_body_fail_without_write(self):
        daily.init_guidance(self.app,self.root);daily.import_specialists(self.app,self.root,['rule-python'])
        target=self.root/'guidance/rules/rule-python.md';target.write_bytes(b'Owner edits must be preserved.');before=target.read_bytes()
        with self.assertRaises(ValueError):daily.rule_selection(self.app,self.root,'Update Python code')
        self.assertEqual(target.read_bytes(),before)
        path=self.app/'arexon/library/rule-policy.json';value=json.loads(path.read_bytes());value['rules']=value['rules'][:1];path.write_text(json.dumps(value))
        with self.assertRaisesRegex(ValueError,'Every bundled rule'):daily.rule_selection(self.app,self.root,'Work')


    def test_prepare_does_not_promote_broad_recommendations_without_host_choice(self):
        path=self.app/'arexon/library/rule-policy.json';value=json.loads(path.read_bytes());value['rules'][1]['level']='RECOMMENDED';path.write_text(json.dumps(value))
        selection,_,_=daily.apply_task_rules(self.app,self.root,'Update Python code',None,[])
        self.assertIn('rule-global',selection['skill_ids']);self.assertNotIn('rule-python',selection['skill_ids'])
        catalog=daily.project_catalog(self.root);daily.import_specialists(self.app,self.root,['rule-python']);catalog=daily.project_catalog(self.root)
        choice=catalog.select(dict(catalog_digest=catalog.digest,task_digest=task_digest('Update Python code'),skills=['rule-python'],agents=[],confidence='HIGH',reason='The actual task requires this specific rule.'),task='Update Python code')
        selection,_,_=daily.apply_task_rules(self.app,self.root,'Update Python code',choice,choice['paths'])
        self.assertIn('rule-python',selection['skill_ids']);self.assertIn('rule-global',selection['skill_ids'])

if __name__=='__main__':unittest.main()
