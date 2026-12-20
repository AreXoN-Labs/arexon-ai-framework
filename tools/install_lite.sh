#!/bin/sh
# Obtain and authenticate this bootstrap and the allowed-signers file independently.
set -eu
umask 077
export LC_ALL=C

die() { printf 'AreXoN Lite: %s\n' "$*" >&2; exit 2; }
[ "$#" -ge 1 ] || die 'Usage: sh install_lite.sh RELEASE_TAG [install|update|verify [ZIP or project path]]'
tag=$1
shift
action=${1:-install}
if [ "$#" -gt 0 ]; then shift; fi
case "$action" in install|update|verify) ;; *) die 'Choose install, update or verify.' ;; esac
[ "$#" -le 1 ] || die 'Supply only one ZIP or project path.'
case "$tag" in ''|*[!A-Za-z0-9.+-]*) die 'The release tag contains an unsupported character.' ;; esac
printf '%s\n' "$tag" | /usr/bin/grep -Eq '^v[0-9]+\.[0-9]+\.[0-9]+([-+.][A-Za-z0-9.-]+|a[0-9]+)?$' ||
    die 'Use the exact published release tag, such as v0.1.0-alpha.4.'

case "$(/usr/bin/uname -s):$(/usr/bin/uname -m)" in
    Darwin:arm64) asset=AreXoN-Lite-macOS-arm64.zip ;;
    *) die 'This installer currently targets macOS arm64.' ;;
esac
for tool in /usr/bin/curl /usr/bin/ssh-keygen /usr/bin/shasum /usr/bin/ditto; do
    [ -x "$tool" ] || die "Required macOS tool is unavailable: $tool"
done
trust_dir="$HOME/.config/arexon-lite"
trust="$trust_dir/allowed_signers"
owner=$(/usr/bin/id -u)
for parent in "$HOME" "$HOME/.config" "$trust_dir"; do
    [ -d "$parent" ] && [ ! -L "$parent" ] ||
        die 'Set up the trusted publisher directory independently, using ordinary local directories.'
    trust_info=$(/usr/bin/stat -f '%u %Lp' "$parent")
    case "$trust_info" in
        "$owner "[0-7][0145][0145]) ;;
        *) die 'The trusted publisher directory must be protected from other writers.' ;;
    esac
done
[ -f "$trust" ] && [ -r "$trust" ] && [ ! -L "$trust" ] ||
    die 'Set up the trusted publisher allowed_signers file from an independent channel first.'
trust_info=$(/usr/bin/stat -f '%u %Lp' "$trust")
case "$trust_info" in
    "$owner "[0-7][0145][0145]) ;;
    *) die 'The trusted publisher file must be owned by this user and protected from other writers.' ;;
esac
available=$(/bin/df -Pk /private/tmp | /usr/bin/awk 'NR == 2 {print $4}')
case "$available" in ''|*[!0-9]*) die 'Could not verify available storage.' ;; esac
[ "$available" -ge 32128000 ] || die 'Download and extraction must leave at least 30 GiB free.'
tmp=$(/usr/bin/mktemp -d /private/tmp/arexon-download.XXXXXXXX)
trap '/bin/rm -rf -- "$tmp"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
/bin/cp "$trust" "$tmp/allowed_signers"
base="https://github.com/AreXoN-Labs/arexon-ai-framework/releases/download/$tag"
download() {
    /usr/bin/curl -q --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
        --connect-timeout 15 --max-time 240 --max-filesize "$2" --output "$tmp/$1" "$base/$1"
}
printf 'Verifying the publisher manifest for %s (%s).\n' "$tag" "$asset"
download "$asset.sha256" 4096
download "$asset.sha256.sig" 8192
/usr/bin/ssh-keygen -Y verify -f "$tmp/allowed_signers" -I arexon-lite-release -n arexon-lite-release-v1 \
    -s "$tmp/$asset.sha256.sig" < "$tmp/$asset.sha256" || die 'Publisher signature verification failed.'
pin=$(/usr/bin/awk -v wanted_tag="$tag" -v wanted_asset="$asset" '
    NR == 1 { good_tag = ($0 == "release " wanted_tag) }
    NR == 2 && length($1) == 64 && $1 !~ /[^0-9a-f]/ && $0 == $1 "  " wanted_asset { digest = $1 }
    END { if (NR != 2 || !good_tag || !digest) exit 2; print digest }
' "$tmp/$asset.sha256") || die 'The signed manifest does not describe this release and target.'
if [ "$action" = verify ]; then
    [ "$#" -eq 1 ] || die 'Supply the local ZIP path to verify.'
    archive=$1
else
    printf 'Downloading %s from GitHub Releases.\n' "$asset"
    download "$asset" 134217728
    archive="$tmp/$asset"
fi
[ -f "$archive" ] && [ ! -L "$archive" ] || die 'The ZIP must be an ordinary local file.'
observed=$(/usr/bin/shasum -a 256 < "$archive")
[ "${observed%% *}" = "$pin" ] || die 'The archive SHA-256 differs.'
printf '%s\n' 'Archive signature and SHA-256 verified.'
[ "$action" != verify ] || exit 0
/usr/bin/ditto -x -k "$archive" "$tmp/release"
export AREXON_SETUP_MODE=cli
case "$action" in install) command=INSTALL.command ;; update) command=UPDATE.command ;; esac
entry="$tmp/release/AreXoN Lite macOS arm64/$command"
[ -f "$entry" ] && [ ! -L "$entry" ] || die 'The authenticated archive lacks its launcher.'
if [ "$#" -eq 1 ]; then
    case "$1" in /*) set -- --project "$1" ;; *) die 'Use an absolute project path.' ;; esac
fi
/bin/sh "$entry" "$@"
