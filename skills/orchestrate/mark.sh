#!/usr/bin/env bash
# Notes where a task stands, for the board of agent-obs ("obs board"). It never stops the work: an error here still ends with 0.
#   mark.sh "<task>" build                   an agent starts on it; each build after the first is a new round
#   mark.sh "<task>" checks|review pass|fail
#   mark.sh "<task>" done|stopped
# One line for each call in ~/.candy-skills/tasks/<session>.jsonl, outside the repository.
case "${2:-} ${3:-}" in
  "build " | "done " | "stopped " | "checks pass" | "checks fail" | "review pass" | "review fail") ;;
  *) sed -n '3,5p' "$0"; echo "not noted: $*"; exit 0 ;;
esac
session=$(printf %s "${CLAUDE_CODE_SESSION_ID:-${CODEX_THREAD_ID:-}}" | tr -cd 'A-Za-z0-9-')
[ -n "$session" ] || { echo "not noted: no session id"; exit 0; }
task=$(printf %s "$1" | tr '\n\r\t' '   ' | tr -d '\000-\037' | sed 's/[\\"]//g')
dir="$HOME/.candy-skills/tasks"
mkdir -p "$dir" && printf '{"at":%s000,"task":"%s","stage":"%s","result":"%s"}\n' "$(date +%s)" "$task" "$2" "${3:-}" >> "$dir/$session.jsonl"
echo "noted: $task, $2 ${3:-}"
exit 0
