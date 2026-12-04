#!/usr/bin/env python3
"""Inject the core rules at session start, only in repositories that opted in with .claude/arch.json."""
import json
import os
import sys

if os.environ.get("ARCH_HOOKS", "").lower() in ("off", "0", "false"):
    sys.exit(0)

project = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
config_path = os.path.join(project, ".claude", "arch.json")
if not os.path.isfile(config_path):
    sys.exit(0)

try:
    with open(config_path, encoding="utf-8") as f:
        config = json.load(f)
except (OSError, json.JSONDecodeError):
    print("arch: .claude/arch.json is not valid JSON; guardrails are off for this session.")
    sys.exit(0)

if config.get("sessionRules", True) is False:
    sys.exit(0)

root = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(root, "references", "core-rules.md"), encoding="utf-8") as f:
    print(f.read())
