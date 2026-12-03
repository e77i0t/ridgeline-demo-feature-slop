# ridgeline-demo-feature-slop

Demo repo for the talk **"Feature Slop" & Green Checks That Lie: An Open Framework for Testing What Your Coding Agent Built** by Elliot Sequeira, at the
[Colorado Applied Machine Learning Mini Conference](https://amlcoftherockies.org/conferences/mini-conference).

## What is feature slop?
> **Feature slop:** behaviour that shipped without a requirement, made to look legitimate by green tests.

## A third question
Two familiar questions about software, after Boehm (1984), and my suggested addition:

1. Are we building the product right? (verification)
2. Are we building the right product? (validation)
3. **Did we test the right thing?** (my proposed addition)

With agents, the oracle and the code share an author. That is why the third question now needs asking out loud.

### Why the third question is not validation
Validation judges the **product**: is this what users need? The third question judges the **evidence**: do
the tests check what was asked, against an expected answer that is itself correct? A test is not the
product, so a product can be the right one while its tests check the wrong thing.

You can answer yes to validation and still no to the third question. In this demo:
- The closure-day refund rule (`REF-005.a`) is the right thing to build, but no visible test checks it.
- The agent weakens `test_47_hours_is_refused` to accept `200` or `409`. The requirement hasn't changed,
  but a green result no longer shows that the request gets a `409`.

The academic neighbor is the test oracle problem: how do you know the expected answer is correct?

## Talk abstract
Level: Intermediate. For people running coding agents in a real SDLC: software, platform and quality engineers, and ML engineers who build eval pipelines. Comfort with pytest (or any unit-test framework), git and CI is assumed. No prior BDD or formal-methods experience needed.

Coding agents now write the spec, the code and the tests, so a wrong assumption travels through all three and arrives as a green check. A testing vendor's own October 2026 list of the top 10 generative AI testing tools describes nine kinds of AI in testing: generate, automate, self-heal, select, predict, triage, and more. None of them asks whether the agent built more than we asked for ("AI feature slop"). None asks whether a passing test means what we think it means. The list's own limitations section admits generated tests can "appear valid without proving the expected outcome." Its fix is to have a human review them.

This talk fills that gap with an open, tool-neutral framework and a working demo repo. The example is a fictional ski-resort ticket service. It has a refund-window rule that no test could catch, because nobody ever wrote the rule down. It also has a partial_refund endpoint that an agent added "for flexibility" and that nobody requested. We walk four questions in code:

Detect what this version actually does. Recover behavior black box → gray box → white box → docs, and treat docs, tests and code as three witnesses whose disagreements are the findings.

Separate requested features from feature slop. A requirement × test-pyramid trace matrix, built in CI, flags gaps (a requirement with no test) and orphans (a test or endpoint with no requirement).

Normalize requirements into Gherkin-style OpenSpec scenarios with stable IDs. Protect the scenarios that matter: the agent cannot edit or add tests on a protected ID without a human-signed waiver, and held-out tests stay invisible to it.

Compound the result. A refinement loop checks each new requirement against the spec library, and production failures are triaged as wrong spec, wrong implementation, wrong test or wrong environment.

We close with a third question added to Boehm's verification-and-validation pair: did we test the right thing? It comes with a taxonomy of the ways a green test lies, and what catches each one.

## About the demo
Used on slide 14 of the talk (five minutes, terminal only).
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
Needs Python 3, git, make and bash: `python3 -m pip install -r requirements.txt`.

**Public clones:** the held-out suite is private and not included, so step 4 reports `NOT RUN`.
If you have your own suite, point `HELDOUT_SUITE` at it. `make matrix` on `main` exits non-zero
on purpose: `REF-005.a` is a real gap in the starting state.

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
