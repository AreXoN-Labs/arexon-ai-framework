#!/bin/sh
# Use only after authenticating the distribution outside this archive.
set -eu
umask 077
export LC_ALL=C
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
runtime=/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14
state="$HOME/Library/Application Support/AreXoN Lite"
package="$root/python-3.14.11-macos11.pkg"
case "$(/usr/bin/uname -s):$(/usr/bin/uname -m)" in
    Darwin:arm64) ;;
    *) printf '%s\n' 'AreXoN Lite requires macOS on Apple silicon.' >&2; exit 2 ;;
esac
case "${0##*/}" in
    INSTALL.command) action=install ;;
    UPDATE.command) action=update ;;
    ROLLBACK.command) action=rollback ;;
    UNINSTALL.command) action=uninstall ;;
    *)
        printf '%s' 'Install or update AreXoN Lite? [install/update/N] '
        IFS= read -r action || exit 0
        case "$action" in install|update) ;; *) exit 0 ;; esac
        ;;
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
    printf 'Confirm %s of the owned application? Project data and memory are kept. [y/N] ' "$action"
    IFS= read -r reply || exit 0
    case "$reply" in
        y|Y)
            verify_interpreter
            exec "$runtime" -I -S -B "$root/adapter/tools/macos_delivery.py" "$action" --confirm
            ;;
        *) exit 0 ;;
    esac
fi

if [ "$action" = update ] && [ ! -f "$state/active.json" ]; then
    printf '%s\n' 'No active guided installation was found. Use INSTALL.command first.' >&2
    exit 2
fi
printf 'AreXoN Lite %s for the current macOS user.\n' "$action"
if [ "$#" -eq 0 ] && [ -t 0 ]; then
    printf '%s' 'Optional Codex project folder (absolute path, or Return to skip): '
    IFS= read -r project || exit 0
    if [ -n "$project" ]; then
        case "$project" in /*) set -- --project "$project" ;; *) printf '%s\n' 'Use an absolute project path.' >&2; exit 2 ;; esac
    fi
fi

if [ -t 0 ] && ! command -v codex >/dev/null 2>&1; then
    requested=no
    for option in "$@"; do
        if [ "$option" = --with-codex ]; then requested=yes; fi
    done
    if [ "$requested" = no ]; then
        printf '%s' 'Codex CLI was not found. Download verified OpenAI terminal components? [y/N] '
        IFS= read -r reply || reply=n
        case "$reply" in y|Y) set -- "$@" --with-codex ;; esac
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
    printf '%s' 'Open the verified Python installer? [y/N] '
    IFS= read -r reply || exit 0
    case "$reply" in
        y|Y) /usr/bin/open -W -a Installer "$package" ;;
        *) printf '%s\n' 'Setup ended without installing Python or AreXoN.'; exit 0 ;;
    esac
    [ -x "$runtime" ] || { printf '%s\n' 'Python installation is incomplete. Reopen this command when it finishes.' >&2; exit 2; }
fi
verify_interpreter
"$runtime" -I -S -B "$root/adapter/tools/macos_delivery.py" --runtime-package "$package" "$action" "$@"
