#!/bin/sh

set -eu

project_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
target_file="$project_root/mise.local.toml"
template_file="$project_root/config/mise.local.toml.tpl"
dry_run=false

usage() {
    echo "Usage: $0 [--dry-run]"
}

fail() {
    echo "Secret bootstrap refused: $1" >&2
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

[ -f "$template_file" ] || fail "the tracked 1Password template is missing."
git -C "$project_root" check-ignore -q mise.local.toml || fail "mise.local.toml is not ignored by Git."

if [ -L "$target_file" ]; then
    fail "mise.local.toml is a symbolic link."
fi

if [ -e "$target_file" ]; then
    python3 -c 'import sys, tomllib
p = sys.argv[1]
with open(p, "rb") as stream:
    entry = tomllib.load(stream).get("env", {}).get("WF_API_KEY")
value = entry.get("value") if isinstance(entry, dict) else entry
if not isinstance(value, str) or not value or value.startswith("op://"):
    raise SystemExit(1)' "$target_file" || fail "mise.local.toml does not contain WF_API_KEY."
    if [ "$dry_run" = false ]; then
        chmod 600 "$target_file"
    fi
    echo "Secret bootstrap is already complete."
    exit 0
fi

if [ "$dry_run" = true ]; then
    echo "Secret bootstrap can create the ignored mise.local.toml."
    echo "The live run will read the tracked 1Password reference."
    exit 0
fi

command -v op >/dev/null 2>&1 || fail "the 1Password CLI is not installed."

temporary_file=$(mktemp "${TMPDIR:-/tmp}/nd-flowy-mise-local.XXXXXX")
trap 'rm -f "$temporary_file"' EXIT HUP INT TERM
chmod 600 "$temporary_file"

if ! op inject --in-file "$template_file" --out-file "$temporary_file" --force >/dev/null; then
    fail "1Password could not resolve the secret reference."
fi

python3 -c 'import sys, tomllib
p = sys.argv[1]
with open(p, "rb") as stream:
    entry = tomllib.load(stream).get("env", {}).get("WF_API_KEY")
value = entry.get("value") if isinstance(entry, dict) else entry
if not isinstance(value, str) or not value or value.startswith("op://"):
    raise SystemExit(1)' "$temporary_file" || fail "1Password did not return a valid WF_API_KEY value."

mv "$temporary_file" "$target_file"
trap - EXIT HUP INT TERM
chmod 600 "$target_file"
echo "Secret bootstrap created the ignored mise.local.toml."
