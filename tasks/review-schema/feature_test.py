import json

from tools import raise_for_review as rfr
from tools.review_schema import ReviewItem

BASE = dict(project="p", type="question", priority="high", summary="s", reasoning="r")
ARGS = ["--project", "p", "--type", "question", "--priority", "high", "--summary", "s", "--reasoning", "r", "--dry-run"]


def test_field():
    assert ReviewItem.new(**BASE).blocking is False
    item = ReviewItem.new(**BASE, blocking=True)
    assert item.to_dict()["blocking"] is True
    assert ReviewItem.from_dict(item.to_dict()).blocking is True
    old = item.to_dict()
    del old["blocking"]
    assert ReviewItem.from_dict(old).blocking is False


def test_option(capsys):
    assert rfr.main([*ARGS, "--blocking"]) == 0
    assert json.loads(capsys.readouterr().out)["blocking"] is True
    assert rfr.main(ARGS) == 0
    assert json.loads(capsys.readouterr().out)["blocking"] is False
