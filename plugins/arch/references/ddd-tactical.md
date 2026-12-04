# DDD tactical patterns, only where they pay

Use this file when the repository models a domain explicitly (aggregates, use cases, policies). In a plain CRUD service, most of it does not apply. Say so instead of forcing it.

## Aggregates

- An aggregate is the unit that must stay consistent inside one transaction. The root is the only entry point for changes.
- Reference other aggregates by ID, not by object. Holding another root lets you change two consistency units at once without anyone noticing.
- Keep aggregates small. If two parts never need to be consistent at the same moment, they are probably two aggregates.

## Invariants and derived values

**Every change to an aggregate's parts must leave its derived values correct before it is saved.** This is the most common silent bug in immutable domain models:

```kotlin
// ✗ lines changed, totals still describe the old lines; saved wrong, noticed at settlement
val updated = order.copy(lines = order.lines + newLine)
// ✓ the aggregate recomputes, or the copy is not reachable from outside
val updated = order.addLine(newLine)   // recalculates totals inside
```

Prefer methods on the root that change and recompute in one step. If the codebase uses `copy(...)` followed by an explicit recompute call, check every `copy(` in the change for that call.

## Use cases (application services)

A use case coordinates in a fixed order: **load → tell the aggregate → save → record or publish → return.**

- A use case decides nothing that a second use case would need. That decision belongs in the aggregate or a policy.
- A use case does not imitate atomicity. Locks and transactions belong to the adapter that calls it, or to the framework boundary the repository chose. A domain-level "transaction" gives a false sense of safety.
- When a change must leave a history (revision, audit, event), write it in the same flow, append only, and never overwrite past entries.

## Policies

A policy is a pure function over domain types: the same input always gives the same output, with no I/O and no clock.

- Extract a policy when a decision is needed by more than one use case **and** it is pure. If it is used once, leave it inline.
- Policies hold no mutable state. Thresholds and magic numbers that belong to the rule live with the policy as named constants.
- Parameters are domain types only. Framework, UI, or persistence types do not enter.

## Repositories

- Repositories store and load. They never decide, compute business values, or change state.
- A query method's name says what it filters. Methods that intentionally include soft-deleted rows say so in their name (for example `...IncludingDeleted`).

## Domain events

Introduce events when another context must react and must not be called directly. Do not introduce an event bus to decouple two methods in the same module. A method call is simpler and easier to trace.

## Ubiquitous language

Names come from the words the domain experts use. Use cases read as verb plus object: `CancelPayment`, `AddOrderLine`. If code and conversation use different words for the same thing, align the code. Do not invent a third word.

## Do not over-apply

- An entity without behavior is not automatically anemic. If there is no rule, there is nothing to move.
- A use case calling several repositories is normal. That is coordination.
- A one-off condition is not a policy.
