#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
git checkout -q main
git branch -D agent/storm-day-refund >/dev/null 2>&1 || true
git worktree prune
rm -rf .spectrace
bash demo/make-agent-commit.sh
