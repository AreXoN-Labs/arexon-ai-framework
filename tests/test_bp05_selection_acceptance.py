"""A 95% stage score must not conceal required instruction/actor omissions."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))


def counts():
    return dict(format_version='1.0',planned_tasks=36,complete_tasks=36,planned_stages=40,exact_stages=38,
        required_skill_groups=50,matched_skill_groups=50,required_agent_groups=7,matched_agent_groups=7,
        required_source_groups=97,matched_source_groups=97,mandatory_retained_tasks=36,
        dependencies_retained_tasks=36,identity_verified_tasks=36,delivery_cache_verified_tasks=36,decision_cache_verified_tasks=36)


class SelectionAcceptanceTests(unittest.TestCase):
    def run_process(self,value):
        return self.run_raw(json.dumps(value))

    def run_raw(self,raw):
        return subprocess.run([sys.executable,'-I','-S','-B',*(['-O'] if not __debug__ else []),str(ROOT/'tools/check_selection_acceptance.py')],
            input=raw,capture_output=True,text=True)

    def test_complete_references_allow_two_nonmissing_stage_errors(self):
        from arexon.performance.acceptance import qualify_selection
        self.assertEqual(qualify_selection(counts())['status'],'PASS')
        p=self.run_process(counts());self.assertEqual(p.returncode,0);self.assertEqual(json.loads(p.stdout)['status'],'PASS')

    def test_missing_required_actor_body_overrides_95_percent_and_host_mandatory_pass(self):
        from arexon.performance.acceptance import qualify_selection
        v=counts();v.update(matched_agent_groups=6,matched_source_groups=96)
        r=qualify_selection(v);self.assertEqual(r['status'],'FAIL')
        self.assertEqual(r['gates']['required_sources'],'FAIL');self.assertEqual(r['gates']['required_agents'],'FAIL')
        self.assertEqual(r['gates']['stage_exactness'],'PASS');self.assertEqual(r['gates']['host_mandatory'],'PASS')
        p=self.run_process(v);self.assertNotEqual(p.returncode,0)
        self.assertEqual(json.loads(p.stdout)['counts'],v)  # Diagnostics retained on failure.

    def test_missing_fields_false_pass_and_unjustified_na_never_exit_zero(self):
        for mutate in (lambda v:v.pop('matched_source_groups'),lambda v:v.update(status='PASS'),
                       lambda v:v.update(matched_source_groups='N/A'),lambda v:v.update(complete_tasks=True),
                       lambda v:v.update(planned_tasks=0),lambda v:v.update(required_source_groups=0)):
            v=counts();mutate(v);p=self.run_process(v)
            self.assertNotEqual(p.returncode,0);self.assertEqual(json.loads(p.stdout)['status'],'BLOCKED')

    def test_incomplete_cache_dependencies_and_skill_coverage_fail(self):
        from arexon.performance.acceptance import qualify_selection
        for key in ('complete_tasks','exact_stages','matched_skill_groups','dependencies_retained_tasks',
                    'identity_verified_tasks','delivery_cache_verified_tasks','decision_cache_verified_tasks'):
            v=counts();v[key]-=1
            self.assertEqual(qualify_selection(v)['status'],'FAIL')

    def test_zero_required_agents_is_explicit_reference_nonapplicability_not_na_string(self):
        from arexon.performance.acceptance import qualify_selection
        v=counts();v.update(required_agent_groups=0,matched_agent_groups=0)
        self.assertEqual(qualify_selection(v)['status'],'PASS')
        v['matched_agent_groups']=1
        from arexon.contracts.validation import ContractError
        with self.assertRaises(ContractError):qualify_selection(v)

    def test_malformed_duplicate_deep_and_oversized_process_input_keeps_diagnostics(self):
        for raw in ('{','{"format_version":"1.0","format_version":"1.0"}', '['*2000+']'*2000,' '*65537):
            p=self.run_raw(raw)
            self.assertEqual(p.returncode,2);self.assertEqual(json.loads(p.stdout)['status'],'BLOCKED')


if __name__=='__main__':unittest.main()
