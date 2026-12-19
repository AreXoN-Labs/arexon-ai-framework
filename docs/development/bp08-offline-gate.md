# Offline verification scenario

The source integration test follows an original synthetic document through
context preparation, reception of every original page, deterministic checks
and a distinct operator review. It compares all received bytes to the owned
source and separately rechecks the acceptance artifact. Emitting planned
pages leaves the task incomplete until the local sink records receipt. The
same gate rejects the earlier review after the acceptance artifact changes.

Run from the repository root with the retained SM-01 macOS interpreter:

```sh
python3.14 -I -S -B -m unittest discover -s tests -p test_bp08_offline_gate.py -v
```

Invoke the absolute path for the admitted CPython 3.14.11 executable.

## Installed macOS slice

The `local-assurance` payload uses the retained `intelligent-rules` sources
and adds the verification gate, publication preview and profile planner.
The C09 build tool consumes the previously admitted setuptools wheel and
verifies the exact payload. Install into a new owned path with the same
interpreter and invoke `tools/test_assurance_installed.py --app APP` with
`-I -S -B`. The test runner admits the app through the trusted bootstrap
and checks that the new modules resolve inside it.

For the first local macOS arm64 candidate, tested at `4b5fe170`, wheel SHA-256
`d2131170ff29367c1c33c188144a7f47723f4fee96734418cf88644abf43f896`
identified a 775,466-byte artifact. The admitted app passed all 15 installed
scenarios. One fixture runner process, including bootstrap and its checks,
took 1.031 seconds elapsed, 0.647 seconds user CPU, 0.381 seconds system CPU,
and 37,158,912 bytes peak RSS using Darwin `wait4`. Ownership-aware removal
then removed 84 planned files, with no files retained. The interpreter and
the other installed candidates were outside that removal plan.

The initial test runner exposed an isolated-mode import error. The initial
uninstall was rejected because its allowlist did not include the new profile.
The corrected runner and shared install/uninstall profile definitions produced
the installed results above. Durable task-state mutation, the integrated
verification CLI, public distribution, and other platform cells still require
their own evidence.

The subsequent trusted `verify evaluate` adapter passed the expanded
19-scenario source suite in normal and optimized modes. At `89a79605` the
exact proposed sources also built and installed the 776,573-byte wheel
SHA-256 `60bb10e6305fbff8619728ad9c2d82c06c23ee2d65a1339ee279937f7ccd4121`.
All 19 installed scenarios passed. The runner measured 1.108 seconds elapsed,
0.669 seconds user CPU, 0.433 seconds system CPU and 37,699,584 bytes
peak RSS. The new installation was retained. Owned-file removal was verified
with the earlier artifact recorded above.
