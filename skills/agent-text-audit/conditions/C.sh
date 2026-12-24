#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
source "$here/strip_common.sh"
rm -rf .claude/rules
cp "${MINIMAL_CLAUDE_MD:-$here/C.CLAUDE.md}" CLAUDE.md
