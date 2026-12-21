# Portable installer candidates

The [qualification record](../reports/lite-release-readiness.md) identifies the
current candidate archives, the separately built Windows pair and the scope
checked on each platform. These are development qualification packages.

The Linux and Windows archives are development candidates. The macOS Intel
archive uses the existing guided macOS setup and its user-home PKG wrapper.
Exact native lifecycle qualification remains open for all three targets.

Authenticate the exact archive through an independent channel before extracting
or executing it. The checksum list inside a downloaded archive verifies its
contents. Publisher identity must come from a separately trusted source.
These candidates come with the existing daily-local wheel and full resource
catalog. They do not download or change the host Python or SQLite.

The current [qualification record](../reports/lite-release-readiness.md) details
what was exercised on hosted Linux and Windows and which graphical and complete
removal paths remain open. Linux and Windows require a suitable existing runtime
for these archives. The supported macOS delivery flow can prepare its pinned
vendor runtime separately after explicit consent.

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

## Native Linux packaging assessment

Linux ZIP stays the portable route. DEB and RPM are feasible as distribution
packages containing the same admitted wheel and entry points. Debian names the
targets `amd64` and `arm64`; RPM uses `x86_64` and `aarch64`. Qualify the
actual interpreter/SQLite combination in each supported distro before declaring
dependencies. A package-manager maintainer script must not write user HOME,
select a user version, or remove memory during system package removal. Keep
user activation and rollback in the existing lifecycle; system package downgrade
and per-user rollback are different operations.

Build and test these only in suitable Linux CI after the dependency matrix is
pinned. No `dpkg-deb`, `rpmbuild`, package-manager dependencies or local VM
were installed for this assessment. [Debian Policy](https://www.debian.org/doc/debian-policy/ch-binary.html) · [Fedora packaging guidelines](https://docs.fedoraproject.org/en-US/packaging-guidelines/)

## Windows x64

Use the unsigned Windows x64 Setup EXE as a development candidate after
independent artifact authentication. Its graphical operation selector invokes
the existing trusted PowerShell intake without changing execution policy.
Install and Update detect an admitted Python Software Foundation interpreter
and check the native architecture and SQLite floor. A missing dependency stops
setup with an actionable diagnostic. The ZIP remains available for controlled
terminal intake on Windows PowerShell.

The Windows Apps entry is scoped to the current user. After install or update
it points to the retained verified maintenance script under Local AppData, so
removing the download does not remove access to uninstall. Settings opens a
confirmation dialog, then the owned lifecycle removes the application versions
and preserves project state, the shared runtime and unrelated files. Registry
registration and selection are separately reported if a write is refused.
[Windows Installer context](https://learn.microsoft.com/en-us/windows/win32/msi/installation-context)

Update and rollback reuse the existing C09 planner and approval. The NTFS
adapter replaces a private same-directory selector containing both the selected
configuration and the receipt in one operation. Prior wheels remain staged and
the application is checked again before switching. Reboot durability and Windows
Settings UI are separate acceptance tests. [Windows move semantics](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-movefileexw)

```powershell
.\Setup.ps1 -Action Preflight -Python C:\path\to\python.exe
.\Setup.ps1 -Action Install
.\Setup.ps1 -Action Update
.\Setup.ps1 -Action Rollback
```

The Installed Apps version describes the setup that registered the entry.
The lifecycle selector records the active application version after rollback.
If registration was interrupted or the entry changed, normal maintenance
preserves that entry. Explicit recovery with the retained `Uninstall.ps1`,
`-Action Uninstall -PayloadOnly -Gui`, confirms removal of the verified
application while preserving the entry for reconciliation.

The previous flat Windows candidate can be adopted by Update when its actual
owned application and the current runtime pass C09 admission. The maintenance
entry is retained outside the downloaded package. Hosted syntax, EXE
self-check and private NTFS state tests do not establish an interactive desktop
or clean installation qualification.


Hosted ZIP rehearsals on macOS Intel and Linux arm64 exercise installation,
one-time shell opt-in, forwarding to a test executable and standard removal.
They record NOT_RUN if the standard runner cannot retain the storage reserve.
A fixture command does not qualify native Codex trust or desktop first use.


## Physical qualification

Use the [Windows x64 procedure](physical-windows-qualification.md) for the EXE
and ZIP, the explicit PowerShell session opt-in, native project trust and the
included local-only diagnostic. Use the [clean macOS procedure](physical-macos-qualification.md)
for Finder and native Installer. Hosted lifecycle qualification does not
replace those operator journeys.
