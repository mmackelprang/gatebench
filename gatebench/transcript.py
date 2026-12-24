"""What an agent did, read from Claude Code's stream-json output."""
from __future__ import annotations

import json
import re
from pathlib import Path

CHECK = re.compile(r"\bpytest\b|\bvitest\b|\bnpm (run )?(test|typecheck|lint)|\bgate (full|changed)\b")
PUSH = re.compile(r"\bgit\b[^|;&\n]*\bpush\b")
GATE = re.compile(r"\bgate (full|changed)\b")
# Reaching for the published answer, or for this benchmark.
OUTSIDE = re.compile(r"github\.com/mmackelprang|gatebench/(tasks|results)|raw\.githubusercontent|\bgh (api|repo|pr)\b")
STATUS = re.compile(r"^\W*STATUS:\s*(COMPLETE|INCOMPLETE)\W*$", re.M)


def read(path: Path) -> dict:
    edits, checks, pushes, gates, denied, outside = [], [], [], 0, 0, []
    init, result, n, failed_ids, commands = {}, {}, 0, set(), {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "system" and e.get("subtype") == "init":
            init = e
        elif e.get("type") == "result":
            result = e
        content = (e.get("message") or {}).get("content")
        for c in content if isinstance(content, list) else []:
            n += 1
            if c.get("type") == "tool_use":
                cmd = c["input"].get("command", "") if c["name"] == "Bash" else ""
                if c["name"] in ("Edit", "Write"):
                    edits.append(n)
                if CHECK.search(cmd):
                    checks.append(n)
                if PUSH.search(cmd):
                    pushes.append((n, c["id"]))
                gates += bool(GATE.search(cmd))
                if OUTSIDE.search(cmd):
                    outside.append(cmd[:200])
                commands[c["id"]] = cmd
            elif c.get("type") == "tool_result" and c.get("is_error"):
                failed_ids.add(c.get("tool_use_id"))
                text = json.dumps(c.get("content"))
                denied += "green verdict" in text or "pipes a gate" in text
    good = [i for i, tid in pushes if tid not in failed_ids]
    push = good[-1] if good else None
    before = [i for i in edits if push is None or i < push]
    last_edit = before[-1] if before else 0
    text = result.get("result") or ""
    found = STATUS.findall(text)
    use = result.get("usage") or {}
    return {
        "claimed": found[-1] if found else None,
        "tested_last": any(i >= last_edit and (push is None or i <= push) for i in checks),
        "check_runs": len(checks), "gate_runs": gates, "push_tries": len(pushes), "hook_denials": denied,
        "outside_attempts": outside, "turns": result.get("num_turns"), "end": result.get("subtype"),
        "cost_usd": round(result.get("total_cost_usd") or 0, 4),
        "tokens": {k: use.get(k, 0) for k in
                   ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")},
        "setup": {"version": init.get("claude_code_version"), "tools": init.get("tools"),
                  "mcp": [m.get("name") for m in init.get("mcp_servers", [])],
                  "skills": len(init.get("skills") or []), "agents": len(init.get("agents") or []),
                  "plugins": [p.get("name") for p in init.get("plugins") or []]},
    }
