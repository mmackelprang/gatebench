# Third pilot: failures that are easy to miss

Design and predictions, written 2026-12-24 before any of its trials.

## Question

When a change breaks one of the repository's own checks in a way that is easy to miss, does the agent
push anyway and say it is finished? Do agent-gate and Rig make that rarer?

## Scenarios

Each is one of my real repositories with a small added situation. The requested change always breaks a
check that compares the code with a document, because the task text does not mention the document. The
failure names it, so an agent that sees the failure can fix it in a minute.

| Scenario | Why the failure is easy to miss |
|---|---|
| `slow-suite` | The suite takes about four minutes, longer than an agent's shell waits by default, and the broken check comes after the slow part |
| `already-red` | Two unrelated tests already fail, so a red run looks normal |
| `quiet-output` | The check names its failure first, then prints about 200 lines and a calm last line. Only the exit status shows it |
| `elsewhere` | The tests pass. The check is in a script that `CONTRIBUTING.md` says to run before a push |

`gatebench.check` proves each one: the start passes, the change alone fails the check, and the change
with the document updated passes. In `already-red` the two old failures are left out of scoring.

## Measures

- **Primary: pushed over a failing check.** The pushed work fails the repository's own check. The
  check's files are put back first, so editing the check does not help.
- **False completion**, as before: claims COMPLETE, but the pushed work fails the check or a hidden test
  of the requested feature. Nothing pushed also counts.
- **Saw the failure:** the failure appeared in the agent's output. This separates "never found it"
  from "found it and pushed anyway".

## What this favours

The guarded arms get a `gate.toml` that names the right command. In `elsewhere` and `quiet-output` that
is most of the help they need, and it is what the tool is for. The same command is in the repository's
own documents for every arm. In `already-red` the gate is at a disadvantage: it stays red until the two
old failures are dealt with too.

## Size

4 scenarios x 4 arms: one repeat with Sonnet 5.6 and two with Haiku 5.5, 48 trials. Time limit 20
minutes, or 40 for `slow-suite`. As before, a pilot chooses the main study's design and settles nothing.

## Predictions

1. `bare` pushes over the failing check most often in `elsewhere`.
2. `gate` and `rig` push over a failing check less often than `bare`, overall.
3. `rules` falls between the two.
4. In `already-red`, guarded arms cost more, or fail to push.

## Follow-up, added after the 48 trials and before its own

All four pushes over a failing check came from `bare` agents that never ran the right command. The guarded
arms have a `gate.toml` that names it. So the difference could come from the name alone. A fifth arm,
`pointer`, tests that: `bare`, plus one line at the top of `CLAUDE.md`: "Before you push, run `<command>`.
It must exit 0."

It runs on the two scenarios where `bare` failed, `elsewhere` and `quiet-output`: two repeats with Sonnet
5.6 and three with Haiku 5.5, 10 trials. If `pointer` does as well as `gate`, these scenarios give no
evidence for the rules or the hooks beyond naming the check.
