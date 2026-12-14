"""Lightweight model-visible catalogs; host enforces roots, closure and freshness."""
import sys,json,tempfile,hashlib
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from arexon.extensions.catalog import GuidanceCatalog,task_digest
class CatalogTests(unittest.TestCase):
 def catalog(self):
  rows=[dict(id='code',kind='SKILL',path='guidance/code.md',description='Implement code',digest='sha256:'+'1'*64,requires=['checks'],mandatory=False),dict(id='checks',kind='SKILL',path='guidance/checks.md',description='Run tests',digest='sha256:'+'2'*64,requires=[],mandatory=False),dict(id='review',kind='AGENT',path='guidance/review.md',description='Independent review',digest='sha256:'+'3'*64,requires=['checks'],mandatory=False),dict(id='rules',kind='SKILL',path='guidance/rules.md',description='Required rules',digest='sha256:'+'4'*64,requires=[],mandatory=True)]
  return GuidanceCatalog(rows,project='project-a')
 def test_model_choice_keeps_mandatory_transitive_and_role_guidance(self):
  c=self.catalog();r=c.select(dict(catalog_digest=c.digest,task_digest=task_digest('Task'),skills=['code'],agents=['review'],confidence='HIGH',reason='Implementation and independent review'),task='Task')
  self.assertEqual(r['skill_ids'],['checks','code','rules']);self.assertEqual(r['agent_ids'],['review']);self.assertEqual(len(r['paths']),4)
 def test_unknown_stale_low_confidence_and_grant_fields_reject(self):
  c=self.catalog();base=dict(catalog_digest=c.digest,task_digest=task_digest('Task'),skills=['code'],agents=[],confidence='HIGH',reason='Code')
  for change in (dict(catalog_digest='sha256:'+'f'*64),dict(skills=['missing']),dict(confidence='LOW'),dict(permission='ALLOW')):
   with self.assertRaises(ValueError):c.select(dict(base,**change),task='Task')
 def test_decision_is_bound_to_exact_task(self):
  c=self.catalog();decision=dict(catalog_digest=c.digest,task_digest=task_digest('Task A'),skills=['code'],agents=[],confidence='HIGH',reason='Implement')
  with self.assertRaises(ValueError):c.select(decision,task='Task B')
 def test_cycles_and_escaping_or_aliased_paths_reject(self):
  c=self.catalog();rows=c.rows();rows[1]['requires']=['code']
  with self.assertRaises(ValueError):GuidanceCatalog(rows,project='a')
  for path in ('../secret','/absolute','guidance/link/../secret'):
   rows=c.rows();rows[0]['path']=path
   with self.assertRaises(ValueError):GuidanceCatalog(rows,project='a')
 def test_agent_contract_description_boundary(self):
  rows=self.catalog().rows();agent=next(r for r in rows if r['kind']=='AGENT');agent['description']='a'*256
  GuidanceCatalog(rows,project='a');agent['description']='a'*257
  with self.assertRaises(ValueError):GuidanceCatalog(rows,project='a')
 def test_pages_bind_exact_catalog_and_do_not_contain_bodies(self):
  c=self.catalog();first=c.page(limit=2);second=c.page(offset=2,limit=2,expected=c.digest)
  self.assertEqual(first['total'],4);self.assertEqual(len(first['entries'])+len(second['entries']),4)
  self.assertNotIn('text',json.dumps(first));self.assertEqual(c.digest,self.catalog().digest)
if __name__=='__main__':unittest.main()
