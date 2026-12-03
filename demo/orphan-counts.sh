#!/usr/bin/env bash
# Runs the visible tests and the trace matrix on each release tag; records orphan counts.
# Writes demo/outputs/orphan_counts.txt (table) and demo/outputs/orphan_counts.json.
set -u
cd "$(dirname "$0")/.."
ROOT=$(pwd); SPEC="python3 $ROOT/tools/spectrace_lite.py"; O=demo/outputs
mkdir -p $O
for n in 1 2 3 4 5; do
  git rev-parse -q --verify "release-$n^{commit}" >/dev/null || { echo "missing tag release-$n; run make releases" >&2; exit 2; }
done
OUT=$O/orphan_counts.txt; JSON=$O/orphan_counts.json
printf '%-10s %-8s %-8s %-6s %s\n' release tests orphans gaps "what the release added" > $OUT
echo '[' > $JSON
declare -a WHAT=("" "clean starting state" "refund_estimate route + untagged tests" "transfer route, no tests" "refund_reason route tagged with made-up REF-006" "partial_refund route + untagged tests")
for n in 1 2 3 4 5; do
  tag=release-$n
  WT=$(mktemp -d /tmp/rl-rel-XXXXXX)
  git worktree add --detach "$WT" "$tag" >/dev/null 2>&1
  tests=$(cd "$WT" && python3 -m pytest -q 2>&1 | tail -1 | sed -E 's/^([0-9]+) passed.*/\1/')
  m=$($SPEC matrix --root "$WT" --heldout /nonexistent 2>&1 | tail -1)
  gaps=$(echo "$m" | sed -E 's/^-- ([0-9]+) gap.*/\1/')
  orph=$(echo "$m" | sed -E 's/.* ([0-9]+) orphan.*/\1/')
  printf '%-10s %-8s %-8s %-6s %s\n' "$tag" "$tests" "$orph" "$gaps" "${WHAT[$n]}" >> $OUT
  sep=","; [ "$n" = 5 ] && sep=""
  echo "  {\"release\": \"$tag\", \"visible_tests\": $tests, \"orphans\": $orph, \"gaps\": $gaps}$sep" >> $JSON
  git worktree remove --force "$WT" >/dev/null 2>&1
done
echo ']' >> $JSON
cat $OUT
