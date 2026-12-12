#!/usr/bin/env bash
# install_skills.sh <target-skills-dir>
# Copies every skills/<slug>/ folder into your agent's skills directory.
# Examples:
#   ./scripts/install_skills.sh ~/.claude/skills        # Claude Code (user level)
#   ./scripts/install_skills.sh .cursor/skills          # Cursor (project level; check your Cursor version's docs)
#   ./scripts/install_skills.sh ./my-agent/skills       # any agent that reads SKILL.md folders
set -euo pipefail
TARGET="${1:?usage: install_skills.sh <target-skills-dir>}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$TARGET"
for d in "$HERE"/skills/*/; do
  slug="$(basename "$d")"
  rm -rf "$TARGET/$slug"
  cp -R "$d" "$TARGET/$slug"
  echo "installed $slug -> $TARGET/$slug"
done
echo "Done. Skills reference scripts as skills/<slug>/scripts/... and pipeline/...; keep this repo checked out and run commands from its root."
