#!/bin/bash
# Open one reminder issue for the first unticked backlog topic.
set -euo pipefail

topic=$(sed -n 's/^- \[ \] //p' BACKLOG.md | sed -n 1p)
if [ -z "$topic" ]; then
  echo "Backlog is empty"
  exit 0
fi

open=$(gh issue list --state open --label weekly-topic --json number --jq length)
if [ "$open" -gt 0 ]; then
  echo "A weekly topic is already open"
  exit 0
fi

gh label create weekly-topic --description "Next note to write" --force
gh issue create --title "This week: $topic" --label weekly-topic \
  --body "Next topic from BACKLOG.md. Tick it there in the commit that publishes the note, and run through SANITIZATION.md first."
