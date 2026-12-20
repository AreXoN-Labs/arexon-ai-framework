# Portable installer candidates

The Linux and Windows archives are development candidates. The macOS Intel
archive uses the existing guided macOS setup and its user-home PKG wrapper.
Exact native lifecycle qualification remains open for all three targets.

Authenticate the exact archive through an independent channel before extracting
or executing it. The checksum list inside a downloaded archive verifies its
contents. Publisher identity must come from a separately trusted source.
These candidates come with the existing daily-local wheel and full resource
catalog. They do not download or change the host Python or SQLite.

## Linux

Select the matching x86-64 or AArch64 candidate. Use a trusted native CPython
with the bootstrap's supported patch level and SQLite 3.51.3 or later.
Set `AREXON_PYTHON` to an absolute executable if the default `python3` differs.

```sh
sh setup.sh install
sh setup.sh update
sh setup.sh rollback --confirm
sh setup.sh uninstall --preview
```

Open the installed `~/.local/share/arexon-lite/uninstall-lite` with
`--preview` or `--confirm` after removing the download. Update and rollback
use the same C09 receipt and guarded selection as the macOS adapter. Native
Codex integration and operation on supported Linux distributions remain NOT_RUN.

## Windows x64

Use Windows PowerShell with a native, verified Python Software Foundation
interpreter on local NTFS. Existing execution policies remain in force.
The installer uses a private owned user target and the shared wheel lifecycle.
It checks the host x64 processor architecture through the Windows CIM provider.
See [Microsoft's processor architecture values](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-processor).

```powershell
.\Setup.ps1 -Action Preflight -Python C:\path\to\python.exe
.\Setup.ps1 -Action Install -Python C:\path\to\python.exe
```

The retained uninstall entry is `installer\Uninstall.ps1` under the installed
`AreXoN-Lite` folder in Local AppData. Pass `-Action Uninstall`, the same
trusted Python path and `-ConfirmRemoval` after checking the app recorded for
that account. The shared lifecycle keeps modified or unrelated files. Native
Windows install and uninstall are NOT_RUN. The C09 POSIX path and journal
cannot be used for Windows update and rollback. This candidate leaves those
operations unavailable.
