"""Synthetic intake invariants, not actual benchmark or model task outcomes."""
from copy import deepcopy
from fractions import Fraction
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from arexon.performance.experiment import Experiment, ratio

PIN='sha256:'+'1'*64
PLAN=dict(trials=[dict(task_id='task',repeat=1,arm=arm,status='NOT_RUN') for arm in 'ABC'])


def observation(arm='A', *, tokens=100, wall=100, **changes):
    row=dict(attempt_id='attempt-'+arm,task_id='task',repeat=1,arm=arm,model='fixture-model',reasoning='high',
        status='COMPLETED',purpose='PLANNED',difficulty='SIMPLE',
        environment=dict(settings_pin=PIN,task_pin=PIN,fixture_pin=PIN,common_instructions_pin=PIN,
                         runtime_pin=PIN,client_build='fixture-client',cache_condition='OBSERVED_NOT_RESET',
                         settings_verified=True,initial_state_verified=True),
        quality=dict(items_passed=7,items_total=7,mandatory_instructions_complete=True,
                     required_tests_complete=True,independent_review='PASS'),
        metrics=dict(input_tokens=tokens-10,cached_input_tokens=20,output_tokens=10,
                     reasoning_output_tokens=3,total_tokens=tokens,wall_ns=wall,agents=0),
        agent_usage=[],child_overlap='NONE',overheads_included=True,evidence_pins=[PIN])
    row.update(changes);return row


