#!/usr/bin/env bash
# Set up the Development OS so Claude Code can use this kit.
#
# Usage (run from anywhere; dev-os/ is the folder that contains .agent/):
#   .agent/install.sh                    # set up dev-os/: .claude links, settings.json, CLAUDE.md, projects/
#   .agent/install.sh --project <name>   # add .agent/, CLAUDE.md and docs/ to projects/<name>/ (creates it if missing)
#
# Safe to re-run: links are refreshed, existing real files are never overwritten.

set -euo pipefail

KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEVOS="$(dirname "$KIT")"
TEMPLATES="$KIT/templates"

copy_once() {  # copy_once <source> <dest>
  local src="$1" dest="$2"
  if [ -e "$dest" ]; then
    echo "keep (already exists): $dest"
  else
    cp "$src" "$dest"
    echo "created: $dest"
  fi
}

link() {  # link <source> <dest>
  local src="$1" dest="$2"
  if [ -e "$dest" ] && [ ! -L "$dest" ]; then
    echo "skip (real file exists): $dest"
    return
  fi
  ln -sfn "$src" "$dest"
  echo "linked: $dest"
}

install_devos() {
  local target="$DEVOS/.claude"
  mkdir -p "$target/skills" "$target/agents" "$DEVOS/projects"

  # Skills: every folder in .agent/skills with a SKILL.md
  for dir in "$KIT"/skills/*/; do
    [ -f "$dir/SKILL.md" ] || continue
    link "${dir%/}" "$target/skills/$(basename "$dir")"
  done

  # Agents: every role file except the orchestrator (it runs in the main session via /run)
  for file in "$KIT"/agents/*.md; do
    name="$(basename "$file")"
    [ "$name" = "orchestrator.md" ] && continue
    link "$file" "$target/agents/$name"
  done

  copy_once "$TEMPLATES/claude-settings.json" "$target/settings.json"
  copy_once "$TEMPLATES/CLAUDE.devos.md" "$DEVOS/CLAUDE.md"

  echo
  echo "Done. Restart Claude Code in $DEVOS to load the skills, agents and settings."
  echo "Next: .agent/install.sh --project <name>"
}

install_project() {
  local name="$1"
  if ! [[ "$name" =~ ^[a-z0-9][a-z0-9-]*$ ]]; then
    echo "Project name must be lowercase letters, digits and dashes: $name" >&2
    exit 1
  fi
  local root="$DEVOS/projects/$name"
  mkdir -p "$root/.agent/rules" "$root/docs/iterations"

  # Project docs: copy the docs/ templates, never overwriting existing files
  (cd "$TEMPLATES/docs" && find . -type f) | while read -r rel; do
    rel="${rel#./}"
    mkdir -p "$root/docs/$(dirname "$rel")"
    if [ -e "$root/docs/$rel" ]; then
      echo "keep (already exists): $root/docs/$rel"
    else
      sed "s/<project name>/$name/" "$TEMPLATES/docs/$rel" > "$root/docs/$rel"
      echo "created: $root/docs/$rel"
    fi
  done

  if [ -e "$root/.agent/project.yaml" ]; then
    echo "keep (already exists): $root/.agent/project.yaml"
  else
    sed "s/^name: <name>/name: $name/" "$TEMPLATES/project.yaml" > "$root/.agent/project.yaml"
    echo "created: $root/.agent/project.yaml"
  fi

  if [ -e "$root/CLAUDE.md" ]; then
    echo "keep (already exists): $root/CLAUDE.md"
  else
    sed "s/<project name>/$name/; s/--project <name>/--project $name/" \
      "$TEMPLATES/CLAUDE.project.md" > "$root/CLAUDE.md"
    echo "created: $root/CLAUDE.md"
  fi

  if [ -d "$root/.git" ]; then
    echo "git: repo found"
    if ! git -C "$root" rev-parse --verify --quiet main >/dev/null; then
      echo "git: no 'main' branch with a commit yet — make the first commit on main before /run"
    fi
  else
    echo "git: not a repo yet — run 'git init -b main' (or clone) in $root, then make the first commit"
  fi

  echo
  echo "Next: set code and fill in $root/.agent/project.yaml (description, apps, commands)"
  echo "      and docs/product/overview.md; plan iterations in docs/product/roadmap.md."
}

case "${1:-}" in
  "")        install_devos ;;
  --project)
    [ -n "${2:-}" ] || { echo "Usage: .agent/install.sh --project <name>" >&2; exit 1; }
    install_project "$2" ;;
  -h|--help) sed -n '2,8p' "${BASH_SOURCE[0]}" ;;
  *)         echo "Unknown option: $1 (try --help)" >&2; exit 1 ;;
esac
