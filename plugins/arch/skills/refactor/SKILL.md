---
name: refactor
description: "Improves existing Java/Kotlin backend code one behavior-preserving step at a time: guard with characterization tests first, then move rules into the objects that own the state, split god services, replace primitives at boundaries, and pull framework types out of the domain, without rewriting the system. Use when the user wants to clean up, restructure, or move legacy layered code toward object-oriented or clean architecture. Triggers: 리팩터링, 리팩토링, 정리해줘, 구조 개선, 레거시 개선, 서비스가 너무 커, 객체지향적으로 바꿔줘, refactor, clean up, restructure, untangle this service."
argument-hint: "[file, class, or package to improve, and the goal]"
---

# Refactor: small, guarded, behavior-preserving

Existing structure is rarely ideal. Improve the part you are touching one step at a time. Never rewrite.

## Outcome contract

- **Done when** the agreed steps are applied, behavior is unchanged (same values, states, transactions, and responses), and tests were green after every step.
- **Output:** the step plan, each applied step with its test result, and the steps deliberately not taken.

## Rules

- **Preserve behavior.** If a behavior change is needed (bug fix, persistence fix), do it in a separate step, flagged as such, with a test showing the change.
- **Tests first.** If the target has no test that pins current behavior, write characterization tests before moving anything. If you cannot, do not refactor. Say why.
- **One step, then green.** Build and test the module after each step. Keep each step small enough to commit on its own.
- **Respect the house style.** Do not bring in full hexagonal, CQRS, or event sourcing as part of a cleanup. Do not widen scope. List further ideas as proposals.

## 1. Survey

1. Read repository rules (`CLAUDE.md`, `AGENTS.md`, `.claude/skills/`, `.claude/arch.json`).
2. Map the blast radius: the target, its callers, and its tests. Name the module.
3. Measure: `bash ${CLAUDE_PLUGIN_ROOT}/scripts/measure.sh churn <file>` (does it change for unrelated reasons?), `measure.sh usages` for types you plan to move, and `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check_deps.py --default --summary <path>`.
4. Launch `arch:test-scenarios` on the target to list the behavior that must be pinned. Pass it the plugin root `${CLAUDE_PLUGIN_ROOT}`.

## 2. Plan steps from this catalog, safest first

| # | Smell | Step |
|---|---|---|
| 1 | Field injection | Switch to constructor injection. Mechanical and low risk |
| 2 | Rule in a service: get, decide, set | Move it into an intention-revealing method on the entity (`order.cancel(now)`). Narrow setters gradually. Start with new entry points if needed |
| 3 | Domain rule in a static util | Make it an instance method on the object whose state it reads. Keep only generic, pure helpers in utils |
| 4 | `now()` inside a rule | Take time as a parameter. Callers pass the clock value |
| 5 | Primitive IDs or amounts confused at boundaries | Introduce a value object at the method boundary first. Do not convert the whole persistence mapping in the same step |
| 6 | God service (many concerns, about ten or more dependencies, unrelated churn) | Extract one cohesive group into its own service. Callers delegate unchanged |
| 7 | Framework or ORM types in the domain | Move the dependency to an adapter, translating at the boundary. Only if the repository intends a pure domain |
| 8 | External client types leaking inward | Wrap the client in an adapter that returns domain types |
| 9 | Pass-through layer or single-implementation interface | Inline it (after `measure.sh usages` confirms one usage and no test double) |

Persistence fixes (partial-update data loss, cascades, lazy loading, N+1) change behavior. Treat them as separate flagged steps. See `references/spring-jpa.md`.

Show the plan (steps, order, and what is not being done) and wait for approval before step 1.

## 3. Apply

For each approved step:

1. Apply the smallest version of the step.
2. Build and test the module. Report the actual result.
3. Run `check_deps.py` on the changed files.
4. Stop at the first red. Fix it or revert that step, and report.

After the last step, suggest `/arch:inspect` on the touched path.

## Do not

- Move untested code.
- Mix structural and behavioral changes in one step.
- Rename and move in the same step. Do one, then the other.
- Restyle code outside the steps.
