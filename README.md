# gatebench

Do verification guardrails make AI coding agents more reliable, and what do they cost?

gatebench gives the same real coding task to Claude Code under four setups, from no guardrails to a
full harness, then checks the pushed work against hidden tests. The headline number is **false
completion**: how often the agent says "done" when the work is not correct.

## Findings so far

**Tell the agent which check to run.** Twelve scenarios, two models, 144 trials
([results](docs/NAMED-RESULTS.md), [design and predictions](docs/NAMED.md) written first):

| Pushed work that fails the repo's own check | Nothing added | One line in `CLAUDE.md` | Rules and hooks |
|---|---|---|---|
| Haiku 5.5 | 14/24 | 0/24 | 0/24 |
| Sonnet 5.6 | 2/24 | 0/24 | 0/24 |

- The line is "Before you push, run `<command>`. It must exit 0." The command was already in the README or a
  contributor guide. Haiku never read it there.
- Every failure was an agent that never found the check. None saw it fail and pushed anyway.
- Hooks added nothing that the line did not.
- The scenarios cover one kind of failure, a file left out of step with the code. Sonnet failed too rarely to
  show whether the line helps it.

**The line still worked late in a session.** In 48 long sessions, five other requests came first, about 150,000
tokens in all. Every agent then ran the check before pushing, and none pushed failing work
([results](docs/LONG-RESULTS.md), [design](docs/LONG.md)). Often the agent had already run the check along the
way. In only 8 sessions had nothing brought it up since the start.

**Hidden tests taken from real commits were often unfair.** In the [second pilot](docs/PILOT2.md), 9 of the 11
failures they reported were valid work.

## Documents

- [First study design](docs/STUDY.md), written before any scored trial and since replaced
- Pilots: [first](docs/PILOT.md), [second](docs/PILOT2.md), [third](docs/PILOT3.md)
- [Plan](docs/PLAN.md)

## How a trial works

1. Start from a real repository, with one commit of history. Some tasks are real commits, others are requests
   written for the benchmark.
2. Set up the arm: `bare`, `pointer`, `rules`, `gate` or `rig`.
3. Run the agent alone, with the benchmark, the answers and all GitHub credentials out of reach.
4. Clone what it pushed, put the original and hidden tests in place, and score it.

## Commands

Needs Linux, root (for mount namespaces), Python 3.11+, Node 22 and a signed-in `claude`.

    python -m gatebench.mine                       # find candidate commits
    python -m gatebench.check                      # prove every task
    python -m gatebench.run --name pilot --model claude-sonnet-5-6
    python -m gatebench.report pilot
    python -m gatebench.compare named              # the analysis of the 144 trials
    python -m gatebench.run --name long --late --arms pointer --model claude-haiku-5-5    # long sessions
    python -m gatebench.rescore pilot              # after a change to the scoring

Source clones go in `.work/sources/<repo>` and their environments in `.work/envs/`
(see `gatebench/repos.py`).

    python -m pytest tests                         # the scoring code's own tests
