#!/bin/bash
# Installs the slack-wait skill for Claude Code and saves your Slack user token.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.claude/skills/slack-wait"
TOKEN_FILE="$HOME/.claude/slack-wait.token"

command -v python3 >/dev/null || { echo "python3 is required (macOS: xcode-select --install)"; exit 1; }
if [ "$SRC" != "$(cd "$DEST" 2>/dev/null && pwd || true)" ]; then
  mkdir -p "$DEST"
  cp "$SRC/SKILL.md" "$SRC/wait_reply.py" "$DEST/"
fi
echo "Skill installed in $DEST"

if [ -s "$TOKEN_FILE" ]; then
  echo "Token already saved in $TOKEN_FILE (delete it and re-run to replace it)."
elif [ -n "${SLACK_WAIT_TOKEN:-}" ]; then
  echo "SLACK_WAIT_TOKEN is set in your environment, no token file needed."
else
  read -r -s -p "Paste your Slack User OAuth Token (xoxp-...): " TOKEN; echo
  case "$TOKEN" in xoxp-*) ;; *) echo "That doesn't look like a user token (xoxp-...). Nothing saved."; exit 1;; esac
  (umask 077; printf '%s\n' "$TOKEN" > "$TOKEN_FILE")
  echo "Token saved to $TOKEN_FILE (readable only by you)"
fi
echo "Done. Start a new Claude Code session to pick up the skill."
