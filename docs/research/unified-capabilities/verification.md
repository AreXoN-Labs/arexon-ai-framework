# Research verification and reproduction

These tools validate original research data, never ECC/competitor code or models.
A full clone containing the frozen accepted base is required; no dependencies,
network calls, global install, hook or observer are activated.

```bash
python3 docs/research/unified-capabilities/validate_matrix.py --repo .
python3 docs/research/unified-capabilities/test_matrix.py
```

The independent source reader reconstructs 128 files / 10,865 records from Git objects,
including logical CSV rows, JSON pointers and document sections. The validator
checks exact input identities/locators/digests, complete unique coverage, typed
relations, preserved original qualification/rights, implementation admission,
source boundaries versus stronger target deltas, no false ABSENT/FULL/PASS,
DAG/cohort consistency and targeted known semantic regressions.

[Validation results](validation-results.json) record one positive and nineteen
negative cases (20 test cases), including missing records, namespace collision,
wrong pin/locator/digest, unexplained exclusion, lost MCP license scope, unexecuted
status promotion, unsupported implementation claims, procedure-to-enforcement
promotion, CK memory loss, carrier-domain distortion, duplicate names and cycles.
These are meaningful failures of the research contract, not external runtime tests.

Semantic associations and curation still need human/independent review. The admission
register states reviewed source examples; coordinated false edits to both curation
and claims cannot be defeated by referential checks alone. A valid digest proves
identity, not that a target function exists, a test ran, a license is compatible or
a model followed every instruction. Target runtime/parity/benchmarks remain NOT_RUN.

Final publication must scan every outgoing path and newly reachable commit, including
large CSV/JSON artifacts, and observe documentation / validate, repository-validation /
validate and security / validate on the exact PR revision. Those foundation checks
are separate from external-framework tests and full security/license qualification.
