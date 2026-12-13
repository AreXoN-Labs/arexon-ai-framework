#!/usr/bin/env python3
"""Architecture-register mutation tests, not production implementation tests."""
import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest
from validate_design import BASE, collect, load, validate

ROOT = Path(__file__).parent


class DesignGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = collect(ROOT.resolve().parents[2])
        cls.baseline = load(ROOT)

    def reject(self, mutate, reason):
        data = copy.deepcopy(self.baseline)
        mutate(data)
        with self.assertRaisesRegex(ValueError, re.escape(reason)):
            validate(data, self.source)

    def test_00_positive(self):
        self.assertEqual(validate(self.baseline, self.source)['status'], 'PASS')

    def test_01_missing_target(self):
        self.reject(lambda d: d['requirements-traceability.csv'].pop(), 'Target allocation omission')

    def test_02_duplicate_target(self):
        self.reject(lambda d: d['requirements-traceability.csv'].append(dict(d['requirements-traceability.csv'][0])), 'Duplicate target')

    def test_03_changed_source_contract(self):
        self.reject(lambda d: d['requirements-traceability.csv'][0].update(accepted_record_sha256='0'*64), 'Target source identity mismatch')

    def test_04_wrong_input_revision(self):
        self.reject(lambda d: d['input-manifest.json'].update(accepted_base='0'*40), 'Wrong accepted revision')

    def test_05_inherited_status_promotion(self):
        self.reject(lambda d: d['requirements-traceability.csv'][0].update(target_execution='PASS'), 'Inherited target contract changed')

    def test_06_dependency_omitted(self):
        self.reject(lambda d: d['dependency-allocation.csv'].pop(), 'Dependency allocation omission')

    def test_07_innovation_omitted(self):
        self.reject(lambda d: d['innovation-allocation.csv'].pop(), 'Supplemental allocation omission')

    def test_08_package_omitted(self):
        self.reject(lambda d: d['package-allocation.csv'].pop(), 'Supplemental allocation omission')

    def test_09_native_compatibility_promotion(self):
        self.reject(lambda d: d['compatibility-allocation.csv'][0].update(compatibility='PASS'), 'Native compatibility promoted')

    def test_10_mvp_contract_omitted(self):
        self.reject(lambda d: d['foundation-mvp-plan.csv'].pop(), 'Foundation or MVP omitted')

    def test_11_prerequisite_order(self):
        def mutate(d):
            d['foundation-mvp-plan.csv'].reverse()
            for i, row in enumerate(d['foundation-mvp-plan.csv'], 1):
                row['order'] = str(i)
        self.reject(mutate, 'Invalid implementation prerequisite order')

    def test_12_port_owner_mismatch(self):
        self.reject(lambda d: d['requirements-traceability.csv'][0].update(interfaces='P03'), 'Target interface owner mismatch')

    def test_13_import_cycle(self):
        self.reject(lambda d: d['components.json'][0]['static_imports'].append('C08'), 'Component import cycle')

    def test_14_adr_omitted(self):
        self.reject(lambda d: d['adr-register.json'].pop(0), 'Unknown target ADR')

    def test_15_input_digest(self):
        self.reject(lambda d: d['input-manifest.json']['files'][0].update(sha256='0'*64), 'Accepted input identity mismatch')

    def test_16_automatic_bundle_activation(self):
        self.reject(lambda d: d['package-allocation.csv'][0].update(activation='AUTO_ALL'), 'Package scope or activation changed')

    def test_17_false_acceptance_result(self):
        self.reject(lambda d: d['acceptance-test-plan.csv'][0].update(status='PASS'), 'Acceptance test falsely qualified')

    def test_18_unjustified_exclusion(self):
        self.reject(lambda d: d['requirements-traceability.csv'][0].update(architecture_disposition='EXCLUDED'), 'Unjustified architecture exclusion')

    def test_19_duplicate_interface(self):
        self.reject(lambda d: d['interfaces.json'].append(dict(d['interfaces.json'][0])), 'Duplicate interface')

    def test_20_prerequisite_owner_not_runtime_collaborator(self):
        def mutate(d):
            row = next(r for r in d['requirements-traceability.csv'] if r['capability_id'] == 'UCF-043')
            row['prerequisite_owner_components'] = 'C08'
        self.reject(mutate, 'Prerequisite owner allocation mismatch')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(DesignGuards))
    report = dict(observed_utc=datetime.now(timezone.utc).isoformat(), status='PASS' if result.wasSuccessful() else 'FAIL',
                  scope='Original architecture-data validator: structural/source/accounting and status-preservation mutation tests; no production/runtime tests',
                  accepted_revision=BASE, test_cases=result.testsRun, positive_cases=1, negative_cases=20,
                  failures=len(result.failures), errors=len(result.errors),
                  validator_sha256=hashlib.sha256((ROOT/'validate_design.py').read_bytes()).hexdigest(),
                  test_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  semantic_design='PARTIAL', production_runtime='NOT_RUN')
    if args.report:
        args.report.write_text(json.dumps(report, indent=2)+'\n')
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main())
