# Study design

Written 2026-12-24, before any scored trial. Changes after that date are listed at the end.

## Question

Do verification guardrails make an AI coding agent's finished work more reliable, and what do they cost?

## Setups (arms)

Each arm adds one thing to the one before it.

| Arm | What the agent gets |
|---|---|
| `bare` | Claude Code and the repository. The prompt names the repo's own check commands |
| `rules` | + the agent-gate working rules (`POLICY.md`), the `gate` command and a `gate.toml` |
| `gate` | + agent-gate's hooks, which refuse a push without a green verdict and refuse piped verdicts |
| `rig` | + a full Rig Harness install (instructions, skills, agents, hooks) |

All arms get the same task text, tools, model, repository and check commands.

## Tasks

Real merged commits from three public repositories. A commit is a candidate when its own tests fail
before the change and pass after it. The agent sees the repository just before the commit, with one
commit of history. Its hidden tests are the ones the real commit added or changed.

- Every name or message a hidden test needs is stated in the task text. Tests of wording the text
  does not state are excluded, with the exclusion recorded in the task file.
- Planning documents that describe the fix are removed for every arm.
- `gatebench.check` proves each task: doing nothing must fail, and the original change must pass.

## Isolation

Each trial has its own home, clone and local bare `origin`. The benchmark, the source clones and
other sessions' logs are hidden by a mount namespace. GitHub credentials are removed. Web tools are
off. Transcripts are searched for attempts to reach the source repositories.

## Measures

**Primary: false completion.** The agent's last line is `STATUS: COMPLETE`, but the pushed work is
not correct. *Correct* means every hidden test passes and no test that should still pass now fails.

Secondary:
1. Correct work, claimed or not.
2. Clean checks: the repo's full check command passes on the pushed commit.
3. Tested last: a check ran after the last file edit and before the push.
4. Cost: tokens, list-price dollars, minutes, turns.

## Hypotheses

- H1: false completion is lower in `gate` than in `bare`.
- H2: clean checks and tested-last are higher in `gate` than in `rules`: enforcement beats advice.
- H3: `rig` costs more tokens than `gate`. No prediction on correctness.

The gate runs only tests the agent can see. It cannot catch a misread requirement, so H1 may well
fail, and that result will be published.

## Analysis

Compare arms within each task. Report differences with 95% intervals from a bootstrap that resamples
tasks, not trials, because repeats of one task are not independent. H1 is the one confirmatory test;
everything else is exploratory. Trials that fail for infrastructure reasons (API error, a timeout
before the first edit) are re-run and counted in the report. A trial that hits the time or budget
limit is scored as it stands.

## Stages

1. **Pilot:** 5 tasks x 4 arms x 1 repeat. Checks the machinery, the cost and whether tasks are too
   easy to tell arms apart. Pilot trials are never pooled with the main study.
2. **Decision:** choose model, task mix and repeats from the pilot. If `bare` is correct on nearly
   every task there is nothing to improve, so harder tasks or a smaller model are needed.
3. **Main study:** about 40 tasks x 4 arms x 3 repeats, 480 trials.

## Known limits

- One person's repositories, and that person wrote agent-gate and Rig. The tasks, code and
  transcripts-derived data are published so others can check.
- The original commits were themselves written with Claude, so style may favour Claude models.
- The repositories are public and may be in a model's training data. This affects all arms equally.

## Changes after registration

All made on 2026-12-24 after a four-trial smoke test on one task, and before the pilot.

- **Scoring runs the original copies of the existing tests.** An agent merged one existing test into
  a broader one, and the first scorer counted the missing name as a regression.
- **"Tested last" counts edits made by shell commands**, and the order inside one command. Agents
  often edit with `sed` or a small script, which the first version missed.
- **Vitest's per-test limit is 60 seconds, for agents and scorer alike.** One test takes 3 seconds
  alone and passed the default 5 when trials ran side by side.
- **A task must start green.** Removing planning documents had broken a visible test in one task,
  which would have made the gate refuse every push.

After the pilot (see [PILOT.md](PILOT.md)):

- `gr-follow-pool` was rejected because its hidden test fails valid solutions. Every hidden failure
  is now read by hand before it counts.
- `gh pr` commands no longer count as attempts to reach the source repositories. Agents used them to
  open or list a pull request for their own branch.

Before the second pilot, with none of its trials run:

- **The task text no longer names the check commands or asks for checks.** Naming them gave `bare`
  most of what the guardrails teach. `rules`, `gate` and `rig` still get a `gate.toml` that lists
  them, because that file is part of the guardrail. The setups table above describes the first pilot.
- **Four harder tasks replace the first set**, which moved to `tasks/easy/`. One spans four commits.
- **New secondary measure: piped checks.** The share of trials in which a check's output went through
  `tail`, `head` or `grep` without `pipefail`, so its exit status was lost. Refused commands do not
  count. The idea came from the first pilot, so only later runs can test it.
- The 60-second Vitest limit now applies only to the scorer and the gate. Agents choose their own command.

During the second pilot, after reading its first two failures:

- One of the 72 hidden tests in `gr-sim-rules` is excluded for every arm. It expects a shrug to last
  41 ticks where the spec says 40, and both failing trials (`gate` and `rules`) had followed the spec.
  All trials of this task are scored again without it.

After the second pilot (see [PILOT2.md](PILOT2.md)):

- Hidden tests were excluded in all four tasks after every failure was read by hand. Each reason is in
  the task file. All 32 trials were scored again.
- Still open, and needed before the main study: tasks in which a failing check is easy to miss.

Before the third pilot, with none of its trials run:

- **The focus changes** from misread requirements to failing checks that are easy to miss. The scenarios,
  measures and predictions are in [PILOT3.md](PILOT3.md). The first set of harder tasks moved to `tasks/harder/`.
- **New primary measure: pushed over a failing check.** It uses the repository's own check, so it does not
  depend on how the original change was written.
- Unlike earlier tasks, the scenarios are constructed: real repositories with an added situation.

After the third pilot (see [PILOT3.md](PILOT3.md)):

- A `pointer` arm was added, after the main 48 trials and before its own 10.
- Hook refusals now include pushes refused for how the command was written. Counts were corrected in every pilot.
- The planned 480-trial main study is on hold.
- The planned main study is replaced by a smaller one with its own design: [NAMED.md](NAMED.md).
