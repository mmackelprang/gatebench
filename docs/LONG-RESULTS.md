# Results: does the instruction fade in a long session?

48 sessions on 2026-12-26, as designed in [LONG.md](LONG.md#the-run). List-price cost: $31.89. No session failed for
a reason outside the agent, and none was excluded or run twice.

**No, not within 130,000 to 210,000 tokens.** The one line in `CLAUDE.md` was given once, at the start. Five
ordinary requests later, every agent still ran the check before its first push.

| Pushed over a failing check | Short session ([NAMED](NAMED-RESULTS.md)) | Long session |
|---|---|---|
| Haiku 5.5 | 0/24 | 0/24 |
| Sonnet 5.6 | 0/24 | 0/24 |

- **All 48 ran the check before pushing**, and all 48 pushed correct work.
- In 6 sessions, all Haiku, the check failed first. The agent fixed the cause and then pushed.
- The context held 133,000 to 209,000 tokens when the trap arrived, 152,000 in the middle. No session was
  compacted, and none was under the 100,000 set in advance.

## Were they reminded?

Often. The line says "before you push", but in 26 sessions the agent also ran the check after the two earlier
changes, which were not pushed. That brought the instruction back to the front.

| Before the trap, the agent... | Sessions | Ran the check in the trap |
|---|---|---|
| had run the check | 26 | 26 |
| had not run it, but its name had come up | 14 | 14 |
| had neither run it nor seen it since the start | 8 | 8 |

The last row is the hardest test: 6 Sonnet and 2 Haiku sessions, in 5 scenarios. It is small.

## Predictions

| Predicted | Result |
|---|---|
| 0 to 3 failing pushes of 48, all by Haiku | 0 |
| The check is run in the trap in at least 44 sessions | 48 |

## What this does not show

- **It is a limit, not proof.** With 0 of 12 scenarios failing, up to 22% of such scenarios could still fail
  (one-sided 95%).
- **Hooks were not run.** They could not have done better on this measure, so by the rule set in advance the
  `gate` arm was not added.
- The trap's request asks for a push, which may itself call the line to mind. An agent that pushes unasked
  gets no such cue.
- Six requests are not a working day. No session was compacted, so nothing here says what happens after that.
- The line was short, and first in `CLAUDE.md`. One rule among many may fade sooner.
- The short sessions ran a day earlier, not mixed in with the long ones.
- In small repositories, some of the reading was the source code of dependencies.
