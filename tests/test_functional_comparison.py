"""Coverage arithmetic preserves unknowns and inherited native capabilities."""
import importlib.util,copy,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('comparison',ROOT/'tools/functional_comparison.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def item(score):return dict(score=score,bounds=dict(lower=score or 0,upper=100 if score is None else score),basis='Observed scope',evidence=['README.md'])
def row(a,b=None,c=None):return dict(native=item(a),ecc_added=item(b),arexon_added=item(c),target_arexon=item(None))
class FunctionalComparisonTests(unittest.TestCase):
 def test_unknown_is_not_a_zero_point(self):
  self.assertIsNone(m.combined(row(None),'A')['score']);self.assertIsNone(m.combined(row(0),'B')['score'])
 def test_native_inheritance_is_counted_once(self):
  self.assertEqual(m.combined(row(100,75,50),'B')['score'],100);self.assertEqual(m.combined(row(100,75,50),'C')['score'],100)
 def test_conditional_future_preserves_existing_addition_without_summing(self):
  r=row(25,75,50);self.assertEqual(m.combined(r,'Future C')['score'],50)
  r['target_arexon']=item(75);self.assertEqual(m.combined(r,'Future C')['score'],75)
 def test_zero_without_explicit_positive_absence_cannot_prove_exclusivity(self):
  r=row(0,0,50);r['name']='Bounded mechanism'
  self.assertFalse(any(m.proven_exclusives([r]).values()))
  for field in ('native','ecc_added'):r[field]['absence_established']=True
  self.assertEqual(m.proven_exclusives([r])['arexon_added'],['Bounded mechanism'])
  r['native']['score']=None;self.assertFalse(any(m.proven_exclusives([r]).values()))
 def test_artifact_inventory_and_plans_never_feed_functional_arithmetic(self):
  v=json.loads((ROOT/'docs/reports/functional-comparison.json').read_bytes());before=m.compute(v)
  v['current_native_delivery']['entries']=9999;v['planned_native_expansion']['entries']=99999
  after=m.compute(v)
  for key in ('whole','core87','extras','categories'):self.assertEqual(before[key],after[key])
 def test_current_canonical_metadata_and_historical_code_pins_cannot_be_confused(self):
  v=json.loads((ROOT/'docs/reports/functional-comparison.json').read_bytes())
  approval=next(r for r in v['rows'] if r['id']=='UCF-020')['arexon_added']
  self.assertEqual(approval['canonical_progress_status'],'IN_PROGRESS')
  self.assertEqual(approval['historical_canonical_metadata']['metadata']['canonical_progress_status'],'NOT_STARTED')
  self.assertEqual(approval['canonical_snapshot_revision'],v['canonical_snapshot']['source_revision'])
  approval['source_pins'][0].pop('source_revision')
  with self.assertRaises(ValueError):m.validate(v)
 def test_canonical_snapshot_link_is_bound_to_exact_pinned_public_csv(self):
  v=json.loads((ROOT/'docs/reports/functional-comparison.json').read_bytes());safe=v['canonical_snapshot']['locator']
  attacks=['javascript:alert(1)',safe.replace('https://github.com/','https://user@github.com/'),safe+'?query=x',safe+'#fragment',safe+'\n[attack](javascript:alert(1))',safe+')[attack](https://example.test)',safe.replace('/docs/reports/','/other/')]
  for locator in attacks:
   x=copy.deepcopy(v);x['canonical_snapshot']['locator']=locator
   with self.subTest(locator=locator),self.assertRaises(ValueError):m.validate(x)
  x=copy.deepcopy(v);x['canonical_snapshot']['source_revision']=']bad['
  with self.assertRaises(ValueError):m.validate(x)
 def test_current_matrix_hash_must_match_all_references_and_actual_bytes(self):
  v=json.loads((ROOT/'docs/reports/functional-comparison.json').read_bytes())
  for change in ('top','association','both'):
   x=copy.deepcopy(v)
   if change in ('top','both'):x['source_matrix_sha256']='0'*64
   if change in ('association','both'):x['ecosystem_association_scope']['input_sha256']='0'*64
   with self.subTest(change=change),self.assertRaises(ValueError):m.validate(x)
 def test_unqualified_rule_engine_and_content_outcome_boundaries_are_validated(self):
  v=json.loads((ROOT/'docs/reports/functional-comparison.json').read_bytes())
  for change in ('engine','counts','outcomes'):
   x=copy.deepcopy(v)
   if change=='engine':x['planned_native_expansion']['rule_engine']='IMPLEMENTED'
   elif change=='counts':x['current_native_delivery']['entries']+=1
   else:next(r for r in x['rows'] if r['id']=='ECC-EXTRA-01')['content_outcomes']='ALL_VERIFIED'
   with self.assertRaises(ValueError):m.validate(x)
 def test_unknown_has_interval_but_not_known_mean_denominator(self):
  r=m.summarize([row(100),row(None)],'A');self.assertEqual((r['known'],r['unknown'],r['known_mean'],r['lower'],r['upper']),(1,1,100,50,100))
 def test_all_rows_equal_weight_not_means_of_unequal_categories(self):
  self.assertEqual(m.summarize([row(100),row(100),row(0)],'A')['known_mean'],66.67)
 def test_real_matrix_conserves87andrejects_invalid_scale_or_unsafe_link(self):
  v=json.loads((ROOT/'docs/reports/functional-comparison.json').read_bytes());m.validate(v);self.assertEqual(len([r for r in v['rows'] if r['ucf_ids']]),87)
  for field,value in [('score',45),('score',200),('score',True),('bounds',dict(lower=100,upper=0)),('evidence',['javascript:alert(1)'])]:
   x=copy.deepcopy(v);x['rows'][0]['native'][field]=value
   with self.assertRaises(ValueError):m.validate(x)
 def test_unknown_or_missing_original_capability_id_is_rejected(self):
  v=json.loads((ROOT/'docs/reports/functional-comparison.json').read_bytes());v['rows'][0]['ucf_ids']=['UCF-999'];v['rows'][0]['id']='UCF-999'
  with self.assertRaises(ValueError):m.validate(v)
 def test_csv_formula_strings_are_neutralized_but_json_keeps_original(self):
  import tempfile,csv
  v=json.loads((ROOT/'docs/reports/functional-comparison.json').read_bytes());v['rows'][0]['name']='=1+1';v['rows'][0]['native']['basis']=' @formula'
  with tempfile.TemporaryDirectory() as name:
   m.write(v,Path(name))
   with (Path(name)/'functional-comparison.csv').open() as stream:rows=list(csv.reader(stream))
   self.assertEqual(rows[1][2],"'=1+1");self.assertTrue(rows[1][-3].startswith("'"));self.assertEqual(json.loads((Path(name)/'functional-comparison.json').read_bytes())['rows'][0]['name'],'=1+1')
   self.assertIn('C_lower',rows[0]);self.assertIn('C_upper',rows[0]);self.assertIn('C_qualification',rows[0])
   self.assertEqual(len(rows[0]),len(rows[1]));self.assertTrue((Path(name)/'functional-comparison.md').is_file())
 def test_html_escapes_data_and_does_not_load_external_scripts(self):
  v=json.loads((ROOT/'docs/reports/functional-comparison.json').read_bytes());v['rows'][0]['name']='<img src=x onerror=alert(1)>';out=m.render(v,m.compute(v));self.assertIn('&lt;img src=x',out);self.assertNotIn('<img src=x',out);self.assertNotIn('<script src=',out);self.assertIn('aria-live="polite"',out)
  self.assertIn('ECC v2.2.3',out);self.assertIn(v['ecc_source_snapshot'],out);self.assertIn('local CLI v0.177.4',out)
  self.assertIn('original common scopes receive positive AreXoN-addition ratings',out);self.assertIn('AreXoN additions with unknown completeness',out)
 def test_observed_benchmark_is_linked_and_not_reported_as_unexecuted(self):
  data=json.loads((ROOT/'docs/reports/functional-comparison.json').read_bytes())
  summaries=m.compute(data)
  for report in (m.render(data,summaries),m.markdown(data,summaries)):
   self.assertIn('observed-client-comparison.md',report)
   self.assertNotIn('27-task comparison is NOT_RUN',report)
   self.assertNotIn('**Unexecuted:** matched',report)
  data['verification']['matched_27_trials']='NOT_RUN'
  for report in (m.render(data,summaries),m.markdown(data,summaries)):
   self.assertIn('A matched task comparison is outside the evidence',report)
if __name__=='__main__':unittest.main()
