#!/bin/sh
# Launch only after authenticating the distribution outside this archive.
set -eu
export LC_ALL=C
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
runtime=/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14
package="$root/python-3.14.11-macos11.pkg"
if [ "$(/usr/bin/uname -m)" != arm64 ]; then
    printf '%s\n' 'AreXoN Lite requires an Apple silicon Mac.' >&2
    exit 2
fi
if [ ! -x "$runtime" ]; then
    # Reserve 4 GiB for vendor expansion, installed files and rollback margin.
    # Check both destinations before opening the system installer.
    for volume_path in /Library "$HOME"; do
        available=$(/bin/df -Pk "$volume_path" | /usr/bin/awk 'NR == 2 {print $4}')
        case "$available" in ''|*[!0-9]*) exit 2 ;; esac
        [ "$available" -ge 35651584 ] || {
            printf '%s\n' 'The install must leave 30 GiB free after the vendor installation reserve.' >&2
            exit 2
        }
    done
    printf '%s\n' 'In Customize, select only Python Framework to avoid optional shell and system integration.'
    expected=ce89b7aaf6567e80fb08ff2e99626c5779ebf40cba81bcae477060a4b7eefbf9
    observed=$(/usr/bin/shasum -a 256 "$package")
    [ "${observed%% *}" = "$expected" ] || { printf '%s\n' 'The Python installer checksum differs.' >&2; exit 2; }
    /usr/sbin/pkgutil --check-signature "$package" | /usr/bin/grep -Fq 'Developer ID Installer: Python Software Foundation (BMM5U3QVKW)'
    /usr/sbin/spctl --assess --type install "$package"
    printf 'Open the verified Python Software Foundation installer now? [y/N] '
    IFS= read -r reply
    case "$reply" in
        y|Y) /usr/bin/open -W -a Installer "$package" ;;
        *) exit 0 ;;
    esac
    [ -x "$runtime" ] || { printf '%s\n' 'Python installation is incomplete. Reopen this command when it finishes.' >&2; exit 2; }
fi
if [ "$#" -eq 0 ]; then
    printf 'Install AreXoN Lite or update an existing installation? [install/update/N] '
    IFS= read -r action
    case "$action" in
        install|update) set -- "$action" ;;
        *) exit 0 ;;
    esac
fi
exec "$runtime" -I -S -B "$root/adapter/tools/macos_delivery.py" "$@"
