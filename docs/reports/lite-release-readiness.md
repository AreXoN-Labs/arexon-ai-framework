# Lite release-readiness evidence

The scope is the first public Lite release built on the existing local a10
architecture. The installer evidence uses the development artifacts from
[PR #41](https://github.com/AreXoN-Labs/arexon-ai-framework/pull/41). Their Git
revisions and checksums identify the test artifacts. They are unsigned
qualification candidates and are not an official release.

| Area | Status | Evidence and remaining scope |
| --- | --- | --- |
| Installer artifacts | PARTIAL | The five ZIPs, two PKGs and one Windows EXE were verified against their recorded checksums. Every wheel has the same 840 distinct catalog IDs. Each expanded PKG wheel matches its ZIP wheel, and the Windows EXE contains the exact verified ZIP. |
| macOS arm64 | PARTIAL | The existing ZIP passed startup, local MCP negotiation and support, standard removal with data preserved, reinstall, rejection of a stale removal confirmation, and removal limited to owned artifacts in an isolated user directory. The test reused the retained CPython. Clean-system graphical install and uninstall remain NOT_RUN. |
| macOS Intel | NOT_RUN | PKG and ZIP inventories verified. Native runtime, client and full graphical lifecycle need an Intel environment. |
| Windows x64 | PARTIAL | [Hosted NTFS lifecycle](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/50688824686/job/156411055799) passed install, guarded update, rollback and standard removal with user data preserved. Interactive Windows Settings and complete data-removal qualification remain NOT_RUN. The installer reports missing or unsuitable Python/SQLite. Automatic provisioning is not implemented for this candidate. |
| Linux x64 | PARTIAL | [Hosted ZIP intake](https://github.com/AreXoN-Labs/arexon-ai-framework/actions/runs/50689423321/job/156412981334) passed install and retained standard uninstaller with data preserved. Native client, update/rollback and complete removal were not independently exercised in that run. |
| Linux arm64 | NOT_RUN | ZIP integrity and architecture identifier verified. Native lifecycle needs an arm64 environment. |
| Project support | PARTIAL | Existing local pilot status and passive native usage were inspected without activating other profiles. Support remains optional. Explicit memory and project-scoped approval are described in the [user guides](../user-guide/usage.md), with no new activation required for the release checks. |
| Dashboard | PASS for local generation | The retained a10 launcher produced private HTML from bounded real native logs into a separate destination. Coverage stayed PARTIAL. Cached input remains a subset of input, auxiliary sessions are separate, and unknown values retain their own representation. |
| Benchmark preparation | PASS for offline intake | The [protocol](../planning/lite-pre-release-benchmark.md) defines seven cases, 21 treatment slots and 24 primary sessions. Native log collection and automated checks over independently supplied facts passed inert tests. The [three-arm pilot](lite-three-arm-pilot.md) ran and remains PARTIAL after a cancelled Lite MCP request. The full model comparison is NOT_RUN. |
| Public release | BLOCKED | The public publisher identity, detached artifact authentication and clean-system workflow are separate gates. The release channel requires owner approval. |

## Observed performance

On the retained CPython 3.14.11 MacBook, the same two-day scope admitted 326
native session headers before and after bounded date discovery. Directory scans
fell from 123 to 4, with 326 log opens in both versions. Seven header-only runs
at each revision gave median wall times of 3.174 s and 3.053 s, and median CPU
times of 3.124 s and 3.042 s. These warm local observations support the directory
work reduction. They do not establish end-to-end speed or token savings. Full
rendering collects separately and active session counters can advance between
runs.

Three isolated starts from the verified macOS arm64 ZIP had a median startup of
0.894 s. For the specific synthetic task in each tier, the median read-only
support invocation was 1.091 s (LIGHT, 12,901 bytes, nine instructions), 1.057 s
(SMART, 11,173 bytes, eight instructions), and 1.091 s (DEEP, 12,929 bytes,
nine instructions). These measurements include startup and admission. Context
length follows the task and mandatory instructions; tier cost is not a fixed
ordering. A separate local MCP process negotiated and returned support in
1.078 s. No model was started. SQLite 3.54.0 was present. A small isolated query
and process peak RSS were measured privately and do not establish memory or
SQLite performance across projects.

## Remaining release gates

See the [distribution checklist](../planning/lite-public-delivery.md) and the
[platform installation guide](../user-guide/portable-lite-delivery.md). Select
which platforms to offer according to their exact evidence. Before publication,
verify signed manifests and the selected trust anchor, actual dependency and
Codex discovery in clean hosts, uninstall and rollback coverage, and the first
native client session. Keep missing platform trials labelled NOT_RUN. Separate
approval is required for model sessions and for the official tag and release.
