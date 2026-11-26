#!/usr/bin/env bash
# PreToolUse hook: agents may not edit CONTRACT.md or secret/credential files.
# CONTRACT changes need human approval (see CONTRACT.md, "Changing this file").
# Exit 2 blocks the tool call and shows the message to the agent.
PYTHON_BIN="python3"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  PYTHON_BIN="python"
fi

input="$(cat)"
path="$(printf '%s' "$input" | "$PYTHON_BIN" -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))' 2>/dev/null)"
case "$path" in
  *CONTRACT.md)
    echo "CONTRACT.md requires human approval. Do not edit it. Propose the change as a new entry in spec/decisions.md with Status: proposed, then stop and ask." >&2; exit 2 ;;
  *.env|*.env.*|*kaggle.json|*secrets*.json)
    case "$path" in *.env.example) exit 0 ;; esac
    echo "Never write secrets to tracked files. Ask the human where this credential should live outside git." >&2; exit 2 ;;
esac
exit 0
