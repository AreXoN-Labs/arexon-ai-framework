# Install AreXoN Lite on macOS arm64

The ZIP includes the Lite application, its library and four launcher commands.
It installs under your user account. The guided setup uses a pinned Python from
python.org with SQLite already included. If the required Python is missing,
macOS Installer may ask for an administrator. A compatible official framework
already installed is reused. An incompatible framework is left for its
administrator to resolve. The installer leaves independent Python versions and
Codex installations in place.

## Before you start

Use an Apple silicon Mac. Setup offers Lite on its own or Lite with optional
Codex integration. If Codex is available in the invoking process, setup reuses
it. If Codex is missing and you explicitly agree, setup downloads the pinned
OpenAI disk image, verifies its SHA-256, Developer ID and Apple notarization,
and installs the terminal binaries and required helpers into the private Lite
state. It leaves the optional voice resources out. The project manager uses
that copy only when the native client is unavailable. Sign in through Codex before
the first task. See the [official Codex guide](https://developers.openai.com/codex/cli/).

Obtain the release tag and the publisher's `allowed_signers` file from an
independent authenticated channel. The file identifies the approved key under the
principal `arexon-lite-release`. Place it at
`~/.config/arexon-lite/allowed_signers`. Use ordinary user-owned directories for `$HOME/.config/arexon-lite` and
protect them and the file from group and other writers. The release asset, its
sidecar and a key delivered solely by the same download do not establish
independent trust.
The repository publishes neither installer assets nor a publisher key in this
development stage.

## Install from a downloaded ZIP

Download `AreXoN-Lite-macOS-arm64.zip` from the exact GitHub Release. Use
the authenticated bootstrap described below to verify the whole archive
before opening it.

```sh
sh /path/to/verified/install_lite.sh RELEASE_TAG verify /path/to/AreXoN-Lite-macOS-arm64.zip
```

Extract the verified ZIP and open **INSTALL.command**. Choose a Codex project
folder or press Return to skip. If the Codex CLI is missing, choose whether to
download the verified terminal components. Setup prints the version, progress
and completion status. If asked to install Python, the command confirms
the original package's checksum and signature before showing the consent prompt.
Choose **Python Framework** only in the vendor's Customize screen, finish setup
and quit Installer. Follow macOS trust controls. A system or organization trust refusal stops that
attempt. Choose the independently authenticated Terminal intake below as a
separate installation route.

## Install or update from Terminal

After bootstrap verification, the following command fetches the exact matching
asset, checks the publisher signature and the ZIP digest, and starts intake.
Omit the project path to choose later. For an update, use `update` in place
of `install`.

```sh
sh /path/to/verified/install_lite.sh RELEASE_TAG install "$PWD"
```

To acquire the bootstrap itself from a future release, obtain the approved
release tag independently, then verify its detached signature before execution.
The first-time publisher setup above still applies. The following is one Terminal
command. Replace the placeholder tag.

```sh
( set -eu
  umask 077
  tag=RELEASE_TAG
  case "$(/usr/bin/uname -s):$(/usr/bin/uname -m)" in Darwin:arm64) ;; *) exit 2 ;; esac
  case "$tag" in ''|*[!A-Za-z0-9.+-]*) exit 2 ;; esac
  owner=$(/usr/bin/id -u)
  trust="$HOME/.config/arexon-lite/allowed_signers"
  for dir in "$HOME" "$HOME/.config" "$HOME/.config/arexon-lite"; do
    [ -d "$dir" ] && [ ! -L "$dir" ] || exit 2
    case "$(/usr/bin/stat -f '%u %Lp' "$dir")" in "$owner "[0-7][0145][0145]) ;; *) exit 2 ;; esac
  done
  [ -f "$trust" ] && [ ! -L "$trust" ] || exit 2
  case "$(/usr/bin/stat -f '%u %Lp' "$trust")" in "$owner "[0-7][0145][0145]) ;; *) exit 2 ;; esac
  base="https://github.com/AreXoN-Labs/arexon-ai-framework/releases/download/$tag"
  temp=$(/usr/bin/mktemp -d /private/tmp/arexon-bootstrap.XXXXXXXX)
  trap '/bin/rm -rf -- "$temp"' EXIT
  /bin/cp "$trust" "$temp/allowed_signers"
  for file in install_lite.sh install_lite.sh.sig; do
    /usr/bin/curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
      --connect-timeout 15 --max-time 60 --max-filesize 32768 --output "$temp/$file" "$base/$file"
  done
  /usr/bin/ssh-keygen -Y verify -f "$temp/allowed_signers" \
    -I arexon-lite-release -n arexon-lite-bootstrap-v1 -s "$temp/install_lite.sh.sig" \
    < "$temp/install_lite.sh"
  /bin/sh "$temp/install_lite.sh" "$tag" install "$PWD"
)
```

For a closed rehearsal, match the exact archive SHA-256 supplied through the
trusted test channel. A checksum inside the ZIP checks consistency after
verification. It cannot authenticate the publisher.

## First project and optional tools

Open **AreXoN Lite.command** under
`~/Library/Application Support/AreXoN Lite`. Choose **Enable a Codex project**
and confirm the exact directory. This uses a process-scoped profile. Start
registered projects from the manager. The ordinary Codex launcher remains
available with its original configuration.

The manager opens a registered project, lists profiles, refreshes the passive
Performance Dashboard, or opens native Codex. Memory is optional. It can
store and retrieve explicit facts with cited paths. The project workspace,
preferences, reports and memory belong to the user.

```sh
LITE="$HOME/Library/Application Support/AreXoN Lite/AreXoN Lite.command"
"$LITE" project list
"$LITE" project launch my-project --plain
"$LITE" memory my-project --source README.md remember /absolute/path/to/explicit-facts.json
"$LITE" memory my-project --source README.md search project
"$LITE" dashboard -- --since 2026-01-01
```

The facts file is a JSON array with objects containing `id`, `text`, and
`sources`. It can contain private information. The dashboard reads native Codex
logs locally and writes a single private report. Project memory stays on demand.

## Native setup and Intel candidate

The Finder setup commands use native dialogs for the install choice, optional
project and Codex choices, verified Python intake and rollback confirmation.
A Terminal window may show operation diagnostics when opening the command.
Terminal automation can pass explicit arguments without answering setup
questions in Terminal. Apple Installer still controls vendor installation and
any operating system approval.

A separate Intel archive and native staging package target x86-64. Intel reuses
a native Codex installation if available. Build and packaging checks do not
establish a native Intel lifecycle pass. The full clean macOS arm64 and Intel
trials remain NOT_RUN.

## Update, roll back and uninstall

Authenticate and extract the next ZIP, then use **UPDATE.command**. The current
application remains selected until the new version is admitted, its adapter
manifest matches and its CLI starts. An existing Codex process keeps its
configured optional tools. The manager obtains fresh project consent when a
changed version changes the project pin.

Use **ROLLBACK.command** to select the previous version while the update
receipt still describes it. Both payloads are retained. Before updating again
with the same archive, resolve the retained candidate through the owned lifecycle
or use a separately verified new archive. A changed bootstrap requires separately
verified migration. Keep interrupted targets and receipts for inspection.

Open **Uninstall AreXoN Lite.command** from the guided installation folder,
even after deleting the ZIP. **UNINSTALL.command** in an authenticated ZIP
opens the same confirmation flow. The uninstaller detects the selected version,
lists the application releases and asks for confirmation. Standard removal
keeps project configuration, cited memory and the dashboard for reinstallation.
Finish sessions using this Lite installation first. Independent Codex sessions
can continue.

For an explicit data purge, choose **Remove with data** and review the exact
file list in Terminal. Type the displayed confirmation in the second dialog.
Unknown memory files or unfinished memory operations prevent this mode. Native
Codex, native session history, Python, downloaded Codex components and files in
other projects stay outside its scope. The guided integration supplies MCP at
process launch. Removal clears the active selection and does not edit native
configuration files. For a version originally activated from the
exact production PKG staging folder, the dedicated command also previews removal
of that owned staging leaf. It checks the original file inventory and the
user-domain receipt, then moves the verified leaf to Trash and removes its
exact receipt. Edited, unrecorded or unverified staging is preserved. Cleanup uses the native
[exclusive rename operation](https://developer.apple.com/documentation/foundation/urlresourcekey/volumesupportsexclusiverenamingkey)
to avoid replacing an existing entry. The
dedicated uninstaller and shared runtime are separate.

The command reports removed files and any detected changes that were preserved.
Reinstall from an authenticated ZIP using the same user and state directory to
reuse retained data. The newly admitted version can require fresh project consent.

See THIRD-PARTY-NOTICES.md in the ZIP or the [delivery notices](https://github.com/AreXoN-Labs/arexon-ai-framework/blob/main/docs/legal/macos-lite-delivery-notices.md),
[PSF macOS runtime guide](https://docs.python.org/3.14/using/mac.html) and
[Apple's app trust guidance](https://support.apple.com/en-us/102445).
