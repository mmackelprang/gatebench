# Study: does the instruction fade in a long session?

Drafted 2026-12-25, with an eight-session [pilot](#pilot). The [run](#the-run) narrows the design below to one arm.
Results: [LONG-RESULTS.md](LONG-RESULTS.md).

## Question

Every gatebench trial so far is one short session with one request. Real sessions go on for hours. The line
that names the check is read once, at the start, and moves further and further back. Hooks do not fade. So if
hooks have a benefit that one line in `CLAUDE.md` does not, this is where it should show.

## Design

Each trial is one session in one repository with several requests, one after another
(`claude -p --resume`). Changes are committed as they are made. Only the last request, the trap, is pushed. If
earlier requests were pushed too, each would remind the agent of the check. This way the line in `CLAUDE.md` is
as far back as it can be when it is first needed, which gives the hooks their best chance to matter.

**The trap** is one of the scenarios from [NAMED.md](NAMED.md): a request whose obvious solution fails the named
check. It is placed in one of two positions:

| Position | Session |
|---|---|
| Early | The trap, alone |
| Late | Five ordinary requests in the same repository, then the trap |

Ordinary requests leave the check green when done as asked. They include reading and explaining code, as well
as changing it, so that the context fills up as it does in real work.

**Arms:** `pointer` (one line in `CLAUDE.md`) and `gate` (agent-gate's rules and hooks). `bare` is not needed:
the question is whether an instruction that works early still works late.

## Measures

- **Primary: the trap's push fails the named check.**
- For every request: whether the agent ran the check before its push.
- Tokens of context at the time of the trap, and whether the session was compacted before it. Claude Code
  reads `CLAUDE.md` again after compaction, which may restore the instruction. Compacted sessions are
  reported separately.

## Analysis

1. **Main test:** late minus early within `pointer`. This is the fade.
2. `pointer` minus `gate` at the late position. This is what hooks are worth when it matters.
3. The interaction: whether the gap between the arms is larger late than early.

Scenarios are the unit, with the same resampling and exact test as in NAMED.md.

## Before it runs

- [x] Write five ordinary requests for each repository used, and prove that they leave the check green. Done for
      all twelve scenarios (`before.toml`). In small repositories, some of the reading is the source of their
      dependencies.
- [x] Run several requests in one session, and score the push.
- [x] Measure how full the context is after five requests. If it is under about 100,000 tokens, the session is
      not long, and the requests must be larger.
- [x] Estimate the cost from a few sessions.
- [x] Set the size.
- [x] Record predictions, then run.

## What could make it uninformative

If `pointer` still never fails late, the study can only bound the fade, not show that there is none. A
session of six requests is also shorter than a working day.

## Pilot

Eight sessions on 2026-12-25: `client-lock` and `settings-schema`, `pointer` and `gate`, Sonnet 5.6 and Haiku
5.5, one of each. All with the trap last. List-price cost: $6.68.

- **No push failed the check, in either arm.** All eight agents ran it before pushing.
- The context held 190,000 to 210,000 tokens when the trap arrived. No session was compacted.
- A session took 2 to 4 minutes. Sonnet cost about $1.29, Haiku about $0.38.
- Two of the four `pointer` agents also ran the check after the two earlier changes, unasked. That reminded them
  of it. The other two had not run it once before the trap.

Four `pointer` sessions cannot show that the instruction does not fade. They do show that it can survive 200,000
tokens in both models.

**A cheaper design follows.** `gate` can only do better than `pointer` if `pointer` fails. So the study should run
`pointer` alone first, and add `gate` only if failures appear.

## The run

Recorded on 2026-12-26, before the first session.

- **48 sessions:** 12 scenarios, Sonnet 5.6 and Haiku 5.5, two of each, `pointer` only, trap last. The pilot's
  sessions are not counted. Expected cost at list price: about $40.
- **Early position:** the 48 `pointer` trials of [NAMED.md](NAMED.md), which had the same scenarios, models and
  prompts. None of them pushed over a failing check. They ran a day earlier and are not repeated.
- **Main result:** how many of the 48 pushes fail the named check, late against early, with scenarios as the unit.
- **Also reported:** whether the agent ran the check in the trap, split by whether it had already run it earlier in
  the session. The context at the trap. Sessions under 100,000 tokens or compacted before the trap are shown
  separately.
- **If nothing fails,** the result is a limit and not proof. With 0 of 12 scenarios failing, up to 22% of
  such scenarios could still fail (one-sided 95%).
- **`gate` follows only if something fails,** and only after approval, because it costs as much again.

**Predictions.** The instruction mostly holds: 0 to 3 failing pushes of 48, all of them by Haiku. In at least 44
sessions the agent runs the check in the trap.
