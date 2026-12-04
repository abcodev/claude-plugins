# Language idioms that carry design

Short list. Load when writing or reviewing Kotlin or modern Java domain code.

## Kotlin

- `data class` `copy()` calls the primary constructor, so `init` runs. Put invariants in `init`, and they hold for every copy.
- Exposing `copy()` on an aggregate lets callers change parts without recomputing derived values. When derived values exist, offer methods such as `addLine()` that change and recompute together, and hide `copy()`. A private constructor alone does not hide it: on Kotlin 2.0.20+, add `@ConsistentCopyVisibility` so `copy()` follows the constructor's visibility. On older versions, use a regular class instead of a data class.
- `@JvmInline value class` for IDs and amounts costs nothing at runtime. Use it where two same-typed parameters sit next to each other.
- Use `sealed interface` for results and cases, and `when` without `else` so a new case is a compile error.
- Expose `List`, not `MutableList`. A `val` holding a mutable list is still mutable.
- Use `require()` for argument invariants and `check()` for state invariants. Both throw at the point of violation.
- Do not use `!!` in domain code. Model absence in the type, or fail with a meaningful error.
- Extension functions are not a home for domain rules about a type you own. Make them members.

## Java (17+)

- `record` for values and DTOs. Validate in the compact constructor.
- `sealed interface ... permits` with records for case types, and a `switch` pattern match without `default` so a missing case fails to compile (21+).
- Return `List.copyOf(...)` or an unmodifiable view, never the internal list.
- `Optional` is for return values only, not for fields or parameters.
- Lombok: `@Getter` is fine. `@Setter` and `@Data` on entities undo encapsulation. Prefer intention-revealing methods. `@Builder` on a two-field class is over-building.

## Both

- Time: take `Instant`, `LocalDateTime`, or a `Clock` as a parameter. Never call `now()` inside a rule.
- Money: never `double`. Use `BigDecimal` with an explicit scale and rounding mode, or a minor-unit `Long` wrapped in a value class.
