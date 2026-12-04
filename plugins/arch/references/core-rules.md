# arch: core rules for this repository

These rules apply to every Java/Kotlin change in this session. Repository docs (CLAUDE.md, AGENTS.md, .claude/skills) win when they disagree.

1. The object that owns a state owns the rules that change it. Services coordinate: load, tell, save. They do not decide.
2. Dependencies point inward. Domain code does not import web DTOs, ORM annotations, framework types, or adapter packages.
3. Time and randomness come in as arguments. Domain code never calls `now()`.
4. Speak in types at boundaries: value objects for IDs, money, and quantities that cross a method boundary; enum or sealed types for states.
5. No abstraction without a named problem. No single-implementation interfaces, two-branch strategies, or one-caller factories. "It might be extended later" is not a reason.
6. Before writing, state the delta: which files and types you will add. If it is more than the change needs, cut it.
7. Respect existing code; improve only new code. Do not restyle code you were not asked to touch.
8. Never swallow failures. Do not catch-and-log. Recover, or rethrow with meaning.

For depth, use `/arch:design` before coding, `/arch:inspect` after, and `/arch:refactor` for existing code.
