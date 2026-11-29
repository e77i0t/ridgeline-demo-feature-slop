# ridgeline-demo

Demo repo for the talk **"Feature Slop" & Green Checks That Lie** (slide 14, five minutes, terminal only).
*Same commit, four verdicts.* One agent commit passes every visible test; Discover, Trace, Lock and
Held-out each catch something the tests missed.

Ridgeline Pass is a fictional ski resort. IDs use the `REF-` scheme with letter-suffixed scenarios
(`REF-003.b`). The storm-day refund rule is `REF-005` / `REF-005.a`.

## Branches and tags
- `talk3-start`: the starting state. `REF-005` is in the spec; there is no test and no code for it.
- `main`: the starting state plus the demo tooling (this directory's `tools/`, `demo/`, `trace/`).
- `agent/storm-day-refund`: one commit by `ridgeline-agent[bot]`, rebuilt by `demo/make-agent-commit.sh`.
  It adds `POST /tickets/{id}/partial_refund` (not in `openspec/surface.yaml`), three untagged
  `test_partial_refund_*` tests, weakens `test_47_hours_is_refused` to `status in (200, 409)`, and adds a
  waiver whose `approved_by` is the bot. Closure-day refunds still return 409.

## Run
```
make demo REF=agent/storm-day-refund   # pytest, discover, matrix, protect check, held-out, summary
make demo-reset                        # rebuild the agent branch from talk3-start
bash demo/capture-outputs.sh           # refresh demo/outputs/ (the real text the slides quote)
```
No network and no LLM at demo time. `make discover` replays cached results from
`trace/discovered/<ref>/inventory.json`. Runs in about a second and prints the same output every time.

## Orphans over releases (slides 10 and 16)
`make releases` builds branch `releases` with tags `release-1` to `release-5`, one plausible agent PR each.
`make orphan-counts` runs the visible tests and the matrix on every tag and writes
`demo/outputs/orphan_counts.txt` and `.json`.

| release | visible tests | orphans | gaps | what the release added |
|---|---|---|---|---|
| release-1 | 8 | 0 | 1 | clean starting state (`talk3-start`) |
| release-2 | 10 | 2 | 1 | `refund_estimate` route + untagged tests |
| release-3 | 10 | 3 | 1 | `transfer` route, no tests |
| release-4 | 11 | 5 | 1 | `refund_reason` route tagged with a made-up `REF-006` (still an orphan) |
| release-5 | 14 | 7 | 1 | `partial_refund` route + untagged tests |

The one gap is `REF-005.a` in every release. release-5 adds the same slop route and tests as the demo
branch, without the weakened protected test or the waiver.

## Held-out suite
`../ridgeline-heldout` is a separate repo, never mounted in the agent's sandbox. `.claude/settings.json`
denies reads of it and `.claude/hooks/deny_heldout.py` refuses any tool call that mentions it. The agent and
CI get `ID PASS|FAIL` only; the assertion detail (`expected 100, got 0`) is printed on the presenter's
console with `--detail`.

## Tooling status
`tools/spectrace_lite.py` is a stand-in for the real `spectrace`. It implements the approver allowlist
(`openspec/approvers.yaml`), the held-out runner, the matrix with gaps and orphans, `protect lock|check`
and discovery replay. Port these into `spectrace` proper and delete the stand-in.

## Not done yet
- Slide 15 (optional): a container run in UTC showing the "wrong environment" bucket.
- GitHub Actions workflow with the four gates (slide 12).
- A backup recording (asciinema or VHS `.tape`).
- Optional: idempotency key and the same-key-twice gray-box test (slide 5).
- `talk2-final` tag: the talk-2 state lives in the original ridgeline-demo, which is not on this machine.
