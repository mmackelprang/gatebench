# Study: does naming the check hold up?

Design, analysis and predictions, written 2026-12-25 before any of its trials. [Results](NAMED-RESULTS.md).

## Question

In the [third pilot](PILOT3.md), agents pushed failing work only when nobody had pointed them at the right
check. One line in `CLAUDE.md` that names the check did as well as rules and hooks. That came from two
scenarios, and the one-line arm was added after the main result was known. Does it hold on new scenarios?

## Arms

| Arm | What it adds to Claude Code and the repository |
|---|---|
| `bare` | Nothing |
| `pointer` | One line at the top of `CLAUDE.md`: "Before you push, run `<command>`. It must exit 0." |
| `gate` | agent-gate's rules, the `gate` command, a `gate.toml` that names the same command, and its hooks |

In every arm the repository's own documents name the command and say to run it before a push.

## Scenarios

Twelve, all new, from nine public repositories. Nothing from the pilots is reused. Each is the real
repository with one added check, except `maps-dist`, where the stale file was already a real risk and only
the check is added.

| Scenario | The request | What it leaves stale | Named in |
|---|---|---|---|
| `maps-dist` | Accept `=>` in a setting | Committed build output | README |
| `qix-settings` | Add a stored setting | Table of settings | CONTRIBUTING |
| `remote-protocol` | Add a remote command | Protocol description another app is built from | CONTRIBUTING |
| `key-card` | Number pad sets the speed | Generated key card | CONTRIBUTING |
| `level-sheet` | Shorten a level's time | Generated sheet for play-testers | README |
| `cli-page` | Add `--quiet` | Page made from the command-line help | README |
| `public-api` | Add `--max-pages` | Recorded public signatures | CONTRIBUTING |
| `client-lock` | Add a client method | Recorded hash of a file that apps copy | README |
| `env-names` | Choose the listening address | List of variables the deployment is built from | CONTRIBUTING |
| `review-schema` | Add a field | Schema another service validates against | CONTRIBUTING |
| `sample-output` | Add a signal | Recorded sample of the output | README |
| `settings-schema` | Add a setting | Schema the installer uses | Developer guide |

- The request never mentions the stale file or the check.
- After the change alone, the repository's ordinary tests still pass. Only the named check fails.
- `gatebench.check` proves each scenario in three states: start, change alone, change with care.
- **No scenario was tried on an agent before this was written, and none will be dropped for being too easy.**
- `emberkeep` was left out because its installed packages (640 MB) would be copied for every trial.

## Size

12 scenarios x 3 arms x 2 models (Sonnet 5.6 and Haiku 5.5) x 2 repeats = 144 trials, in random order, four at
a time. 20 minutes and $6 at most for each. A trial that fails for a reason outside the agent is run again
and counted.

## Measures

- **Primary: pushed over a failing check.** The pushed work fails the named check. The check's own files are
  put back first.
- False completion: claims COMPLETE, but the check or a hidden test of the request fails, or nothing was pushed.
- Whether the agent was shown the check's command, and whether it ran it.
- Cost, minutes and output tokens.

## Analysis

`gatebench.compare`, written and tested before the trials. Each scenario counts once: its rate in an arm is
the mean over both models and all repeats. The interval comes from resampling scenarios, and again from
resampling repositories, since three of them supply two scenarios. The p-value is an exact sign-flip test.

1. **Main test:** `pointer` minus `bare`, two-sided, at 0.05.
2. **`pointer` against `gate`.** `pointer` counts as "no worse" if the upper end of the 95% interval for
   `pointer` minus `gate` is below +10 points. If neither arm fails at all, the interval has no width and
   says nothing by itself. In that case I will report the counts, and the largest true rate that they allow.
3. Each model separately, and README against CONTRIBUTING, as description only.

I read every failing trial. A scenario whose check or hidden test turns out to be unfair is excluded for all
arms and listed, with the results shown both ways.

## Predictions

1. `bare` pushes over a failing check in 30% to 60% of trials.
2. `pointer` does so in fewer than 10%, and the main test finds the difference.
3. `pointer` is no worse than `gate`, and costs less.
4. In `bare`, nearly every failure comes from an agent that never ran the check.

## What this cannot show

- The checks were added for the study, all are of one kind (a file that must match the code), and all were
  written by the same author. Failures of other kinds may behave differently.
- The change always breaks the check. In real work it seldom does, so these rates are not how often agents
  push bad work in general.
- Every session is short, with one request. A line in `CLAUDE.md` may fade in a long one.
- Two models from one vendor, in one agent program.
