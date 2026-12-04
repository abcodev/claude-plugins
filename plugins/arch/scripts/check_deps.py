#!/usr/bin/env python3
"""Check the dependency rule: files under configured paths must not import forbidden packages.

Usage:
  check_deps.py [--root DIR] [--default] [--summary] [--quiet] [FILE ...]

Rules come from <repo>/.claude/arch.json. Without that file the script exits 0 and does
nothing, unless --default is given, in which case a built-in "domain is pure" rule is used
and the output says so. With no FILE arguments, every .java/.kt file under the root is scanned.

Exit codes: 0 clean (or not configured), 1 violations found, 2 configuration error.
"""
import fnmatch
import json
import os
import re
import subprocess
import sys

CONFIG_REL = os.path.join(".claude", "arch.json")
SOURCE_EXT = (".java", ".kt")
SKIP_DIRS = {".git", "build", "target", "out", ".gradle", ".idea", "node_modules"}

DEFAULT_CONFIG = {
    "exclude": ["**/test/**", "**/testFixtures/**"],
    "rules": [
        {
            "name": "domain-is-pure",
            "paths": ["**/domain/**"],
            "forbid": [
                "org.springframework.",
                "jakarta.persistence.",
                "javax.persistence.",
                "com.fasterxml.jackson.",
            ],
            "forbidCalls": [
                "LocalDateTime.now(",
                "LocalDate.now(",
                "ZonedDateTime.now(",
                "OffsetDateTime.now(",
                "Instant.now(",
                "System.currentTimeMillis(",
            ],
        }
    ],
}

IMPORT_RE = re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+(?:\.\*)?)")


def DEFAULT_ARG_RE(call):
    """A Kotlin default argument (`at: Long = System.currentTimeMillis()`) still lets callers pass time in."""
    return re.compile(r"\w+\s*:\s*[\w.<>?]+\s*=\s*" + re.escape(call))


def repo_root(start):
    try:
        out = subprocess.run(
            ["git", "-C", start, "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=True,
        )
        return out.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return os.path.abspath(start)


def load_config(root, use_default):
    path = os.path.join(root, CONFIG_REL)
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f), path
        except (OSError, json.JSONDecodeError) as e:
            print(f"arch: cannot read {path}: {e}", file=sys.stderr)
            sys.exit(2)
    if use_default:
        return DEFAULT_CONFIG, None
    return None, None


def matches(rel, patterns):
    rel = rel.replace(os.sep, "/")
    return any(fnmatch.fnmatch("/" + rel, p if p.startswith("/") or p.startswith("*") else "/" + p)
               for p in patterns)


def import_forbidden(name, forbid):
    for f in forbid:
        pattern = f if any(c in f for c in "*?[") else f + "*"
        if fnmatch.fnmatch(name, pattern):
            return f
    return None


def is_comment(line):
    s = line.lstrip()
    return s.startswith("//") or s.startswith("*") or s.startswith("/*")


def scan_file(path, rel, rules):
    found = []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except OSError:
        return found
    for rule in rules:
        if not matches(rel, rule.get("paths", [])):
            continue
        forbid = rule.get("forbid", [])
        calls = rule.get("forbidCalls", [])
        name = rule.get("name", "rule")
        for no, line in enumerate(lines, 1):
            if is_comment(line):
                continue
            m = IMPORT_RE.match(line)
            if m:
                hit = import_forbidden(m.group(1), forbid)
                if hit:
                    found.append((rel, no, f"import {m.group(1)}", name))
                continue
            for c in calls:
                if c in line and not DEFAULT_ARG_RE(c).search(line):
                    found.append((rel, no, f"call {c.rstrip('(')}()", name))
            for f_ in forbid:
                literal = f_.rstrip("*")
                if "*" not in f_ and literal and ("@" + literal in line or " " + literal in line):
                    found.append((rel, no, f"qualified reference {literal}", name))
                    break
    return found


def iter_sources(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.endswith(SOURCE_EXT):
                yield os.path.join(dirpath, fn)


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    flags = {a for a in argv if a.startswith("--")}
    root = None
    if "--root" in argv:
        i = argv.index("--root")
        root = argv[i + 1]
        args = [a for a in args if a != root]
    if root is None:
        root = repo_root(os.path.dirname(os.path.abspath(args[0])) if args else os.getcwd())

    config, config_path = load_config(root, "--default" in flags)
    if config is None:
        return 0

    rules = config.get("rules", [])
    exclude = config.get("exclude", DEFAULT_CONFIG["exclude"])
    files = [os.path.abspath(a) for a in args] if args else list(iter_sources(root))

    violations = []
    for path in files:
        if not path.endswith(SOURCE_EXT) or not os.path.isfile(path):
            continue
        rel = os.path.relpath(path, root)
        if rel.startswith(".."):
            continue
        if matches(rel, exclude):
            continue
        violations.extend(scan_file(path, rel, rules))

    source = config_path and os.path.relpath(config_path, root) or "built-in default rule (no .claude/arch.json)"
    if violations and "--summary" in flags:
        kinds, per_file = {}, {}
        for rel, _, what, _ in violations:
            kind = re.sub(r"^(import|qualified reference) ((?:\w+\.){1,2}).*", r"\1 \2*", what)
            kinds[kind] = kinds.get(kind, 0) + 1
            per_file[rel] = per_file.get(rel, 0) + 1
        print("by kind:")
        for k, n in sorted(kinds.items(), key=lambda x: -x[1]):
            print(f"  {n:5d}  {k}")
        print(f"files with violations: {len(per_file)} (top 10)")
        for rel, n in sorted(per_file.items(), key=lambda x: -x[1])[:10]:
            print(f"  {n:5d}  {rel}")
        print(f"\n{len(violations)} dependency-rule violation(s) — rules from {source}")
        return 1
    if violations:
        for rel, no, what, rule in violations:
            print(f"{rel}:{no}: {what}  [{rule}]")
        if "--quiet" not in flags:
            print(f"\n{len(violations)} dependency-rule violation(s) — rules from {source}")
        return 1
    if "--quiet" not in flags:
        print(f"No dependency-rule violations in {len(files)} file(s) — rules from {source}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
