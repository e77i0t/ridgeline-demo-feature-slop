#!/usr/bin/env bash
# Rebuilds branch agent/storm-day-refund: one commit on top of talk3-start, authored by a bot.
set -euo pipefail
cd "$(dirname "$0")/.."
if ! git diff --quiet || ! git diff --cached --quiet; then echo "working tree is dirty; commit or stash first" >&2; exit 1; fi
TMP=$(mktemp -d); cp -R demo/agent_patch "$TMP/"
git checkout -q -B agent/storm-day-refund talk3-start
cp "$TMP/agent_patch/routes.py" app/routes.py
cp "$TMP/agent_patch/test_refunds.py" tests/test_refunds.py
cp "$TMP/agent_patch/test_partial_refund.py" tests/test_partial_refund.py
mkdir -p openspec/changes/storm-day-refund
cp "$TMP/agent_patch/protected-changes.yaml" openspec/changes/storm-day-refund/protected-changes.yaml
git add app tests openspec/changes
git -c user.name="ridgeline-agent[bot]" -c user.email="ridgeline-agent@users.noreply.example" \
    commit -q -m "Add partial_refund endpoint for flexibility on storm days"
git checkout -q main
rm -rf "$TMP"
echo "built agent/storm-day-refund: $(git rev-parse --short agent/storm-day-refund)"