class ExperimentTests(unittest.TestCase):
    def test_denominator_and_unknowns_never_become_zero(self):
        report=Experiment(PLAN,models=['fixture-model']).report()
        self.assertEqual(report['planned_trials_per_model'],3)
        self.assertEqual(report['cohorts'][0]['statuses']['NOT_RUN'],3)
        self.assertIsNone(report['observed_attempt_cost']['total_tokens']['observed_sum'])
        self.assertIsNone(report['observed_attempt_cost']['wall_ns']['complete_sum'])

    def test_known_usage_subsets_not_double_counted(self):
        row=observation();experiment=Experiment(PLAN);normalized=experiment.add(row)
        self.assertEqual(normalized['metrics']['uncached_input_tokens'],70)
        self.assertEqual(normalized['derived']['parent_reported_total_tokens'],100)
        self.assertEqual(normalized['derived']['full_total_tokens'],100)
        self.assertEqual(experiment.report()['observed_attempt_cost']['total_tokens']['observed_sum'],100)
        row['metrics']['input_tokens']=0
        self.assertEqual(experiment.report()['cohorts'][0]['trials'][0]['metrics']['input_tokens'],90)

    def test_unknown_child_overlap_keeps_agents_separate(self):
        row=observation(child_overlap='UNKNOWN');row['metrics']['agents']=1
        row['agent_usage']=[dict(agent_id='reviewer',usage=dict(input_tokens=20,output_tokens=5,total_tokens=25))]
        normal=Experiment(PLAN).add(row)
        self.assertIsNone(normal['derived']['full_total_tokens'])
        self.assertEqual(normal['agent_usage'][0]['usage']['total_tokens'],25)
        row['child_overlap']='DISJOINT';self.assertEqual(Experiment(PLAN).add(row)['derived']['full_total_tokens'],125)
        row['child_overlap']='INCLUDED_IN_PARENT';self.assertEqual(Experiment(PLAN).add(row)['derived']['full_total_tokens'],100)
        row['child_overlap']='DISJOINT';row['metrics']['agents']=2
        self.assertIsNone(Experiment(PLAN).add(row)['derived']['full_total_tokens'])

    def test_missing_overhead_never_qualifies_whole_cost(self):
        row=observation(overheads_included=False)
        self.assertIsNone(Experiment(PLAN).add(row)['derived']['full_total_tokens'])

    def test_paired_ratio_and_summary_are_actual_observed_values(self):
        experiment=Experiment(PLAN)
        for arm,tokens,wall in [('A',100,100),('B',120,120),('C',80,70)]:experiment.add(observation(arm,tokens=tokens,wall=wall))
        cohort=experiment.report()['cohorts'][0];pair=next(p for p in cohort['pairs'] if p['baseline_arm']=='A' and p['arm']=='C')
        self.assertEqual(pair['metrics']['full_total_tokens']['percent_of_baseline'],'80.00')
        self.assertEqual(pair['metrics']['wall_ns']['change_percent'],'-30.00');self.assertEqual(pair['outcome'],'WIN')
        summary=next(s for s in cohort['summaries'] if s['group']=='all' and s['baseline_arm']=='B' and s['arm']=='C')
        self.assertEqual(summary['metrics']['full_total_tokens']['median'],'-33.33')

    def test_low_cost_missing_requirements_is_quality_loss_not_win(self):
        row=observation('C',tokens=50,wall=50);row['quality']['items_passed']=6
        experiment=Experiment(PLAN);experiment.add(observation());experiment.add(row)
        pair=experiment.report()['cohorts'][0]['pairs'][0]
        self.assertEqual(pair['outcome'],'LOSS_QUALITY');self.assertFalse(pair['quality_eligible'])
        summary=next(s for s in experiment.report()['cohorts'][0]['summaries'] if s['group']=='all' and s['arm']=='C' and s['baseline_arm']=='A')
        self.assertEqual(summary['metrics']['total_tokens']['observed'],0)
        self.assertEqual(experiment.report()['observed_attempt_cost']['total_tokens']['observed_sum'],150)

    def test_unknown_quality_evidence_cannot_be_a_quality_win_or_loss(self):
        for field,value in (('items_passed',None),('independent_review','UNKNOWN'),('mandatory_instructions_complete',None),('required_tests_complete',None)):
            for missing_arm in ('A','C'):
                experiment=Experiment(PLAN);a,c=observation(),observation('C',tokens=50,wall=50)
                (a if missing_arm=='A' else c)['quality'][field]=value
                experiment.add(a);experiment.add(c)
                pair=experiment.report()['cohorts'][0]['pairs'][0]
                self.assertEqual(pair['outcome'],'QUALITY_UNQUALIFIED')
                self.assertFalse(pair['quality_eligible'])
        for field,value in (('items_passed',6),('independent_review','FAIL'),('mandatory_instructions_complete',False),('required_tests_complete',False)):
            experiment=Experiment(PLAN);a,c=observation(),observation('C')
            c['quality'][field]=value;experiment.add(a);experiment.add(c)
            self.assertEqual(experiment.report()['cohorts'][0]['pairs'][0]['outcome'],'LOSS_QUALITY')

    def test_environment_mismatch_retains_rows_but_rejects_pair(self):
        a,b=observation(),observation('B');b['environment']['fixture_pin']='sha256:'+'2'*64
        experiment=Experiment(PLAN);experiment.add(a);experiment.add(b);report=experiment.report();pair=report['cohorts'][0]['pairs'][0]
        self.assertEqual(pair['status'],'UNMATCHED');self.assertIn('FIXTURE_PIN_MISMATCH_OR_UNKNOWN',pair['diagnostics'])
        self.assertEqual(report['observed_attempts'],2)

    def test_model_effort_and_unknown_effort_never_mix(self):
        experiment=Experiment(PLAN)
        experiment.add(observation());experiment.add(observation('B',reasoning=None))
        experiment.add(observation('C',model='future/model:version'))
        report=experiment.report();self.assertEqual(len(report['cohorts']),3)
        self.assertEqual(sum(len(c['pairs']) for c in report['cohorts']),0)
        self.assertEqual(sum(c['observed_planned_slots'] for c in report['cohorts']),3)
        with self.assertRaises(ValueError):Experiment(PLAN).add(observation(model='bad\ud800model'))

    def test_preflight_cost_preserved_and_planned_slot_remains_available(self):
        experiment=Experiment(PLAN)
        experiment.add(observation(attempt_id='preflight',purpose='PREFLIGHT',status='EXECUTED_UNMATCHED'))
        report=experiment.report();self.assertEqual(report['cohorts'][0]['statuses']['NOT_RUN'],3)
        self.assertEqual(report['unmatched_attempt_cost']['total_tokens']['observed_sum'],100)
        experiment.add(observation());report=experiment.report()
        self.assertEqual(report['cohorts'][0]['observed_planned_slots'],1)
        self.assertEqual(report['observed_attempt_cost']['total_tokens']['observed_sum'],200)

    def test_ambiguous_duplicates_never_cherry_pick_latest(self):
        experiment=Experiment(PLAN);experiment.add(observation());experiment.add(observation(attempt_id='retry'))
        experiment.add(observation('B'));report=experiment.report();cohort=report['cohorts'][0]
        self.assertEqual(cohort['statuses']['AMBIGUOUS'],1);self.assertEqual(cohort['pairs'],[])
        self.assertEqual(report['observed_attempt_cost']['total_tokens']['observed_sum'],300)
        with self.assertRaises(ValueError):experiment.add(observation())

    def test_failed_cancelled_blocked_attempts_and_missing_fields_visible(self):
        experiment=Experiment(PLAN)
        for arm,status in zip('ABC',('FAILED','CANCELLED','BLOCKED')):
            row=observation(arm,status=status,metrics={});experiment.add(row)
        cohort=experiment.report()['cohorts'][0]
        self.assertEqual([cohort['statuses'][s] for s in ('FAILED','CANCELLED','BLOCKED')],[1,1,1])
        self.assertTrue(all(not p['quality_eligible'] for p in cohort['pairs']))
        self.assertIsNone(cohort['observed_cost']['total_tokens']['complete_sum'])

    def test_zero_baseline_and_rounding_are_explicit(self):
        self.assertEqual(ratio(0,0),dict(percent_of_baseline=None,change_percent=None,baseline_zero=True))
        self.assertEqual(ratio(0,10)['change_percent'],'-100.00')
        self.assertEqual(ratio(1,3)['percent_of_baseline'],'33.33')
        from decimal import localcontext
        with localcontext() as context:
            context.prec=2
            self.assertEqual(ratio(123456,123455)['percent_of_baseline'],'100.00')

    def test_partial_counter_lower_bounds_reject_contradictions(self):
        variants = [
            dict(input_tokens=20,total_tokens=10),
            dict(output_tokens=20,total_tokens=10),
            dict(cached_input_tokens=20,total_tokens=10),
            dict(reasoning_output_tokens=20,total_tokens=10),
            dict(input_tokens=20,reasoning_output_tokens=10,total_tokens=25),
            dict(cached_input_tokens=20,output_tokens=10,total_tokens=25),
            dict(cached_input_tokens=20,reasoning_output_tokens=10,total_tokens=25),
            dict(input_tokens=20,uncached_input_tokens=50),
            dict(uncached_input_tokens=50,total_tokens=20),
            dict(uncached_input_tokens=20,cached_input_tokens=10,total_tokens=25),
            dict(uncached_input_tokens=20,cached_input_tokens=10,output_tokens=5,total_tokens=100),
        ]
        for metrics in variants:
            with self.subTest(metrics=metrics):
                with self.assertRaises(ValueError):Experiment(PLAN).add(observation(metrics=metrics))
        for metrics in variants[:7]:
            row=observation(child_overlap='DISJOINT');row['metrics']['agents']=1
            row['agent_usage']=[dict(agent_id='child',usage=metrics)]
            with self.subTest(agent_metrics=metrics):
                with self.assertRaises(ValueError):Experiment(PLAN).add(row)
        partial=Experiment(PLAN).add(observation(metrics=dict(input_tokens=20,total_tokens=25)))
        self.assertIsNone(partial['metrics']['output_tokens'])
        self.assertEqual(partial['metrics']['total_tokens'],25)

    def test_invalid_counter_subset_bool_total_and_unplanned_slot_reject(self):
        variants=[]
        row=observation();row['metrics']['cached_input_tokens']=91;variants.append(row)
        row=observation();row['metrics']['total_tokens']=123;variants.append(row)
        row=observation();row['metrics']['wall_ns']=True;variants.append(row)
        row=observation();row['repeat']=2;variants.append(row)
        row=observation();row['quality']['items_total']=0;variants.append(row)
        for value in variants:
            with self.assertRaises(ValueError):Experiment(PLAN).add(value)
        with self.assertRaises(ValueError):Experiment(dict(trials=PLAN['trials'][:2]))



