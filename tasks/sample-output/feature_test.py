import datetime as dt

from common.confidence import SIGNAL_TABLE, RepoFacts, confidence, missing_signals

TODAY = dt.date(2026, 7, 23)
FULL = dict(repo="a/b", last_commit=TODAY, readme_present=True, readme_last_commit=TODAY, contributing_present=True,
            architecture_present=True, tests_dir=True, ci_config=True, releases_present=True)


def test_signal():
    assert SIGNAL_TABLE[-1] == ("license_present", "no LICENSE")
    assert RepoFacts(repo="a/b").license_present is False
    assert missing_signals(RepoFacts(**FULL), TODAY) == ["no LICENSE"]
    assert missing_signals(RepoFacts(**FULL, license_present=True), TODAY) == []


def test_it_counts():
    facts = RepoFacts(**{**FULL, "ci_config": False})
    assert confidence(missing_signals(facts, TODAY)) == "medium"
