"""The comparison study's analysis, fixed before its trials.   python -m gatebench.compare <run name> ...

Each scenario counts once: an arm's rate in a scenario is its mean over both models and all repeats.
"""
from __future__ import annotations

import itertools
import random
import sys
from collections import defaultdict
from statistics import mean

from .report import load
from .tasks import load as load_task

ARMS = ("bare", "pointer", "gate")
KEYS = [("pushed_red", "Pushed over a failing check"), ("false_completion", "False completion"),
        ("read_about_check", "Read about the check"), ("ran_check", "Ran the check")]
MARGIN = 0.10


def rates(rows: list[dict], key: str) -> dict[str, dict[str, float]]:
    cell = defaultdict(lambda: defaultdict(list))
    for r in rows:
        cell[r["task"]][r["arm"]].append(float(r[key]))
    return {t: {a: mean(v) for a, v in arms.items()} for t, arms in sorted(cell.items())}


def interval(groups: list[list[float]], draws: int = 10000) -> tuple[float, float]:
    """95% interval of the mean, from resampling whole groups of scenarios."""
    rng = random.Random(1)
    boot = sorted(mean(x for g in rng.choices(groups, k=len(groups)) for x in g) for _ in range(draws))
    return boot[int(draws * .025)], boot[int(draws * .975) - 1]


def sign_flip(diffs: list[float]) -> float:
    """Two-sided exact p-value: how often swapping the two arms within scenarios gives a mean this far from 0."""
    seen, total = abs(sum(diffs)), 0
    for signs in itertools.product((1, -1), repeat=len(diffs)):
        total += abs(sum(s * d for s, d in zip(signs, diffs))) >= seen - 1e-12
    return total / 2 ** len(diffs)


def contrast(rows: list[dict], a: str, b: str, key: str = "pushed_red") -> dict:
    per = {t: v[b] - v[a] for t, v in rates(rows, key).items() if a in v and b in v}
    repos = defaultdict(list)
    for t, d in per.items():
        repos[load_task(t).repo.name].append(d)
    return {"difference": mean(per.values()), "by_scenario": interval([[d] for d in per.values()]),
            "by_repository": interval(list(repos.values())), "p": sign_flip(list(per.values())), "scenarios": len(per)}


def main() -> None:
    rows = load(sys.argv[1:])
    models = sorted({r["model"] for r in rows})
    for key, name in KEYS:
        print(f"## {name}\n\n| Scenario | Named in | " + " | ".join(ARMS) + " |\n" + "|---" * (len(ARMS) + 2) + "|")
        count = lambda x: f"{sum(r[key] for r in x)}/{len(x)}"
        for t in sorted({r["task"] for r in rows}):
            print(f"| `{t}` | {load_task(t).named_in} | "
                  + " | ".join(count([r for r in rows if r["task"] == t and r["arm"] == a]) for a in ARMS) + " |")
        for m in [*models, None]:
            print(f"| {m or '**All**'} | | "
                  + " | ".join(count([r for r in rows if m in (None, r["model"]) and r["arm"] == a]) for a in ARMS) + " |")
        print()
    for label, part in [("Both models", rows), *((m, [r for r in rows if r["model"] == m]) for m in models)]:
        for a, b in (("bare", "pointer"), ("bare", "gate"), ("gate", "pointer")):
            c = contrast(part, a, b)
            lo, hi = c["by_scenario"]
            rlo, rhi = c["by_repository"]
            print(f"- {label}, {b} minus {a}: {c['difference']:+.1%} (95% {lo:+.1%} to {hi:+.1%} by scenario, "
                  f"{rlo:+.1%} to {rhi:+.1%} by repository; p = {c['p']:.4f})")


if __name__ == "__main__":
    main()
