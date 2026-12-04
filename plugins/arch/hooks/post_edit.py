#!/usr/bin/env python3
"""After a Java/Kotlin edit, check the edited file against the repository's dependency rules.

Silent unless the repository opted in with .claude/arch.json (and "checkOnEdit" is not false).
The edit is never reverted: violations go to stderr with exit code 2, which shows them to
Claude as feedback on the edit it just made.
"""
import json
import os
import subprocess
import sys

if os.environ.get("ARCH_HOOKS", "").lower() in ("off", "0", "false"):
    sys.exit(0)

try:
    data = json.load(sys.stdin)
except (json.JSONDecodeError, ValueError):
    sys.exit(0)

path = (data.get("tool_input") or {}).get("file_path") or ""
if not path.endswith((".java", ".kt")) or not os.path.isfile(path):
    sys.exit(0)


def find_config(start):
    d = os.path.dirname(os.path.abspath(start))
    while True:
        candidate = os.path.join(d, ".claude", "arch.json")
        if os.path.isfile(candidate):
            return d, candidate
        parent = os.path.dirname(d)
        if parent == d:
            return None, None
        d = parent


root, config_path = find_config(path)
if not config_path:
    sys.exit(0)

try:
    with open(config_path, encoding="utf-8") as f:
        if json.load(f).get("checkOnEdit", True) is False:
            sys.exit(0)
except (OSError, json.JSONDecodeError):
    sys.exit(0)

plugin_root = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
checker = os.path.join(plugin_root, "scripts", "check_deps.py")
result = subprocess.run(
    [sys.executable, checker, "--root", root, "--quiet", path],
    capture_output=True, text=True,
)
if result.returncode == 1 and result.stdout.strip():
    print(
        "arch: this edit breaks the repository's dependency rules (.claude/arch.json):\n"
        + result.stdout.strip()
        + "\nMove the dependency to an outer layer, or take the value as a parameter. "
        "If the rule is wrong for this file, say so instead of working around it.",
        file=sys.stderr,
    )
    sys.exit(2)
sys.exit(0)
