#!/usr/bin/env bash
# Codex or Copilot as implementer, Codex or Gemini (agy) as reviewer. Windows Git Bash.
#   agents.sh implement <worktree> <spec.md> <out-prefix> [effort=medium] [model=gpt-6.3-astra]
#   agents.sh review <worktree> <base> <question.md> <out-file> [effort=high] [model=gpt-6.3-astra]
#   agents.sh usage
# model copilot or copilot:<model> uses the GitHub Copilot CLI (few monthly credits; it can reach the network)
set -uo pipefail
win() { command -v cygpath >/dev/null && cygpath -m "$1" || echo "$1"; }

case "${1:-}" in
implement)
  dir=$2 spec=$3 out=$4 effort=${5:-medium} model=${6:-gpt-6.3-astra}
  [ -d "$dir" ] && [ -s "$spec" ] || { echo "no worktree or empty spec"; exit 2; }
  # The sandbox has no network and cannot open uv's cache, so packages are installed here and uv must not sync inside.
  if [ -f "$dir/uv.lock" ] && [ ! -d "$dir/.venv" ]; then (cd "$dir" && uv sync -q) || exit 2; fi
  export UV_NO_SYNC=1 UV_NO_CACHE=1
  start=$(date +%s)
  if [[ $model == copilot* ]]; then
    pick=(); [[ $model == *:* ]] && pick=(--model "${model#*:}")
    (cd "$dir" && timeout 1700 copilot -s --no-ask-user --allow-all-tools --deny-tool 'shell(git push)' --deny-tool 'shell(git commit)' \
      "${pick[@]}" -p "Read the file $(win "$spec") and do what it says." --add-dir "$(win "$(dirname "$spec")")") > "$out.last" 2> "$out.err"
    code=$?
    echo "$model exit $code $(( $(date +%s) - start )) s" | tee "$out.res"
    git -C "$dir" status --short
    exit $code
  fi
  # --ignore-user-config also drops windows.sandbox; without it here the run is read-only.
  timeout 1700 codex exec --ignore-user-config -m "$model" -c model_reasoning_effort="$effort" \
    -c 'windows.sandbox="elevated"' -c 'approval_policy="never"' -s workspace-write \
    -C "$(win "$dir")" -o "$(win "$out.last")" --json - < "$spec" > "$out.jsonl" 2> "$out.err"
  code=$?
  echo "$model $effort exit $code $(( $(date +%s) - start )) s $(grep -o '"usage":{[^}]*}' "$out.jsonl" | tail -1)" | tee "$out.res"
  git -C "$dir" status --short
  exit $code ;;
review)
  dir=$2 base=$3 question=$4 out=$5 effort=${6:-high} model=${7:-gpt-6.3-astra}
  # implementers do not commit, so without this the diff leaves out the files they created
  git -C "$dir" add -N . || exit 2
  # from the fork point, or work merged into the base since then shows up as deleted
  base=$(git -C "$dir" merge-base "$base" HEAD) || exit 2
  prompt=$(cat "$question"; echo; echo "THE DIFF:"; git -C "$dir" diff "$base" -- .) || exit 2
  if [[ $model != gemini* ]]; then
    start=$(date +%s)
    printf '%s\n' "$prompt" | timeout 900 codex exec --ignore-user-config -m "$model" -c model_reasoning_effort="$effort" \
      -c 'windows.sandbox="elevated"' -c 'approval_policy="never"' -s read-only \
      -C "$(win "$dir")" -o "$(win "$out")" --json - > "$out.jsonl" 2> "$out.err"
    code=$?
    echo "$model $effort exit $code $(( $(date +%s) - start )) s, $(wc -w < "$out") words"
    exit $code
  fi
  model=${model%-*}-$effort
  # The prompt is one argument, and Windows allows about 32,000 characters for a command line.
  [ ${#prompt} -lt 30000 ] || { echo "prompt has ${#prompt} characters, limit 30000: split the diff"; exit 2; }
  start=$(date +%s)
  # An empty folder, so that the reviewer sees the prompt and nothing else.
  empty=$(mktemp -d); cd "$empty" || exit 2
  timeout 280 agy --mode plan --model "$model" --print-timeout 270s -p "$prompt" > "$out" 2>&1
  code=$?
  cd / && rmdir "$empty" 2>/dev/null
  echo "$model exit $code $(( $(date +%s) - start )) s, $(wc -w < "$out") words"
  exit $code ;;
usage)
  { echo '{"id":1,"method":"initialize","params":{"clientInfo":{"name":"cli","version":"1"}}}'; sleep 2
    echo '{"method":"initialized"}'; echo '{"id":2,"method":"account/rateLimits/read"}'; sleep 6
  } | timeout 25 codex app-server 2>/dev/null | grep '"id":2' | grep -oE '"(primary|secondary)":\{"usedPercent":[0-9]+' | sort -u \
    | sed 's/"primary":{"usedPercent":/codex 5-hour used %: /; s/"secondary":{"usedPercent":/codex week used %: /'
  timeout 40 agy usage ;;
*) sed -n '2,6p' "$0"; exit 2 ;;
esac
