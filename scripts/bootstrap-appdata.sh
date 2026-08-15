#!/bin/sh

set -eu

project_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
local_link="$project_root/.appdata"
legacy_database="$project_root/workflowy_flow.db"
icloud_documents_root=${ND_FLOWY_ICLOUD_DOCUMENTS_ROOT:-"${HOME}/Library/Mobile Documents/com~apple~CloudDocs/Documents"}
appdata_root="$icloud_documents_root/appdata"
target_directory="$appdata_root/nd-flowy"
dry_run=false

usage() {
    echo "Usage: $0 [--dry-run]"
}

fail() {
    echo "Appdata bootstrap refused: $1" >&2
    exit 1
}

if [ "${1-}" = "--dry-run" ]; then
    dry_run=true
    shift
fi

if [ "$#" -ne 0 ]; then
    usage >&2
    exit 2
fi

case "$icloud_documents_root" in
    /*) ;;
    *) fail "the iCloud Documents path is not absolute." ;;
esac

[ -d "$icloud_documents_root" ] || fail "the iCloud Documents directory does not exist."

if [ -L "$appdata_root" ]; then
    fail "the iCloud appdata directory is a symbolic link."
fi

if [ -e "$appdata_root" ] && [ ! -d "$appdata_root" ]; then
    fail "the iCloud appdata path is not a directory."
fi

if [ -e "$legacy_database" ] || [ -L "$legacy_database" ]; then
    fail "workflowy_flow.db exists. Move it only after a reviewed migration."
fi

if [ -L "$local_link" ]; then
    current_target=$(readlink "$local_link")
    [ "$current_target" = "$target_directory" ] || fail ".appdata links to a different target."
    [ -d "$target_directory" ] || fail "the appdata target is not a directory."
    echo "The appdata link is valid."
    exit 0
fi

[ ! -e "$local_link" ] || fail ".appdata exists and is not a symbolic link."

if [ -L "$target_directory" ]; then
    fail "the iCloud appdata target is a symbolic link."
fi

if [ -e "$target_directory" ] && [ ! -d "$target_directory" ]; then
    fail "the iCloud appdata target is not a directory."
fi

if [ "$dry_run" = true ]; then
    if [ -d "$target_directory" ]; then
        echo "The iCloud appdata target is valid."
    else
        echo "The live run will create the iCloud appdata target."
    fi
    echo "The live run will link .appdata to the iCloud appdata target."
    exit 0
fi

mkdir -p "$target_directory"
ln -s "$target_directory" "$local_link"

[ -L "$local_link" ] || fail "the .appdata link was not created."
[ "$(readlink "$local_link")" = "$target_directory" ] || fail "the .appdata link has an unexpected target."
[ -d "$local_link" ] || fail "the .appdata link does not resolve to a directory."

echo "The appdata link is ready."
