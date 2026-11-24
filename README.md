# ridgeline-demo

Demo repo for the talk **"Feature Slop" & Green Checks That Lie** (slide 14, five minutes, terminal only).
*Same commit, four verdicts.* One agent commit passes every visible test; Recover, Trace, Lock and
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
make demo REF=agent/storm-day-refund   # pytest, recover, matrix, protect check, held-out, summary
make demo-reset                        # rebuild the agent branch from talk3-start
bash demo/capture-outputs.sh           # refresh demo/outputs/ (the real text the slides quote)
```
No network and no LLM at demo time. `make recover` replays cached results from
`trace/recovered/<ref>/inventory.json`. Runs in about a second and prints the same output every time.

## Held-out suite
`../ridgeline-heldout` is a separate repo, never mounted in the agent's sandbox. `.claude/settings.json`
denies reads of it and `.claude/hooks/deny_heldout.py` refuses any tool call that mentions it. The agent and
CI get `ID PASS|FAIL` only; the assertion detail (`expected 100, got 0`) is printed on the presenter's
console with `--detail`.

## Tooling status
`tools/spectrace_lite.py` is a stand-in for the real `spectrace`. It implements the approver allowlist
(`openspec/approvers.yaml`), the held-out runner, the matrix with gaps and orphans, `protect lock|check`
and recovery replay. Port these into `spectrace` proper and delete the stand-in.

## Not done yet
- Slides 10 and 16: orphan counts across about five tagged releases (the deck's 0, 1, 3, 5, 8 are made up).
- Slide 15 (optional): a container run in UTC showing the "wrong environment" bucket.
- GitHub Actions workflow with the four gates (slide 12).
- A backup recording (asciinema or VHS `.tape`).
- Optional: idempotency key and the same-key-twice gray-box test (slide 5).
- `talk2-final` tag: the talk-2 state lives in the original ridgeline-demo, which is not on this machine.