class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=Path(__file__).resolve().parents[1]/'tools/benchmark_report.py'
        spec=importlib.util.spec_from_file_location('benchmark_html_test',path);cls.tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.tool)

    def test_unknown_coverage_and_no_external_assets_or_scripts(self):
        report,rendered=self.tool.build(dict(plan=PLAN,observations=[],models=['fixture-model']))
        self.assertIn('3 planned trials per model',rendered)
        self.assertIn('UNKNOWN',rendered)
        self.assertIn('0 unambiguous observed slots',rendered)
        self.assertNotIn('<script',rendered.lower());self.assertNotIn('<link',rendered.lower())
        self.assertNotIn('<img',rendered.lower())
        self.assertIsNone(report['observed_attempt_cost']['total_tokens']['complete_sum'])

    def test_dynamic_model_text_is_escaped_without_model_version_allowlist(self):
        row=observation(model='future/<script>alert(1)</script>')
        report,rendered=self.tool.build(dict(plan=PLAN,observations=[row]))
        self.assertEqual(report['cohorts'][0]['model'],'future/<script>alert(1)</script>')
        self.assertNotIn('<script>alert(1)</script>',rendered)
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;',rendered)

    def test_failed_cheaper_results_stay_visible_outside_qualified_average(self):
        a,c=observation(),observation('C',tokens=50,wall=50)
        c['quality']['required_tests_complete']=False
        report,rendered=self.tool.build(dict(plan=PLAN,observations=[a,c]))
        self.assertIn('LOSS_QUALITY',rendered)
        self.assertIn('No observed pairs / UNKNOWN',rendered)
        self.assertEqual(report['observed_attempt_cost']['total_tokens']['observed_sum'],150)

    def test_input_read_is_bounded_before_materializing_and_uses_one_handle(self):
        import io
        calls=[]
        class LimitedStream(io.BytesIO):
            def read(self, size=-1):
                calls.append(size)
                if size<0:raise AssertionError('Unbounded read')
                return super().read(size)
        class Input:
            def __init__(self,raw):self.stream=LimitedStream(raw);self.opens=0
            def open(self,mode):
                self.assert_mode=mode;self.opens+=1;return self.stream
        oversized=Input(b' '*65)
        with self.assertRaises(ValueError):self.tool._read_input(oversized,maximum=64)
        self.assertEqual(calls,[65]);self.assertEqual(oversized.opens,1)
        self.assertTrue(oversized.stream.closed);self.assertEqual(oversized.assert_mode,'rb')
        calls.clear();valid=Input(b'{}')
        self.assertEqual(self.tool._read_input(valid,maximum=64),b'{}')
        self.assertEqual(calls,[65]);self.assertTrue(valid.stream.closed)

    def test_cli_default_preserves_existing_report_and_input(self):
        import subprocess
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);source=root/'observations.json';output=root/'report.html'
            source.write_text(__import__('json').dumps(dict(plan=PLAN,observations=[])))
            output.write_bytes(b'owner edits');original=source.read_bytes()
            result=subprocess.run([sys.executable,'-I','-S','-B',str(Path(__file__).resolve().parents[1]/'tools/benchmark_report.py'),'--input',str(source),'--output',str(output)],capture_output=True,timeout=10)
            self.assertNotEqual(result.returncode,0);self.assertEqual(output.read_bytes(),b'owner edits');self.assertEqual(source.read_bytes(),original)
            (root/'nested').mkdir()
            alias_output=root/'nested'/'..'/'same.html';other=root/'same.html'
            result=subprocess.run([sys.executable,'-I','-S','-B',str(Path(__file__).resolve().parents[1]/'tools/benchmark_report.py'),'--input',str(source),'--output',str(alias_output),'--json-output',str(other)],capture_output=True,timeout=10)
            self.assertNotEqual(result.returncode,0);self.assertFalse(other.exists())

if __name__=='__main__':unittest.main()
