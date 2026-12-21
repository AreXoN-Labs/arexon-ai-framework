#!/bin/sh
# Use after authenticating the entire distribution independently.
set -eu
umask 077
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
case "$(uname -s):$(uname -m)" in
    Linux:@TARGET_ARCH@) ;;
    *) printf '%s\n' 'Use the Linux kit that matches your architecture.' >&2; exit 2 ;;
esac
runtime=${AREXON_PYTHON:-}
if [ -z "$runtime" ]; then
    runtime=$(command -v python3) || {
        printf '%s\n' 'Python is unavailable. Select an admitted CPython interpreter with AREXON_PYTHON.' >&2
        exit 2
    }
fi
case "$runtime" in
    /*) ;;
    *) printf '%s\n' 'Select an admitted absolute Python executable with AREXON_PYTHON.' >&2; exit 2 ;;
esac
case "${1:-}" in
    install|update|rollback|uninstall|project|memory|dashboard|plain|automatic-codex) ;;
    *) printf '%s\n' 'Usage: ./setup.sh install|update|rollback|uninstall [options]' >&2; exit 2 ;;
esac
if [ "$#" -eq 1 ] && [ "$1" = install ] && [ -t 0 ]; then
    printf '%s' 'Enable automatic AreXoN integration for projects you trust in Codex? [y/N] '
    if read -r answer; then
        case "$answer" in y|Y|yes|YES) set -- "$@" --automatic-codex ;; esac
    fi
fi
exec "$runtime" -I -S -B "$root/adapter/tools/macos_delivery.py" "$@"
