# Architecture verification and reproduction

The original stdlib tools here validate **research data**, not a production
framework or external implementation. A full Git clone containing frozen accepted
revision `d895ffa49f9241dfe69c4b35665703df87e4f204` is required. No dependency,
network request, hook, observer, native AI client or model is activated.

```bash
python3 -B docs/architecture/system-design/validate_design.py
python3 -B docs/architecture/system-design/test_design.py
```

[Validation results](validation-results.json): **21 cases PASS, one positive and
20 negative mutations**. They exercise missing/duplicate allocations, wrong source
pins/digests, changed inherited qualification, lost dependencies/innovation/families,
false native support, missing MVP, invalid prerequisite order, port ownership/import
cycles/ADR omission, automatic all-package activation and false acceptance results.
Input identity is reconstructed independently from immutable Git blobs, not an
author assertion or current working-tree snapshot.

The validator checks all 179 input files, 88 target records, 334 dependency edges,
28 innovation views, 21 package families, 69 compatibility cells and 17 delivery
contracts against their exact accepted source rows. It checks declarations and
reference consistency; it cannot prove actual code follows an import rule, a
sandbox works, a checkpoint survives power loss, or a semantic allocation is wise.
Independent review remains required for architecture soundness and feasibility.

Final publication must additionally inspect all exact outgoing content sizes and
newly reachable commit content/messages, relative links, syntax/whitespace and
original-material/license/privacy boundaries. The three required foundation checks
(documentation / validate, repository-validation / validate, security / validate)
must PASS on the exact PR head with current base and unchanged rulesets. Their
scope is repository foundation validation, not runtime architecture qualification.
The PR's external verification snapshot records final SHA/CI/review/scan evidence;
a committed document cannot embed its own commit SHA. Diagram source is reviewed;
no installed renderer/native runtime qualification is inferred from Mermaid text.
