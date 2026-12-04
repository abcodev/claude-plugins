---
name: inspect
description: "Structure review for Java/Kotlin backend changes: responsibility placement, over-splitting and clumping (measured, not guessed), dependency direction, object design, domain invariants, and silent persistence bugs. Dispatches only the specialist reviewers whose area the change touches. Use after writing code, or on a path to diagnose its structure. Triggers: 구조 리뷰, 설계 리뷰, 아키텍처 리뷰, 책임 위치 봐줘, 너무 쪼갠 거 아냐, 객체지향적으로 봐줘, inspect, architecture review, design review, is this over-engineered. Not a security or style review."
argument-hint: "[empty = working tree diff | branch | base..head | file or directory]"
---

# Inspect: measure first, then judge

One question drives every finding: **can the next person who changes this open one place and be done?** Scattered rules mean opening many places (over-split, leaking). Everything in one file means reading all of it (clumped).

This review does not cover security, performance, or formatting. It does not edit code.

## 1. Target

Resolve `$ARGUMENTS` from the repository root (`git rev-parse --show-toplevel`):

| Argument | Mode | Scope |
|---|---|---|
| empty | change | `git diff HEAD` plus untracked files |
| branch or `base..head` | change | three-dot diff against the base |
| file or directory | diagnosis | all current code under the path |

- In change mode, flag only structure the change created. Read the changed class and one hop of callers and callees to understand its original responsibility, but do not report pre-existing problems.
- In a multi-module build, name the module.
- Print one line before starting: `repo / mode / target / N changed files`.

## 2. Repository rules first

Read `CLAUDE.md`, `AGENTS.md`, `.claude/skills/*review*`, and `.claude/arch.json`. A documented structure is never reported as over-splitting or as a violation. A rule whose reason you do not know becomes "needs confirmation," not a finding.

## 3. Measure

Run these and keep the numbers. Findings about splitting, clumping, or dependencies must cite them.

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check_deps.py <changed files>               # repository rules, if configured
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check_deps.py --default --summary <files>     # heuristic only when unconfigured
bash ${CLAUDE_PLUGIN_ROOT}/scripts/measure.sh usages <NewTypeOrInterface> <module>
bash ${CLAUDE_PLUGIN_ROOT}/scripts/measure.sh cochange <fileA> <fileB>
bash ${CLAUDE_PLUGIN_ROOT}/scripts/measure.sh churn <file>
```

With `--default`, a high count usually means the repository chose a pragmatic style (for example, JPA entities as the domain), not that every file is wrong. Identify the style before reporting anything from it.

Trace the call chain from the entry point to where the rule lives. Write one word per hop for what it adds (*convert, authorize, transaction, coordinate, rule*). A hop with no word is a pass-through.

## 4. Dispatch specialists

Pick reviewers by what the change touches. Launch the chosen ones in parallel. Give each the diff or file list, the module, the repository rules you found, the measurements, and the plugin root `${CLAUDE_PLUGIN_ROOT}`.

| Reviewer | Launch when the change |
|---|---|
| `arch:structure-reviewer` | adds or moves classes, interfaces, or layers, or adds three or more files. Always in diagnosis mode |
| `arch:oop-reviewer` | adds or changes domain objects, services, or state transitions |
| `arch:dependency-reviewer` | adds imports across packages or modules, ports, adapters, or external clients |
| `arch:domain-reviewer` | the repository models aggregates, use cases, or policies, and the change touches them |
| `arch:persistence-reviewer` | touches entities, repositories, queries, `@Transactional`, migrations, or PATCH/PUT handlers |
| `arch:test-scenarios` | adds behavior with no matching test change |

Under three changed files with no new types, do the review yourself with `references/overbuild-guard.md` and `references/principles.md` instead of launching agents.

## 5. Verify before reporting

For each finding returned:

1. Open the cited `file:line` and confirm it says what the finding claims. Drop findings you cannot confirm.
2. Check it against the "Do not flag these" table in `references/overbuild-guard.md` and against the repository rules. Drop false positives.
3. A 🔴 must state concretely what breaks: which rule ends up in two places, or which data goes wrong. If you cannot write that sentence, downgrade the finding.
4. Merge duplicates from different reviewers into one finding.

## Severity

| | Criteria |
|---|---|
| 🔴 | the same rule now lives in two places · an invariant is guarded only outside its object · dependency direction is reversed across a module boundary · data can silently go wrong |
| 🟡 | works now, but the next change must edit several files together, or the same mistake will recur |
| 🟢 | room to improve, outside this scope. One line |
| needs confirmation | code alone cannot settle intent. Say what would settle it |

Do not raise severity for formal rule-breaking alone. New code that follows the surrounding pattern is 🟢 at most. If there is no 🔴, say so. Do not fill the section.

## Output

```
## Inspect: <repo>/<module> — <target> (<mode>, <N> files)

### Measurements
<dependency check result · usages / co-change numbers that findings rely on>

### Call chain                      (only if a pass-through or leak was found)
<entry> → <hop> (<adds>) → … → <where the rule lives>

### 🔴 Must fix
1. `<file>:<line>` [placement|split|clump|dependency|object|domain|persistence] — <what and why, with the number>
   → <one recommended fix: what moves where, or what merges into what>

### 🟡 Should fix
### 🟢 Note
### Needs confirmation

### Summary
<one structure that is done well, and the single highest-impact improvement>
```

- At most two lines per finding. Recommend one fix. Do not compare alternatives.
- Every finding has `file:line`. Split, clump, and dependency findings also have a measurement.
- Do not comment on formatting, lint, or comment style.
