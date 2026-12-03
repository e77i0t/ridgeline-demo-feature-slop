#!/usr/bin/env bash
# Captures the real output the slides quote into demo/outputs/. Run after make demo-reset.
set -u
cd "$(dirname "$0")/.."
ROOT=$(pwd); REF=${1:-agent/storm-day-refund}; SLUG=${REF//\//-}
SPEC="python3 $ROOT/tools/spectrace_lite.py"; O=demo/outputs
HELD="${HELDOUT_SUITE:-$ROOT/../ridgeline-heldout}"
[ -d "$HELD/tests" ] || { echo "held-out suite not found at $HELD; outputs left unchanged" >&2; exit 3; }
TARGET=$REF
git rev-parse -q --verify "$TARGET^{commit}" >/dev/null || TARGET="origin/$REF"
WT=$(mktemp -d /tmp/rl-cap-XXXXXX)
git worktree add --detach "$WT" "$TARGET" >/dev/null 2>&1 || { echo "cannot check out $REF" >&2; exit 2; }
trap 'git worktree remove --force "$WT" >/dev/null 2>&1' EXIT
rm -rf .spectrace
$SPEC heldout run --suite "$HELD" --ref "$TARGET" --root "$ROOT" --detail > $O/heldout.txt
(cd "$WT" && python3 -m pytest -q 2>&1 | tail -2) > $O/slide02_pytest.txt
$SPEC discover --replay "trace/discovered/$SLUG" --root "$ROOT" > $O/slide08_discover.txt
$SPEC matrix --root "$WT" --heldout "$ROOT/.spectrace/heldout.txt" > $O/slide09_matrix.txt
$SPEC protect check --root "$WT" > $O/slide13_protect_check.txt
git show talk3-start:openspec/specs/refunds/spec.md | awk '/^### Requirement: REF-003/{f=1} /^### Requirement: REF-004/{f=0} f' > $O/slide11_spec_REF-003.txt
git show talk3-start:tests/features/refunds.feature | awk '/@REF-003/{f=1} /@REF-005/{f=0} f' > $O/slide11_feature_REF-003.b.txt
git show talk3-start:openspec/protected.lock | awk '/^REF-003.b/{f=1} f' > $O/slide13_protected.lock.txt
git show "$TARGET":openspec/changes/storm-day-refund/protected-changes.yaml > $O/slide13_waiver.yaml
bash demo/run-demo.sh "$REF" > $O/full-demo.txt 2>&1
echo "captured into $O: $(ls $O | wc -l) files"
