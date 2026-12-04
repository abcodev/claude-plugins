---
name: implement
description: "Writes or changes Java/Kotlin backend code under object-oriented and clean-architecture rules: state and its rules in the same object, dependencies pointing inward, types at boundaries, and no abstraction without a named problem. Use for implementation requests in Java, Kotlin, or Spring code such as adding a feature, endpoint, entity, service, or use case. Triggers: 구현해줘, 기능 추가해줘, API 만들어줘, 서비스 짜줘, 엔티티 만들어줘, 이거 만들어줘, implement, add a feature, build this endpoint, write the service."
argument-hint: "[what to implement, or a design to follow]"
---

# Implement: write it the way the design says, and no bigger

## Outcome contract

- **Done when** the requested behavior works, it is covered by a test, the dependency check is clean, and nothing beyond the request was added.
- **Output:** the change, the delta line, check results, and anything deliberately left out.

## 1. Before writing

1. Read the repository's rules (`CLAUDE.md`, `AGENTS.md`, `.claude/skills/`, `.claude/arch.json`). They win.
2. Read the neighbors you will touch. New code should read like the code around it.
3. If an approved `/arch:design` output exists in this conversation, follow it. If the change needs three or more new types and there is no design, propose running `/arch:design` first.
4. State the delta in one line before the first edit: `Delta: +N files, +N methods, +N interfaces`. Cut anything you cannot justify (see `${CLAUDE_PLUGIN_ROOT}/references/overbuild-guard.md`).

## 2. While writing

Always apply `${CLAUDE_PLUGIN_ROOT}/references/principles.md`. Load the others only when they apply:

| The change touches | Load |
|---|---|
| packages or layers, controllers, adapters, external clients | `references/clean-architecture.md` |
| aggregates, use cases, policies, histories | `references/ddd-tactical.md` |
| `@Transactional`, entities, repositories, PATCH/PUT | `references/spring-jpa.md` |
| Kotlin data/value/sealed classes, Java records | `references/kotlin-java.md` |

Non-negotiables:

- The rule goes into the object that owns the state. The service only coordinates.
- Domain code takes time as an argument and imports no framework, ORM, or adapter types, unless the repository has explicitly chosen otherwise (for example, JPA entities as the domain model).
- No interface with one implementation, no factory with one caller, no builder for two fields, no DTO chain.
- Do not catch and only log.
- Change only what the request needs. Note other improvements you see. Do not make them.

## 3. After writing

1. Run the dependency check on the files you changed:
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check_deps.py <changed .java/.kt files>`
   It is silent when the repository has no `.claude/arch.json`. If there is no config, run it with `--default` and treat hits as hints, not violations.
2. Build and run the tests the repository uses for the touched module. Report failures with output. Never claim a pass you did not see.
3. Report the final delta, check results, and what was intentionally not built.
4. For changes larger than a few files, suggest `/arch:inspect`.

## Gotchas

- Following a rule is not a reason to add a class. Principle 9 (no pattern without a problem) overrides the rest.
- Do not reformat or restyle untouched lines to satisfy a linter or this plugin.
- Do not add comments that translate code into prose. Comment only what code cannot say.
