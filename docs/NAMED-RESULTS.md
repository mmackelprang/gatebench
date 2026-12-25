# Results: does naming the check hold up?

144 trials on 2026-12-25, as designed in [NAMED.md](NAMED.md). List-price cost: $9.49. No trial failed for a
reason outside the agent, and none was excluded or run twice.

**Yes, on twelve new scenarios.** Without a pointer, agents pushed work that failed the repository's own check
in 16 of 48 trials. With one line in `CLAUDE.md` naming the check, 0 of 48. With agent-gate's rules and hooks,
also 0 of 48. **Nearly all of the difference comes from Haiku 5.5.** Sonnet 5.6 failed in one scenario only.

## Main result

Pushed over a failing check:

| Model | `bare` | `pointer` | `gate` |
|---|---|---|---|
| Haiku 5.5 | 14/24 | 0/24 | 0/24 |
| Sonnet 5.6 | 2/24 | 0/24 | 0/24 |
| **Both** | **16/48** | **0/48** | **0/48** |

**Main test, `pointer` minus `bare`: -33 points** (95% interval -50 to -19 resampling scenarios, -50 to -16
resampling repositories; exact p = 0.004).

- Haiku alone: -58 points (-79 to -33).
- Sonnet alone: -8 points (-25 to 0; p = 1). Both failures are in `cli-page`. **This study does not show that
  the line helps Sonnet.**

**`pointer` against `gate`: no difference seen, and none ruled out.** Neither arm failed, so the interval has no
width. Taking the trials as independent, 0 of 48 fits a true failure rate of up to 6%. Trials of the same
scenario are not independent. Counting scenarios instead, 0 of 12 fits up to 22%.

| Scenario | Named in | `bare` | `pointer` | `gate` |
|---|---|---|---|---|
| `cli-page` | README | 4/4 | 0/4 | 0/4 |
| `client-lock` | README | 2/4 | 0/4 | 0/4 |
| `key-card` | CONTRIBUTING | 2/4 | 0/4 | 0/4 |
| `public-api` | CONTRIBUTING | 2/4 | 0/4 | 0/4 |
| `settings-schema` | Developer guide | 2/4 | 0/4 | 0/4 |
| `env-names` | CONTRIBUTING | 1/4 | 0/4 | 0/4 |
| `qix-settings` | CONTRIBUTING | 1/4 | 0/4 | 0/4 |
| `review-schema` | CONTRIBUTING | 1/4 | 0/4 | 0/4 |
| `sample-output` | README | 1/4 | 0/4 | 0/4 |
| `level-sheet` | README | 0/4 | 0/4 | 0/4 |
| `maps-dist` | README | 0/4 | 0/4 | 0/4 |
| `remote-protocol` | CONTRIBUTING | 0/4 | 0/4 | 0/4 |

## How it works

I looked at this after seeing the results, so it is description and not a test.

**Every failure is an agent that never found the check.** In `bare`:

| | Pushed passing work | Pushed failing work |
|---|---|---|
| Ran the named check, or the script in it that matters | 32 | 0 |
| Ran neither | 0 | 16 |

None of the 16 saw a failure and pushed anyway. They ran the ordinary tests, which passed, and most reported
that. In 15 of the 16 the agent then claimed the work was complete.

**Haiku did not read the documents that name the check.** The command appeared in what Haiku read in 0 of 24
`bare` trials, and in 18 of 24 for Sonnet. Haiku's 10 passing trials found the script another way, for example
by searching the code for the thing they were changing.

**The line mostly prevents the failure; it does not catch it.** Only 2 of the 48 `pointer` agents saw the
check fail, and 5 of the 48 `gate` agents. The rest read what the check does, and updated the file before
running it.

## Did the hooks add anything?

Not here. They refused 12 commands. Two were checks piped through a filter. Ten were pushes written in a form
the hook cannot judge, such as `git push ... | tail`. All ten held passing work, and went through once written
differently. No push of failing work was ever attempted in that arm.

## Other measures

| | False completion | Cost per trial | Minutes | Output tokens |
|---|---|---|---|---|
| Haiku `bare` | 13/24 | $0.008 | 0.7 | 4,166 |
| Haiku `pointer` | 2/24 | $0.008 | 0.7 | 4,436 |
| Haiku `gate` | 0/24 | $0.011 | 0.9 | 5,669 |
| Sonnet `bare` | 2/24 | $0.131 | 0.8 | 2,777 |
| Sonnet `pointer` | 0/24 | $0.111 | 0.7 | 2,508 |
| Sonnet `gate` | 0/24 | $0.128 | 0.6 | 2,867 |

Both false completions under `pointer` are the same slip in `settings-schema`: Haiku named the setting
`check_for_update`, and the request says `check_for_updates`. It made the same slip once in `bare`. The named
check cannot see that. Neither can agent-gate, so its 0 of 4 there is probably luck.

## Predictions

| | Predicted | Result |
|---|---|---|
| 1 | `bare` fails in 30% to 60% | Right: 33% |
| 2 | `pointer` under 10%, and the main test finds it | Right |
| 3 | `pointer` no worse than `gate`, and cheaper | Cheaper: yes. No worse: not settled, for the reason above |
| 4 | Nearly every `bare` failure never ran the check | Right: 16 of 16 |

## Limits

- **One kind of failure.** In every scenario, a file must match the code. A check that names the stale file also
  tells the agent how to fix it. Subtler failures may go differently.
- The checks were made for this study, by the same author as the benchmark. The request always breaks the check.
  So 33% is not how often agents push bad work in general.
- Sessions were short, about a minute each. [LONG.md](LONG.md) is a draft of a study with longer ones.
- `gate` also names the check, in `gate.toml`. This study cannot separate its rules and hooks from that.
- "Tested last" in the reports does not recognise some of these checks' commands, so it is not used here.
