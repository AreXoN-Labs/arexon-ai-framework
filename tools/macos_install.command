#!/bin/sh
# Use only after authenticating the distribution outside this archive.
set -eu
umask 077
export LC_ALL=C
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
runtime=/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14
state="$HOME/Library/Application Support/AreXoN Lite"
package="$root/python-3.14.11-macos11.pkg"
architecture=$(/usr/bin/uname -m)
case "$(/usr/bin/uname -s):$architecture" in
    Darwin:arm64|Darwin:x86_64) ;;
    *) printf '%s\n' 'AreXoN Lite requires a supported macOS architecture.' >&2; exit 2 ;;
esac
target='@TARGET_ARCH@'
if [ "$architecture" != "$target" ]; then
    printf '%s\n' "This package targets $target. Use the matching macOS package." >&2
    exit 2
fi

confirm() {
    /usr/bin/osascript -e 'on run argv' \
        -e 'display dialog (item 1 of argv) with title "AreXoN Lite Setup" buttons {"Cancel", "Continue"} default button "Cancel" cancel button "Cancel"' \
        -e 'end run' "$1" >/dev/null
}

notice() {
    /usr/bin/osascript -e 'on run argv' \
        -e 'display dialog (item 1 of argv) with title "AreXoN Lite Setup" buttons {"OK"} default button "OK"' \
        -e 'end run' "$1" >/dev/null || true
}

choose_project() {
    /usr/bin/osascript -e 'on run' \
        -e 'return POSIX path of (choose folder with prompt "Choose a project folder for optional Codex support, or Cancel to skip project setup.")' \
        -e 'end run'
}

case "${0##*/}" in
    INSTALL.command) action=install ;;
    UPDATE.command) action=update ;;
    ROLLBACK.command) action=rollback ;;
    UNINSTALL.command) action=uninstall ;;
    *) printf '%s\n' 'Open the named setup command from the verified package.' >&2; exit 2 ;;
esac

verify_interpreter() {
    /usr/bin/codesign --verify --strict --all-architectures \
        '-R=anchor apple generic and certificate leaf[subject.OU] = "BMM5U3QVKW"' "$runtime" || {
        printf '%s\n' 'The installed Python interpreter does not match the PSF signature.' >&2
        exit 2
    }
}

if [ "$action" = rollback ] || [ "$action" = uninstall ]; then
    [ "$#" -eq 0 ] || exit 2
    if [ ! -x "$runtime" ] || [ ! -d "$state/versions" ]; then
        printf '%s\n' 'No guided AreXoN Lite installation was found for this user.' >&2
        exit 2
    fi
    if [ "$action" = uninstall ]; then
        verify_interpreter
        exec "$runtime" -I -S -B "$root/adapter/tools/macos_delivery.py" uninstall --interactive
    fi
    if confirm 'Restore the previous AreXoN Lite application? Project data and memory are kept.'; then
        verify_interpreter
        if "$runtime" -I -S -B "$root/adapter/tools/macos_delivery.py" rollback --confirm; then
            notice 'The previous application was restored.'
        else
            notice 'Rollback stopped. The operation details are in the setup window.'
            exit 2
        fi
    fi
    exit 0
fi

if [ "$action" = update ] && [ ! -f "$state/active.json" ]; then
    notice 'No active guided installation was found. Open INSTALL.command first.'
    exit 2
fi
interactive=yes
if [ "$#" -gt 0 ] || [ "${AREXON_SETUP_MODE:-}" = cli ]; then interactive=no; fi
if [ "$interactive" = yes ]; then
    confirm "Continue with the AreXoN Lite $action for this user?" || exit 0
    if [ "$action" = install ] && confirm 'Enable automatic AreXoN integration for projects you trust in Codex?'; then
        set -- "$@" --automatic-codex
    elif project=$(choose_project); then
        case "$project" in /*) set -- --project "$project" ;; *) exit 2 ;; esac
    fi
    if [ "$target" = arm64 ] && ! command -v codex >/dev/null 2>&1; then
        if confirm 'Download the verified optional OpenAI terminal components? Cancel skips the download.'; then
            set -- "$@" --with-codex
        fi
    fi
fi

check_space() {
    available=$(/bin/df -Pk "$1" | /usr/bin/awk 'NR == 2 {print $4}')
    case "$available" in ''|*[!0-9]*) exit 2 ;; esac
    [ "$available" -ge "$2" ] || {
        printf '%s\n' 'The install must leave 30 GiB free after its storage reserve.' >&2
        exit 2
    }
}
check_space "$HOME" 31588352
if [ ! -x "$runtime" ]; then
    check_space /Library 35651584
    printf '%s\n' 'Python 3.14.11 is required. macOS Installer may ask for an administrator.'
    printf '%s\n' 'Select only Python Framework in Customize to avoid optional shell and system integration.'
elif [ ! -f "$package" ]; then
    printf '%s\n' 'Checking the installed Python against the official PSF package.'
fi
if [ ! -f "$package" ]; then
    check_space /private/tmp 31588352
    download=$(/usr/bin/mktemp -d /private/tmp/arexon-psf.XXXXXXXX)
    trap '/bin/rm -rf -- "$download"' EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM
    package="$download/python-3.14.11-macos11.pkg"
    printf '%s\n' 'Downloading Python from python.org for signature verification.'
    /usr/bin/curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --connect-timeout 15 --max-time 240 --max-filesize 100000000 --output "$package" \
        'https://www.python.org/ftp/python/3.14.11/python-3.14.11-macos11.pkg'
fi
expected=ce89b7aaf6567e80fb08ff2e99626c5779ebf40cba81bcae477060a4b7eefbf9
observed=$(/usr/bin/shasum -a 256 "$package")
[ "${observed%% *}" = "$expected" ] || { printf '%s\n' 'The Python installer checksum differs.' >&2; exit 2; }
if [ ! -x "$runtime" ]; then
    /usr/sbin/pkgutil --check-signature "$package" | /usr/bin/grep -Fq 'Developer ID Installer: Python Software Foundation (BMM5U3QVKW)' || {
        printf '%s\n' 'The Python package signature could not be verified.' >&2; exit 2;
    }
    /usr/sbin/spctl --assess --type install "$package" || {
        printf '%s\n' 'macOS did not accept the Python package.' >&2; exit 2;
    }
    if confirm 'Open the verified Python installer? In Customize, choose Python Framework only. macOS Installer may ask for administrator approval.'; then
        /usr/bin/open -W -a Installer "$package"
    else
        exit 0
    fi
    if [ ! -x "$runtime" ]; then
        notice 'Python installation is incomplete. Reopen this command when it finishes.'
        exit 2
    fi
fi
verify_interpreter
if "$runtime" -I -S -B "$root/adapter/tools/macos_delivery.py" --runtime-package "$package" "$action" "$@"; then
    [ "$interactive" = no ] || notice "AreXoN Lite $action finished."
else
    [ "$interactive" = no ] || notice "AreXoN Lite $action stopped. The operation details are in the setup window."
    exit 2
fi
