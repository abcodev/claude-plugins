# Over-building guard

AI-written code fails more often by excess than by lack: extra layers, single-use interfaces, speculative extension points, DTO chains. This file is the brake. It is used before writing (design), while writing (implement), and before reporting (inspect).

## The delta statement

Before writing code, state the delta in one line:

```
Delta: +2 files (CouponCode, Coupon), +1 method (Order.applyCoupon), +0 interfaces
```

Then ask of each addition: **what breaks or duplicates if I do not add this?** If the answer is "nothing yet," remove it. Most features end as one method on an existing object plus a test.

Scale check: if a feature creates more than five new classes, re-justify each one before continuing.

## Measure, then judge

Do not call something "too split" or "too clumped" from impression. Attach a number from `${CLAUDE_PLUGIN_ROOT}/scripts/measure.sh`:

| Question | Command | Signal |
|---|---|---|
| Is this interface or class used in only one place? | `measure.sh usages <Name> [path]` | 1 production usage and no test double → inline candidate |
| Do these two files always change together? | `measure.sh cochange <fileA> <fileB>` | most commits touch both → one responsibility split in two |
| Does this class change for unrelated reasons? | `measure.sh churn <file>` | many unrelated commit subjects → clumped |
| How big is it? | `measure.sh size <files...>` | compare with the repository's limit only if one exists |

Trace the call chain from the entry point to where the rule actually lives. For each hop, write one word for what it adds: *convert, authorize, transaction, coordinate, rule*. A hop with no word is a pass-through layer.

## Do not flag these (false positives)

| Looks like | Why it is fine |
|---|---|
| Layers the repository documents | Intended structure. Read CLAUDE.md or AGENTS.md first |
| Several small classes | Fine if each earns its name and changes on its own |
| A DTO that resembles the entity | A boundary, not duplication |
| A service calling several repositories | Coordination is the service's job |
| Conditionals in a service | Use-case branching belongs there |
| CRUD with no domain behavior | No rule, nothing to move |
| Getters in queries, serialization, logging | Tell-don't-ask covers decisions only |
| An interface with a real test double | Name the test that uses it |
| New code copying the surrounding pattern | Consistency first. Change the pattern everywhere, separately |

## Under-building is also real

The opposite failure exists. Flag it with the same evidence standard:

- The same branch exists in three or more places.
- One class changes for unrelated reasons, or injects more than about ten dependencies.
- A third-party client's exceptions or DTOs leak into the domain.
- The same rule is implemented in two places, such as a service and an entity.

## When you flag, prescribe

"Too abstract" alone is noise. Say what merges into what, or what moves where, in one line. Recommend one option. Do not compare alternatives.
