# arch

Object-oriented and clean-architecture guardrails for Java and Kotlin backends in Claude Code.

`arch` keeps Claude from over-building: no extra layers, single-use interfaces, or speculative extension points. Rules live in the objects that own the state, and dependencies point toward the domain. It works inside the style your repository already uses and does not force full hexagonal architecture.

## Install

Requires Claude Code, `git`, and `python3`.

```bash
claude plugin marketplace add abcodev/claude-plugins
claude plugin install arch@abco-plugins
```

Start a new Claude Code session after installing.

## Commands

| Command | Use it | You get |
|---|---|---|
| `/arch:design <requirement>` | before writing code | which object owns which rule, the types, the boundaries, and what will **not** be built. No code until you approve |
| `/arch:implement [design or request]` | to write the code | the change, plus a one-line size report (`+N files, +N interfaces`) and a dependency check |
| `/arch:inspect [target]` | after writing code | a structure review with `file:line` and measurements, sorted 🔴 / 🟡 / 🟢 |
| `/arch:refactor <target>` | on existing code | tests that pin current behavior, then one small step at a time, tests green after each |

`/arch:inspect` targets:

| Argument | Reviews |
|---|---|
| none | uncommitted changes |
| `develop..HEAD` or a branch | changes on the branch |
| a file or directory | all current code under the path |

### Example

```
/arch:design add coupons that can be applied to an order
/arch:implement
/arch:inspect
```

## Review agents

`/arch:inspect` picks only the reviewers the change needs and runs them in parallel. You can also ask for one directly, for example "run arch:persistence-reviewer on OrderService".

| Agent | Checks |
|---|---|
| `architect` | object placement and boundaries for larger designs |
| `structure-reviewer` | layers that only pass calls through, single-use abstractions, classes that do too much |
| `oop-reviewer` | anemic models, broken encapsulation, primitive IDs and amounts, swallowed exceptions |
| `dependency-reviewer` | dependency direction, layer violations, ports that are missing or unnecessary |
| `domain-reviewer` | aggregate invariants, totals left stale after a change, use-case order |
| `persistence-reviewer` | transactions, PATCH wiping unsent fields, cascades, soft delete, N+1 |
| `test-scenarios` | the cases that need tests |

## Dependency check (optional, per repository)

Off by default. To turn it on in a repository, add `.claude/arch.json`:

```bash
mkdir -p .claude
curl -o .claude/arch.json https://raw.githubusercontent.com/abcodev/claude-plugins/main/plugins/arch/templates/arch.json
```

Then edit the paths and forbidden imports to match your layout. Once the file exists:

- Every session starts with arch's eight core rules loaded.
- Every time Claude edits a `.java` or `.kt` file, the file is checked against your rules. Violations go back to Claude to fix. The edit itself is kept.

### Config

```json
{
  "sessionRules": true,
  "checkOnEdit": true,
  "exclude": ["**/test/**"],
  "rules": [
    {
      "name": "domain-is-pure",
      "paths": ["**/domain/**"],
      "forbid": ["org.springframework.", "jakarta.persistence.", "*.adapter.*"],
      "forbidCalls": ["LocalDateTime.now(", "Instant.now("]
    }
  ]
}
```

| Key | Meaning |
|---|---|
| `sessionRules` | load the core rules at session start (default `true`) |
| `checkOnEdit` | check each edited file (default `true`) |
| `exclude` | path globs to skip |
| `rules[].paths` | path globs the rule applies to |
| `rules[].forbid` | import prefixes or globs that files under `paths` must not import |
| `rules[].forbidCalls` | call text that must not appear, such as `now(` in domain code |

If your JPA entities are your domain model, remove `jakarta.persistence.` from `forbid`.

To see what the rules would flag before turning them on:

```bash
python3 ~/.claude/plugins/marketplaces/abco-plugins/plugins/arch/scripts/check_deps.py --root . --summary
```

Set `ARCH_HOOKS=off` in your environment to turn the checks off everywhere.

## Repository rules come first

If your repository has its own `CLAUDE.md`, `AGENTS.md`, or `.claude/skills/`, those win. `arch` is the default underneath them.

## Update and remove

```bash
claude plugin marketplace update abco-plugins
claude plugin update arch@abco-plugins
```

```bash
claude plugin uninstall arch@abco-plugins
```
