# Specification verification

Run from the repository root, using only stdlib and owned synthetic files:

```sh
python3 -B docs/specification/stage-05/validate_spec.py
python3 -B -W error::ResourceWarning -m unittest discover -s docs/specification/stage-05 -p 'test_spec.py' -v
```

The first command checks immutable accepted Git inputs and complete exact-row
mapping cardinalities, schema references/keyword closure, examples, port effects,
backlog order/17 candidates, profiles and future-test statuses. The second runs
27 finite original tests: strict JSON/schema/domain negatives and eleven SQLite
experiments for schema/headers/FKs, coercion distinction, DDL rollback, CAS,
idempotency uniqueness, epoch freshness and new backup plus owned artifact copies.
The [results](validation-results.json) record actual runtime and precise scope.

These are specification experiments. spec_oracle.py is a deliberately bounded
used-keyword/data-assertion oracle, not a production validator, authorization
mechanism, full JSON Schema engine or released core. It does not authenticate
claims, supply safe filesystem handles, implement the backlog, qualify concurrency,
full restore, OS isolation, install artifacts, native adapters or power loss.
DDL constraints cannot prove source truth or artifact bytes. Backup tests have no
concurrent writer/GC; future maintenance exclusion must be implemented and tested.
All 19 product suites remain NOT_RUN. Research/technical/license status stays PARTIAL.

Required repository CI is unchanged: documentation / validate,
repository-validation / validate and security / validate. They check basic repository
invariants, not this entire future runtime. See the PR exact-head snapshot for final
CI and revision evidence. The publication scan additionally reads all outgoing
file sizes/history; CI's existing secret checker has a 5 MB limit and finite patterns.
