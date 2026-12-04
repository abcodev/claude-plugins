---
name: design
description: "Plans a Java/Kotlin backend change before any code is written: which object owns which state and rule, which types to use, where the layer boundaries are, and, explicitly, what will not be built. Use when the user asks how to structure, place, or model something, or wants a plan before implementing. Triggers: 설계해줘, 어떻게 설계, 구조 잡아줘, 어디에 둬야, 클래스 어떻게 나눠, 도메인 모델링, design this, how should I structure, where should this live, model this domain. Not for bug fixes or one-line edits."
argument-hint: "[feature, ticket, or requirement]"
---

# Design: decide placement before code

No code bodies until the user approves. Signatures only.

## Outcome contract

- **Done when** every new rule has an owner, every new type has a reason, and the "not built" list is filled in.
- **Evidence:** existing code you read, cited as `file:line`. Do not invent requirements.
- **Output:** the design document below, then stop and wait for approval.

## 1. Read before deciding

1. Read the repository's rules: `CLAUDE.md`, `AGENTS.md`, `.claude/skills/`, `.claude/arch.json`. They win over this plugin.
2. Find the feature's neighbors: one or two existing classes at each layer the change will touch. Reuse their names, types, and patterns.
3. In a multi-module build, name the module first.
4. Decide the architecture style the repository already uses (see `${CLAUDE_PLUGIN_ROOT}/references/clean-architecture.md`, "Pragmatic exceptions"). Design within it. Do not migrate it.

## 2. Scale check first

Most features end as **one method on an existing object plus a test.** Check that option before proposing new classes. Then pick the path:

- **Small** (changes inside one existing object or service, at most two new types): design inline, using the steps below.
- **Larger** (new aggregate, new boundary or adapter, three or more new types, or several modules): launch the `arch:architect` agent with the requirement, the files you read, the module, and the plugin root `${CLAUDE_PLUGIN_ROOT}`. Review its output against the overbuild guard before showing it.

## 3. Steps

1. **Find state, not nouns.** What changes, and by what rule? The rule becomes a method on the object holding that state. Only rules spanning several objects go to a policy or domain service.
2. **Give every invariant an owner:** constructor or transition method.
3. **Choose types:** value objects only where a value crosses a boundary or two same-typed parameters sit together. Use enum or sealed types for states. See `references/principles.md` §4.
4. **Draw the boundary:** what is domain, what is outside, and where translation happens. Create a port only if one of the three conditions in `references/clean-architecture.md` holds now.
5. **List what you will not build.** Never skip this step. Apply `references/overbuild-guard.md`.
6. **Write the delta line:** `Delta: +N files, +N methods, +N interfaces`.

Load `references/ddd-tactical.md` only if the repository models aggregates or use cases. Load `references/spring-jpa.md` only if transactions or entities are involved.

## Output

```
## Design: <target>

### Context
<repository rules followed · module · architecture style found · files read>

### Placement
| Object | State it holds | Rule it owns | new / existing |

### Invariants
| Rule | Guarded by |

### Types
<what is promoted to a type and what stays primitive, one line each>

### Boundary
<inside / outside, translation points, ports created and why (or "none")>

### Not built
| Considered | Why not now |

### Signatures
<class and key method signatures only>

### Delta
+N files, +N methods, +N interfaces

### Open questions
<what the requirement does not decide, and what answer would settle it>
```

## Gotchas

- Over-design is the common failure, not under-design. A design with an empty "Not built" table has not been examined.
- Do not invent requirements to justify structure. Put the gap in "Open questions."
- Do not restructure existing code inside a design for a feature. Mention it as a separate proposal at most.
- If the repository has a documented structure that contradicts this plugin, follow the repository and say so in "Context."
