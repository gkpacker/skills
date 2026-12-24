#!/usr/bin/env bash
# Lists Repo calls, Ecto.Query imports, and Repository/Queries aliases and calls, so data
# access outside the data layer can be found. Read-only.
# Usage, from anywhere in the project: find_data_access.sh [paths from the repository root...]
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

if (($#)); then roots=("$@"); else roots=(lib); fi
for root in "${roots[@]}"; do
  [ -e "$root" ] || { echo "path not found: $root" >&2; exit 66; }
done

start='(^|[^A-Za-z0-9_])'
status=0
grep -rnE --include='*.ex' --include='*.exs' --include='*.heex' \
  -e "${start}Repo\." \
  -e "${start}Ecto\.(Adapters\.SQL|Query)\." \
  -e "(import|require) Ecto\.Query" \
  -e "(alias|import|require) [A-Z][A-Za-z0-9_.]*(Repository|Queries|Repo)([^A-Za-z0-9_]|$)" \
  -e "${start}[A-Z][A-Za-z0-9_.]*Queries\." \
  -- "${roots[@]}" || status=$?

# grep exits 1 when nothing matches. Anything higher is a real error.
if ((status > 1)); then exit "$status"; fi
