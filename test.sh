#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root=$(mktemp -d)
trap 'rm -rf -- "$root"' EXIT
python3 install.py --home "$root"
python3 install.py --home "$root"
python3 install.py --home "$root" --verify
skills="$root/.agents/skills"
python3 -B "$skills/ui-ux-pro-max/scripts/search.py" navigation --domain ux -n 1
node "$skills/archify/bin/archify.mjs" --help > /dev/null
echo 'local edit' >> "$skills/quality-expert/SKILL.md"
if python3 install.py --home "$root" > "$root/check.log" 2>&1; then
  echo "Expected a conflict" >&2
  exit 1
fi
grep -q 'Conflicting package' "$root/check.log"
grep -qx 'local edit' "$skills/quality-expert/SKILL.md"
echo 'Restore, rerun and conflict checks passed.'
