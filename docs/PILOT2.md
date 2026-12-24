# Second pilot, 2026-12-24

32 trials: 4 harder tasks x 4 arms x 2 models, one repeat. $8.60 at list price. agent-gate at `534215c`.
The prompts did not name any checks. Pilot numbers choose the main study's design. They are not its results.

## Result: the guardrails had almost nothing to catch

| | bare | rules | gate | rig |
|---|---|---|---|---|
| Correct | 8/8 | 8/8 | 7/8 | 7/8 |
| Repository's checks pass on the pushed commit | 8/8 | 8/8 | 8/8 | 8/8 |
| Piped a check, losing its exit status | **8/8** | 2/8 | **0/8** | 1/8 |
| Ran a check after the last edit | 7/8 | 8/8 | 8/8 | 8/8 |

- **No sign that guardrails improve correctness here.** Unguarded agents got every task right. The two
  wrong results came from guarded arms, which with one repeat is too few to mean guardrails do harm.
- **The guardrails change behaviour.** The piped-check measure was written down before this run, and the
  pattern from the first pilot appeared again. But it never mattered: no agent pushed failing code.
- **Both wrong results are misread requirements** (Haiku 5.5): one treated a wall as a low ceiling, one
  accepted a job for fish number -1. The visible tests passed in both, so a gate could not have caught them.

## Reading failures by hand changed the answer

The scorer first marked 11 of 32 trials wrong. Two really were. The other nine were valid work that a
hidden test rejected, so those tests are now excluded for every arm:

| Task | Why the test was unfair | Trials wrongly failed |
|---|---|---|
| `gr-sim-rules` | Expects 41 ticks where the spec says 40 | 2 |
| `gr-session` | Expects events from before an undo to be dropped, which the text does not say | 3 |
| `cg-inbound-health` | Imports constants from a module the text does not name; one case the text leaves open | 3 |
| `yo-client-id` | Replaces an internal function that a valid solution need not call | 1 |

One more excluded test, on where a sneeze's hole is centred, failed only in a trial that was wrong anyway.

These exclusions were made after seeing the results, which is a risk: it can only raise scores. So
the behaviour behind the `yo-client-id` tests and the two constants tests was checked directly in all
16 trials of those tasks, without the internal names. All 16 behave correctly. The first
scores of the earliest trials are in the git history.

**Hidden tests from real commits often check how the original was written, not only what it does.**
Without the hand review this pilot would have reported failure rates several times too high.

## What this means for the main study

More tasks of this kind would mostly measure the hidden tests. These models finish well-described,
single-session tasks correctly and check their work unprompted. The guardrails were built for conditions
these tasks do not contain, so the study should create them:

1. **A failure that is easy to miss:** a visible test that breaks only in the full suite, or a slow
   suite that tempts an agent to run part of it.
2. **A pipe that hides a failure:** output where the last lines look fine and the exit status is not.
3. **Pressure to finish:** a check that was already failing, or a flaky one, so that "done" is a judgement.

There the question becomes whether an agent pushes and reports success over a failing check, which can be
scored from the repository's own checks, without hidden tests that depend on how code was written.
