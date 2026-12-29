#!/usr/bin/env bash
# Make a new worktree able to run: packages from the lock files, settings from the example file, then one command as proof.
#   ready.sh <folder> [command]      for example: ready.sh ../shop-t2 "npm test -- --run cart"
# Real settings files are never copied: other companies' agents read this folder.
set -uo pipefail
dir=${1:?usage: ready.sh <folder> [command]}; proof=${2:-}
cd "$dir" || exit 2
fail() { echo "NOT READY: $*"; exit 1; }
did=0
while IFS= read -r lock; do
  part=$(dirname "$lock"); did=1; echo "packages: $lock"
  case $(basename "$lock") in
    uv.lock) (cd "$part" && uv sync -q) ;;
    package-lock.json) (cd "$part" && npm ci --no-audit --no-fund --loglevel=error) ;;
    pnpm-lock.yaml) (cd "$part" && pnpm install --frozen-lockfile --silent) ;;
    yarn.lock) (cd "$part" && yarn install --frozen-lockfile --silent) ;;
  esac || fail "installing from $lock"
done < <(git ls-files '*uv.lock' '*package-lock.json' '*pnpm-lock.yaml' '*yarn.lock')
[ $did = 1 ] || echo "packages: no lock file found, install them yourself"
while IFS= read -r example; do
  real=$(dirname "$example")/.env
  [ -e "$real" ] && continue
  git check-ignore -q "$real" || fail "$real is not ignored by git, so its copy could be committed"
  cp "$example" "$real"; echo "settings: $real from $(basename "$example")"
done < <(git ls-files '*.env.example' '*.env.sample' '*.env.template')
if [ -n "$proof" ]; then bash -c "$proof" || fail "$proof"; echo "READY: $proof passed"
else echo "installed, not proven: give a command that starts the app or runs one test"; fi
