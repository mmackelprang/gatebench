---
id: GATEBENCH
title: "Measure whether verification guardrails make coding agents more reliable"
status: in_progress
priority: high
created_at: 2026-12-24T14:00:00
updated_at: 2026-12-24T15:00:00
assignee: dev
tags: [evaluation, agent-gate, rig, portfolio]
---

# Plan

Design and definitions: [STUDY.md](STUDY.md).

## Milestones

| # | Milestone | Done when |
|---|---|---|
| 1 | Harness | Tasks prove themselves, trials are isolated, scoring is tested |
| 2 | Pilot | 20 trials scored and every failure read by hand |
| 3 | Decision | Model, task difficulty and repeats chosen from the pilot; STUDY.md updated before the main run |
| 4 | Task set | About 40 tasks pass `gatebench.check`. 54 mined candidates from three repos so far; the dev box adds the .NET repos (Prybar, RTest) |
| 5 | Main study | 480 trials scored, infrastructure failures re-run and counted |
| 6 | Publish | Results page, write-up, 3-minute demo, public repo; a clean public copy of agent-gate |

## Before publishing

- agent-gate and Rig Harness are private. The `gate` and `rig` arms cannot be reproduced by others
  until they are public. Each needs a licence check, a CI workflow and a clean copy first.
- Transcripts stay in `.work/` and are not committed. They contain Rig's private instructions.
- Read every result file once for anything personal.

## Session log

### 2026-12-26 - dev - status: done
Long sessions: 48 run, $31.89, no failing push. [Results](LONG-RESULTS.md). The `gate` arm is not needed.

### 2026-12-25 - dev - status: in_progress
Started the smaller study the third pilot pointed to: [NAMED.md](NAMED.md), 144 trials. Design first, then trials.
Hooks in long sessions come after it.

Done the same day: 144 trials, $9.49. [Results](NAMED-RESULTS.md). The line held up: 16/48 without it, 0/48 with.
Next: [LONG.md](LONG.md). Its eight-session pilot ran the same day ($6.68, no failures). The full run needs approval.

### 2026-12-24 - dev - status: in_progress
Third pilot done ([PILOT3.md](PILOT3.md)). Naming the check explains the whole difference between arms.
The 480-trial study (milestone 5) is on hold. Next: choose between the two smaller studies.

### 2026-12-24 - dev - status: in_progress
Second pilot done ([PILOT2.md](PILOT2.md)). Harder tasks did not separate the arms on correctness.
Next: agree the change of direction, then build tasks where a failing check is easy to miss.

### 2026-12-24 - dev - status: in_progress
Milestones 1 and 2 done. The pilot tasks are too easy to tell the arms apart ([PILOT.md](PILOT.md)).
Next is milestone 3: settle the task text and difficulty, then a second pilot on harder tasks.

### 2026-12-24 - dev - status: in_progress
Harness built. Smoke test found two scoring flaws and one load-dependent test, all fixed and logged
in STUDY.md. Pilot started.
