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

Invoke the absolute path for the admitted CPython 3.14.11 executable. The
verified scope is an in-process fixture with temporary owned files. Durable
task-state mutation, CLI integration, installation and removal of this slice,
distribution, hosted CI and other platform cells require their own evidence.
