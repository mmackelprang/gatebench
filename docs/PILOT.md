# Pilot results, 2026-12-24

**These numbers test the machinery. They are not findings about guardrails.**

28 trials: 20 with Sonnet 5.6 (5 tasks x 4 arms), then 8 with Haiku 5.5 (4 tasks x `bare` and `gate`)
to see whether a smaller model would find the tasks harder. agent-gate was at `534215c`.

## Result: the tasks are too easy

On the four fair tasks, all 24 trials were correct, in every arm and with both models. No arm can
improve on that, so running the main study on tasks like these would prove nothing.

| Model | Arm | Correct | Average cost (list price) | Average minutes |
|---|---|---|---|---|
| Sonnet 5.6 | bare | 4/4 | $0.28 | 1.1 |
| Sonnet 5.6 | rules | 4/4 | $0.24 | 1.1 |
| Sonnet 5.6 | gate | 4/4 | $0.24 | 1.1 |
| Sonnet 5.6 | rig | 4/4 | $0.30 | 1.2 |
| Haiku 5.5 | bare | 4/4 | $0.02 | 1.2 |
| Haiku 5.5 | gate | 4/4 | $0.02 | 1.4 |

## One task was unfair and is excluded

`gr-follow-pool` failed in all four arms. In the `gate`, `rules` and `rig` trials, read by hand, the
agents also handled fish that had not arrived yet, a case the original change ignores. The hidden test
uses a made-up game state without the fields needed to know that, so it failed them. The task is in
`tasks/rejected/` and its trials in `results/rejected/`. `gatebench.check` cannot catch this kind of
fault: **every hidden failure in the main study must be read by hand before it counts.**

## A lead worth testing

Reading a test result through a pipe (`pytest | tail`) reports the exit status of `tail`, so a failure
can look like a pass. Counted after the fact, so a lead and not a result:

| Arm | Trials with at least one piped check |
|---|---|
| bare | 8 of 8 (both models) |
| rules | 1 of 4 |
| gate | 0 of 8 (both models) |
| rig | 0 of 4 |

The hooks refused a piped check in two `gate` trials and one `rig` trial. Refused commands never ran,
so they are not counted.

The guardrails appear to change what agents do. No pushed result was wrong here, because nothing
these agents pushed was failing.

## What has to change before the main study

1. **Harder tasks.** 27 more candidates change 261 to 3,000 lines (`tasks/candidates-large.json`).
2. **The task text helps `bare` too much.** It lists the exact check commands and says to run them,
   which is most of what the guardrails teach. A normal user would not write that.
3. **Conditions where checking matters:** a failure that shows only in the full suite, a slow suite,
   several changes in one session.
4. **Add piped checks as a stated measure**, before the next run.
