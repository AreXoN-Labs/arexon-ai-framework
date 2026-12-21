# Physical Windows x64 qualification

Status **NOT_RUN** for the operator journey. Run on a separate standard-user
Windows x64 account on the physical test computer. Use a fixed local NTFS
volume and leave at least 30 GiB free after installation and rollback space.
Keep an existing system and production projects outside this exercise. Use
an original Python Software Foundation x64 interpreter with SQLite 3.51.3
or later and the official native Codex CLI, preferably 0.179.0 for the
initial comparison. Record the observed versions. Keep SmartScreen,
PowerShell policy, Codex project trust and sandbox policy in force.

## Verify and install

1. Transfer the reviewed EXE, ZIP and independent SHA-256 list. Verify each
   with PowerShell Get-FileHash using Algorithm SHA256 and LiteralPath.
   Record the exact source, package version, architecture and installer
   decision. These are unsigned candidates. If local policy refuses execution,
   record **BLOCKED**. Leave marks of web origin and policy intact.
2. Extract the ZIP and use ordinary Windows PowerShell for Setup.ps1. Record
   the read-only baseline before setup. Supply the actual paths in the examples
   and use a new local evidence output file for every observation:

       .\Collect-Qualification.ps1 -Phase baseline -Output .\baseline.json -Installer .\Setup.exe -ExpectedSha256 <64-hex-digits>

3. Run the EXE graphically and select **Install**. Confirm that the owned
   Programs & Features entry appears and the selected package version matches.
   For a separate clean-account pass, use the ZIP's equivalent entry point:

       .\Setup.ps1 -Action Preflight -Python 'C:\absolute\path\python.exe'
       .\Setup.ps1 -Action Install -Python 'C:\absolute\path\python.exe'

   Capture the retained installer path printed by the ZIP installer. For
   the EXE variant use the matching bundle.json in
   %LOCALAPPDATA%\AreXoN-Lite\launchers to identify its adapter\tools
   directory. Match its source revision and version to the package manifest.

## Native Codex trust and optional integration

Use two new disposable standalone directories, one for trust refusal and
one for acceptance. In a separate PowerShell session set CODEX_HOME to an
isolated local directory if your test account needs independent settings.
Use an absolute official codex.exe path. If native Codex does not offer trust
for an empty directory, record that result and use a separate disposable Git
checkout for acceptance. For Git, ensure the untracked .codex directory is
in that repository's local .git/info/exclude before testing.

1. At the exact untrusted project root, opt in only to this PowerShell session
   by dot-sourcing the installed helper from the matching retained adapter.
   This does not edit your PowerShell profile or system PATH:

       . 'C:\absolute\retained\adapter\tools\windows_enable_codex.ps1' -NativeCodex 'C:\absolute\path\codex.exe' -Python 'C:\absolute\path\python.exe'
       codex

   Expect a normal Codex UI, an INACTIVE notice and no AreXoN registration.
   Decline any native trust prompt. Exit Codex before the next test. No model
   turn is needed.
2. Open Codex in the designated disposable acceptance directory. If allowed,
   accept trust using **Codex's own** prompt. Exit and run ordinary codex
   again from the exact root in the opted-in session. Expect ACTIVE only if the
   installed tool was actually listed. Verify arexon_support via /mcp.
   Confirm that another pre-existing MCP server or unrelated TOML key remains
   unchanged, and that repeating startup creates one managed block and one
   registry entry. A pre-existing shared or redirected .codex directory,
   unrelated MCP server with the same name, managed policy, non-root launch
   or Git scope without exclusions is expected to defer safely.
3. For each phase, run the diagnostic from the project root using the
   collector in the verified ZIP. Supply exact paths from the retained setup
   and recorded official executables. The optional protocol observation does
   not start an assistant turn:

       & 'C:\absolute\extracted\Collect-Qualification.ps1' -Phase trusted -Output .\trusted.json -NativeCodex 'C:\absolute\path\codex.exe' -Python 'C:\absolute\path\python.exe' -Delivery 'C:\absolute\retained\adapter\tools\windows_delivery.py'

   Repeat with -Phase untrusted and distinct output paths. Share only the
   JSON you choose. Do not collect transcripts, account configuration, keys
   or real project files. Record an unavailable live probe separately from
   explicit false values.
4. Close Codex and run Disable-AreXoNProject in the same PowerShell session
   at the accepted project root. Confirm other TOML content survives, then run
   plain codex and record -Phase disabled. A new shell without the opt-in,
   calling codex.exe directly, or setting AREXON_NATIVE_ONLY to 1 tests native
   fallback. Remove the per-project active block via Disable-AreXoNProject
   before testing a completely clean native launch.

## Update, rollback and removal

With all test sessions closed and the test project disabled, use an earlier
admitted candidate and the current candidate to test update. Verify version,
private project data and unrelated settings. Verify rollback using the
retained entry and verify an exact previous installation. Fresh installations
have no rollback target. When switching candidate revisions, opt in using
the current retained adapter path. Record native PowerShell prompts, any
manual OS consent, and Windows Apps removal. Verify the selected installation
is removed and test data remains. Record -Phase removed with a new filename.
Never run tests against a production installation or project.

**PASS** requires the expected behavior and local evidence for the exact
package. Use **FAIL** for a mismatch, **BLOCKED** for a named prerequisite,
and **NOT_RUN** for omitted cases. Hosted tests cover independent pieces,
including the writer on NTFS. They cannot qualify this operator journey.
