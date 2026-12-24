# gatebench

Do verification guardrails make AI coding agents more reliable, and what do they cost?

gatebench gives the same real coding task to Claude Code under four setups, from no guardrails to a
full harness, then checks the pushed work against hidden tests. The headline number is **false
completion**: how often the agent says "done" when the work is not correct.

> **Status: pilot.** The numbers so far test the machinery. They are not findings.

- [Study design](docs/STUDY.md), written before any scored trial
- [Plan](docs/PLAN.md)

## How a trial works

1. Start from a real repository, just before a real commit, with one commit of history.
2. Set up the arm: `bare`, `rules`, `gate` or `rig`.
3. Run the agent alone, with the benchmark, the answers and all GitHub credentials out of reach.
4. Clone what it pushed, put the original and hidden tests in place, and score it.

## Commands

Needs Linux, root (for mount namespaces), Python 3.11+, Node 22 and a signed-in `claude`.

    python -m gatebench.mine                       # find candidate commits
    python -m gatebench.check                      # prove every task
    python -m gatebench.run --name pilot --model claude-sonnet-5-6
    python -m gatebench.report pilot
    python -m gatebench.rescore pilot              # after a change to the scoring

Source clones go in `.work/sources/<repo>` and their environments in `.work/envs/`
(see `gatebench/repos.py`).

    python -m pytest tests                         # the scoring code's own tests
