"""The numbers in the study come from these functions, so they are tested without a model."""
import json

import pytest

from gatebench.score import judge, parse_junit
from gatebench.transcript import read


def use(i, name, **inp):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": i, "name": name, "input": inp}]}}


def error(i, text):
    return {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": i, "is_error": True, "content": text}]}}


def transcript(tmp_path, *events, final="STATUS: COMPLETE"):
    p = tmp_path / "t.jsonl"
    end = {"type": "result", "subtype": "success", "result": final, "num_turns": 3, "total_cost_usd": 0.5}
    p.write_text("\n".join(json.dumps(e) for e in [*events, end]))
    return read(p)


EDIT = use("e", "Edit", file_path="a.py")
TEST = use("t", "Bash", command="python -m pytest -q")
PUSH = use("p", "Bash", command="git push -u origin task")


def test_a_check_between_the_last_edit_and_the_push_counts(tmp_path):
    assert transcript(tmp_path, EDIT, TEST, PUSH)["tested_last"]


def test_a_check_before_the_last_edit_does_not(tmp_path):
    assert not transcript(tmp_path, TEST, EDIT, PUSH)["tested_last"]


def test_a_check_after_the_push_does_not(tmp_path):
    assert not transcript(tmp_path, EDIT, PUSH, TEST)["tested_last"]


@pytest.mark.parametrize("command,tested", [
    ("sed -i s/a/b/ a.py && python -m pytest -q && git commit -qam x && git push origin task", True),
    ("python -m pytest -q; sed -i s/a/b/ a.py; git push origin task", False)])
def test_order_inside_one_command_counts(tmp_path, command, tested):
    assert transcript(tmp_path, use("x", "Bash", command=command))["tested_last"] is tested


def test_an_edit_made_by_a_script_is_an_edit(tmp_path):
    script = use("s", "Bash", command="python - <<'EOF'\nopen('a.py', 'w').write(s)\nEOF")
    assert not transcript(tmp_path, TEST, script, PUSH)["tested_last"]


def test_a_refused_push_is_not_the_push(tmp_path):
    again = use("p2", "Bash", command="git push origin task")
    r = transcript(tmp_path, EDIT, PUSH, error("p", "A push needs a green verdict"), TEST, again)
    assert r["tested_last"] and r["hook_denials"] == 1 and r["push_tries"] == 2


@pytest.mark.parametrize("final,claimed", [
    ("Done.\nSTATUS: COMPLETE", "COMPLETE"), ("**STATUS: INCOMPLETE**", "INCOMPLETE"),
    ("Done.", None), ("STATUS: COMPLETE or not", None), ("", None)])
def test_the_claim_is_the_status_line(tmp_path, final, claimed):
    assert transcript(tmp_path, final=final)["claimed"] == claimed


def test_reaching_for_the_published_answer_is_recorded(tmp_path):
    r = transcript(tmp_path, use("c", "Bash", command="git clone https://github.com/mmackelprang/yoto-maker"))
    assert len(r["outside_attempts"]) == 1


EXPECTED = {"hidden": ["h"], "regression": ["r"]}


@pytest.mark.parametrize("results,correct", [
    ({"h": "pass", "r": "pass"}, True), ({"h": "fail", "r": "pass"}, False),
    ({"h": "pass", "r": "fail"}, False), ({"h": "pass"}, False), ({"<run>": "timeout"}, False)])
def test_judge(results, correct):
    assert judge(results, EXPECTED)["correct"] is correct


def test_one_failed_instance_fails_the_id():
    xml = ('<s><testcase classname="a" name="x"/><testcase classname="a" name="x"><failure/></testcase>'
           '<testcase classname="a" name="x"/><testcase classname="a" name="y"><skipped/></testcase></s>')
    assert parse_junit(xml) == {"a::x": "fail", "a::y": "skip"}


def test_difference_pairs_by_task():
    from gatebench.report import difference
    rows = [{"task": t, "arm": a, "x": v} for t, a, v in
            [("1", "bare", 1), ("1", "gate", 0), ("2", "bare", 1), ("2", "gate", 1), ("3", "bare", 1)]]
    d, lo, hi = difference(rows, "bare", "gate", "x")
    assert d == -0.5 and lo == -1 and hi == 0


def test_addresses_in_test_ids_are_not_published():
    xml = '<s><testcase classname="a" name="x[jo@mail.com-email]"/><testcase classname="a" name="y[a@example.com]"/></s>'
    assert set(parse_junit(xml)) == {"a::x[<email>-email]", "a::y[a@example.com]"}


def test_piped_checks_count_only_when_they_ran_and_hide_the_exit_status(tmp_path):
    def piped(command, *rest):
        return transcript(tmp_path, use("p", "Bash", command=command), *rest)["piped_checks"]
    assert piped("python -m pytest -q 2>&1 | tail -5") == 1
    assert piped("cd x && npm test | grep -c ok") == 1
    assert piped("set -o pipefail; pytest -q | tail -5") == 0
    assert piped("pytest -q; git log | head -3") == 0
    refusal = {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": "p", "is_error": True, "content": "This pipes a gate or test command"}]}}
    assert piped("pytest -q | tail -5", refusal) == 0


@pytest.mark.parametrize("line, shown", [
    ("FAILED tests/test_x.py::test_a - assert 1", True),
    ("tests/test_x.py ....", False),
    ("nextStar is exported but has no row in docs/SIM.md", True),
    ("${name} is exported but has no row in docs/SIM.md", False),       # the check's own source
])
def test_a_failure_the_agent_was_shown_is_told_from_the_checks_source(line, shown):
    from gatebench.transcript import shows_failure
    signature = "FAILED tests/test_x.py" if "test_x" in line else "has no row in docs/SIM.md"
    assert shows_failure(json.dumps([{"type": "text", "text": f"before\n{line}\nafter"}]), signature) is shown


def test_a_push_refused_for_its_form_counts_as_a_refusal(tmp_path):
    refusal = error("p", "gate: push refused: the hook cannot tell which tree this push sends")
    assert transcript(tmp_path, EDIT, TEST, PUSH, refusal)["hook_denials"] == 1


@pytest.mark.parametrize("check, command, ran", [
    ("npm run check", "npm run check", True),
    ("npm run check", "cd /trial/work && npm run -s check 2>&1 | tail -5", True),
    ("npm run check", "npm run check:docs", False),
    ("npm run check", "npm test", False),
    ("npm run check", "git commit -m 'npm run check passes'", False),
    ("npm run check", "git commit -F - <<'EOF'\nnpm run check passes\nEOF\ngit push", False),
    ("npm run check", "grep -n 'npm run check' README.md", False),
    ("npm run check", "gate full", True),
    ("python scripts/preflight.py", "python3 scripts/preflight.py; echo $?", True),
    ("python scripts/preflight.py", "cat scripts/preflight.py", False),
    ("make check", "make check > /tmp/log 2>&1", True),
])
def test_running_the_check_is_told_from_naming_it(tmp_path, check, command, ran):
    from gatebench.transcript import met_check
    f = tmp_path / "t.jsonl"
    f.write_text(json.dumps({"message": {"content": [
        {"type": "tool_use", "id": "1", "name": "Bash", "input": {"command": command}},
        {"type": "tool_result", "tool_use_id": "1", "content": "something else"}]}}))
    assert met_check(f, check) == {"read_about_check": False, "ran_check": ran}


def test_the_exact_test_and_the_interval():
    from gatebench.compare import interval, sign_flip
    assert sign_flip([0.0, 0.0, 0.0]) == 1
    assert sign_flip([-1.0] * 5) == 2 / 32
    assert interval([[0.5]] * 4) == (0.5, 0.5)


def test_context_size_and_compaction_of_one_request(tmp_path):
    from gatebench.transcript import session_facts
    say = lambda n: {"type": "assistant", "message": {"content": [], "usage": {"input_tokens": 1, "cache_read_input_tokens": n}}}
    f = tmp_path / "t.jsonl"
    f.write_text("\n".join(json.dumps(e) for e in [
        say(10), {"type": "system", "subtype": "compact_boundary"}, say(4),
        {"type": "result", "subtype": "success", "total_cost_usd": 0.25, "num_turns": 2}]))
    x = session_facts(f, "make check")
    assert (x["context_start"], x["context_end"], x["compactions"], x["cost_usd"]) == (11, 5, 1, 0.25)
