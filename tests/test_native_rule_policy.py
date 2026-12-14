"""Published policy regressions; literal applicability, not semantic AI quality."""
import json
from pathlib import Path
import unittest
from arexon.extensions.catalog import GuidanceCatalog
from arexon.library.packed import PackedLibrary
from arexon.library.rule_management import RuleManager

BASE=Path(__file__).resolve().parents[1]/'src/arexon/library'


class NativeRulePolicyTests(unittest.TestCase):
    def setUp(self):
        self.library=PackedLibrary((BASE/'catalog-v2.json').read_bytes(),lambda path:(BASE/path).read_bytes())
        self.policy=json.loads((BASE/'rule-policy.json').read_bytes())
        rows=self.library._rows();by_path={row['path']:row['id'] for row in rows}
        self.manager=RuleManager(GuidanceCatalog(rows,project=self.library.digest),self.policy,lambda path:self.library.materialize([by_path[path]])['bodies'][path])

    def test_every_native_rule_has_one_explicit_policy_and_all_kinds_are_physical(self):
        expected={row['id'] for row in self.library._table.values() if row['kind']=='RULE'}
        self.assertEqual(len(expected),150);self.assertEqual({row['id'] for row in self.policy['rules']},expected)
        self.assertEqual(self.library.statistics()['available_by_kind'],dict(SKILL=360,AGENT=90,COMMAND=120,RULE=150,PROCEDURE=40,TEMPLATE=40,WORKFLOW=40))

    def test_mandatory_input_boundaries_do_not_depend_on_task_verb(self):
        boundaries={'query.sql':'rule-sql-parameter-data-boundary','view.html':'rule-html-output-context-encoding','script.sh':'rule-shell-argument-data-boundary'}
        for path,rule in boundaries.items():
            for verb in ('Implement','Fix','Refactor','Test','Inspect'):
                with self.subTest(path=path,verb=verb):
                    result=self.manager.select(verb+' the supplied source',paths=[path],max_recommended=0)
                    self.assertIn(rule,result['mandatory_ids']);self.assertIn(rule,result['selected_ids'])

    def test_unknown_language_keeps_all_three_scoped_input_boundaries(self):
        result=self.manager.select('Inspect the supplied source',max_recommended=0)
        self.assertTrue({'rule-sql-parameter-data-boundary','rule-html-output-context-encoding','rule-shell-argument-data-boundary'}<=set(result['mandatory_ids']))
        self.assertGreater(len(result['conservative_mandatory_ids']),0)


if __name__=='__main__':unittest.main()
