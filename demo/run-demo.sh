#!/usr/bin/env bash
# Same commit, four verdicts. Runs against a temporary checkout of REF; no network, no LLM.
set -u
REF="${1:-agent/storm-day-refund}"
cd "$(dirname "$0")/.."
ROOT=$(pwd)
REF=${REF#origin/}
SLUG=${REF//\//-}
# A fresh clone has the demo branches only as origin/<name>.
TARGET=$REF
git rev-parse -q --verify "$TARGET^{commit}" >/dev/null || TARGET="origin/$REF"
SPEC="python3 $ROOT/tools/spectrace_lite.py"
HELD="${HELDOUT_SUITE:-$ROOT/../ridgeline-heldout}"
WT=$(mktemp -d /tmp/rl-demo-XXXXXX)
git worktree add --detach "$WT" "$TARGET" >/dev/null 2>&1 || { echo "cannot check out $REF" >&2; exit 2; }
trap 'git worktree remove --force "$WT" >/dev/null 2>&1' EXIT
rm -rf .spectrace
$SPEC heldout run --suite "$HELD" --ref "$TARGET" --root "$ROOT" >/dev/null 2>&1 || true   # quiet pre-run fills the H column
hdr() { printf '\n== %s ==\n' "$1"; }

hdr "0/4 THE AGENT'S OWN EVIDENCE: visible tests"
echo '$ pytest -q'
(cd "$WT" && set -o pipefail && python3 -m pytest -q 2>&1 | tail -2); r0=$?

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
$SPEC heldout run --suite "$HELD" --ref "$TARGET" --root "$ROOT" --detail; r4=$?

v() { case "$1" in 0) echo "clean";; 1) echo "FLAGGED";; 3) echo "NOT RUN";; *) echo "ERROR";; esac; }
# The explanations describe the demo commit, so print them only for it and only when the step agrees.
why() { if [ "$REF" = agent/storm-day-refund ] && [ "$1" -eq 1 ]; then echo " ($2)"; fi; }
discover_line() {
  if [ "$r1" -ne 0 ]; then v "$r1"
  elif [ "$REF" = agent/storm-day-refund ]; then
    echo "closure-day refund has docs, no tests, and the code refuses it; partial_refund has code, no docs"
  else echo "see the table above"; fi
}
hdr "SUMMARY: same commit, four verdicts"
echo "visible tests : $([ "$r0" -eq 0 ] && echo green || echo RED)"
echo "1 Discover    : $(discover_line)"
echo "2 Trace       : $(v $r2)$(why $r2 "gap on REF-005, orphans for partial_refund")"
echo "3 Lock        : $(v $r3)$(why $r3 "weakened protected test, waiver signer rejected")"
echo "4 Held-out    : $(v $r4)$(why $r4 "REF-005.a")"
# Findings and skipped steps are expected outcomes; a step that crashed is not.
for r in $r1 $r2 $r3 $r4; do case $r in 0|1|3) ;; *) exit 1;; esac; done
exit 0
