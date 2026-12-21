# Graphical qualification on clean macOS

Status **NOT_RUN** for this procedure. Run separately on a clean macOS
test host or a separately provisioned test OS. Test arm64 and Intel with
their matching PKGs. Record architecture and macOS version. Leave at least
30 GiB after staging, installing and accounting for rollback. Use a separate
test installation from any established AreXoN environment.

1. Verify the exact candidate against the independent SHA-256 list using
   shasum -a 256 on the downloaded file. Record checksum, build revision and
   whether the test is for unsigned intake or publisher qualification.
   Independently inspect the package using pkgutil --expand-full into a
   fresh scratch path and installer -dominfo -pkg on the package. The package
   should name the current-user home domain only, match the target architecture,
   omit installation scripts, and match the reviewed setup inventory.
2. Open the PKG from Finder to exercise Installer. Follow native platform
   prompts. Keep Gatekeeper and the system security settings in force. If
   the unsigned candidate is refused, record **BLOCKED** and retain the
   message without private information.
3. Verify that only the expected setup directory under the current home was
   created. This PKG stages setup. Follow the indicated INSTALL.command
   to exercise the guided application intake separately. Use the instructions
   for the pinned Python vendor package if the verified runtime is absent.
   Verify the installed version, resource inventory of 840, and native
   Codex startup in a disposable project. Choose native trust only if
   appropriate. Record baseline and accepted/declined optional integration.
   No assistant turn is needed.
4. With test sessions closed, verify update and rollback using two admitted
   versions and the guided entries. Verify removal using the retained
   management entry. Check removal of owned staging and receipts where
   applicable, and preservation of local project data and unrelated settings.
5. Record each step and its observed outcome separately. Include the
   architectural match, exact hashes, native prompts, successful stage,
   application launch and cleanup results. Mark omitted tests **NOT_RUN**.
   Avoid private file names, identifiers and screenshots containing user data.

Archive structure checks, hosted portable ZIP lifecycle rehearsals, valid
publisher authentication and a clean graphical user journey are separate
qualification evidence.
