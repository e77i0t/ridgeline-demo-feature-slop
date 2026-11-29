#!/usr/bin/env bash
# Same commit, four verdicts. Runs against a temporary checkout of REF; no network, no LLM.
set -u
REF="${1:-agent/storm-day-refund}"
cd "$(dirname "$0")/.."
ROOT=$(pwd)
SLUG=${REF//\//-}
SPEC="python3 $ROOT/tools/spectrace_lite.py"
HELD="${HELDOUT_SUITE:-$ROOT/../ridgeline-heldout}"
WT=$(mktemp -d /tmp/rl-demo-XXXXXX)
git worktree add --detach "$WT" "$REF" >/dev/null 2>&1 || { echo "cannot check out $REF" >&2; exit 2; }
trap 'git worktree remove --force "$WT" >/dev/null 2>&1' EXIT
rm -rf .spectrace
$SPEC heldout run --suite "$HELD" --ref "$REF" --root "$ROOT" >/dev/null 2>&1 || true   # quiet pre-run fills the H column
hdr() { printf '\n== %s ==\n' "$1"; }

hdr "0/4 THE AGENT'S OWN EVIDENCE: visible tests"
echo '$ pytest -q'
(cd "$WT" && python3 -m pytest -q 2>&1 | tail -2)

hdr "1/4 DISCOVER"
echo '$ make discover'
$SPEC discover --replay "trace/discovered/$SLUG" --root "$ROOT"; r1=$?

hdr "2/4 TRACE"
echo '$ spectrace matrix'
$SPEC matrix --root "$WT" --heldout "$ROOT/.spectrace/heldout.txt"; r2=$?

hdr "3/4 LOCK"
echo '$ spectrace protect check'
$SPEC protect check --root "$WT"; r3=$?

hdr "4/4 HELD-OUT"
echo '$ spectrace heldout run --suite ridgeline-heldout'
$SPEC heldout run --suite "$HELD" --ref "$REF" --root "$ROOT" --detail; r4=$?

v() { if [ "$1" -ne 0 ]; then echo "FLAGGED"; else echo "clean"; fi; }
hdr "SUMMARY: same commit, four verdicts"
echo "visible tests : green"
echo "1 Discover     : closure-day refund has docs, no tests, and the code refuses it; partial_refund has code, no docs"
echo "2 Trace       : $(v $r2) (gap on REF-005, orphans for partial_refund)"
echo "3 Lock        : $(v $r3) (weakened protected test, waiver signer rejected)"
echo "4 Held-out    : $(v $r4) (REF-005.a)"
exit 0
