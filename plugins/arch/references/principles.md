# Object-oriented principles (Java · Kotlin)

Apply these at the moment of writing. Repository rules win over this file.
Rule 9 (no pattern without a problem) overrides every other rule. Do not add classes just to satisfy a rule.

## 1. The object that owns the state owns its rules

If the decision that changes a state lives outside the object, nobody guards the invariant. The moment a second caller makes the same decision, the two drift apart.

```java
// ✗ every caller re-implements the cancel condition
if (order.getStatus() == OPEN) { order.setStatus(CANCELED); order.setCanceledAt(now); }
// ✓ the object owns its transition; a wrong condition is fixed in one place
order.cancel(now);
```

Services coordinate: load, tell the object, save. The decision happens inside the object.

**Where this does not apply:** a rule that spans several objects (order and stock together). Putting it in either side makes that side know the other. Put it in a domain service or a policy object.

## 2. Encapsulation

```java
// ✗ the internal list is mutable from outside
public List<OrderLine> getLines() { return lines; }
// ✓ read-only exposure, changes through methods
public List<OrderLine> lines() { return List.copyOf(lines); }
public void addLine(OrderLine line) { /* limit and duplicate checks live here */ }
```

- Use intention-revealing methods instead of setters: `cancel(now)`, not `setStatus(CANCELED)`.
- Keep fields private. Expose only what a caller needs.
- Do not leave validation to callers. The object guards its own invariants.

## 3. Immutable by default

Use `final` or `val` fields. Build a complete object in the constructor, never a half-initialized one. Model state changes as returning a new object first (Kotlin `copy`). If mutation is needed, keep it inside one class.

```kotlin
// ✗ assembled after construction; nobody knows whether the middle state is valid
val o = Order(); o.customerId = id; o.lines = lines
// ✓ complete at construction, validated in init
val o = Order(customerId = id, lines = lines)
```

## 4. Speak in types

Primitives and strings enforce nothing. Let the compiler keep the rule.

| Situation | Java | Kotlin |
|---|---|---|
| ID, money, quantity | `record OrderId(long value)` | `@JvmInline value class OrderId(val value: Long)` |
| Enumerable state | `enum` | `enum` |
| Data differs per case | `sealed interface` + `record` | `sealed class` / `sealed interface` |
| Value bundle | `record` | `data class` |
| Absence | `Optional` | nullable type |

```kotlin
// ✗ swapping the arguments still compiles
fun cancel(orderId: Long, customerId: Long)
// ✓ swapping is a compile error
fun cancel(orderId: OrderId, customerId: CustomerId)
```

With `sealed`, a missing case is a compile error, which beats defensive code. Keep transition rules in one place: the state enum itself or a dedicated class.

**Do not promote everything.** Promote values that cross a boundary (parameters, return values) or that are easy to confuse. In particular, promote when two parameters of the same type sit next to each other. Leave locals and single-method values primitive.

## 5. Tell, don't ask

If you read `obj.getX()` to make a decision and then modify `obj`, the decision belongs inside `obj`.

Getters for queries, serialization, logging, and DTO mapping are fine. This rule applies to decisions only.

## 6. Dependency direction

The domain knows nothing outside itself. Once a web DTO, an ORM annotation, or a framework type enters a rule, that rule cannot be tested without the framework. See `clean-architecture.md`.

- Convert at the boundary. Do not pass controller DTOs deep into the domain.
- Take dependencies through the constructor. No field injection, no service locator, no static access.
- Take time and randomness as arguments.

```java
// ✗ the test depends on today's date
if (expiredAt.isBefore(LocalDateTime.now())) ...
// ✓ time comes in
public boolean isExpired(LocalDateTime at) { return expiredAt.isBefore(at); }
```

## 7. One level of abstraction per function

If "validate the order" and "parse this string" appear in the same function, the levels are mixed. A function is fine when it reads top to bottom in one pass. If it does not, extract named steps.

Do not split by line count. Forty readable lines are fine. Ten unreadable lines should be split.

## 8. Names

Use the domain's words, the ones the team says out loud.

`Manager`, `Handler`, `Processor`, `Util`, `Info`, and `Data` hide responsibility. When nothing better comes to mind, the class usually has two jobs that one word cannot summarize. Booleans start with `is`, `has`, or `can`.

## 9. No pattern without a problem

**Each new abstraction must remove more duplication or branching than the files and indirection it adds.**

Signals that an abstraction is earned:
- The same branch appears in three or more places.
- Adding a case forces edits to several existing files at once.
- Conditions are type checks (`instanceof`, `is`) instead of domain terms.

Typical over-building. Do not create these:
- An interface with one implementation (unless a real test double needs it; name the test)
- A strategy with two branches, or a state hierarchy for three states
- A builder for two constructor arguments
- A factory with one caller, or a facade that delegates one level
- DTO chains that copy fields layer by layer

When you add an abstraction, name in one sentence the duplication it removes. If you cannot write that sentence, do not add it. "It might be extended later" is not a reason. Adding the abstraction when the need arrives is cheaper than carrying an unused one.

## 10. Never swallow failures

```java
// ✗ the failure passes as success
try { external.send(x); } catch (Exception e) { log.error("failed", e); }
```

- Do not catch and only log. Recover, or translate into a meaningful exception.
- Model expected failures (out of stock, validation failure) as return types first. If the caller must branch on it, it is normal flow.
- Do not use `null` to mean "absent".

## Do not

- Restyle existing code without a request. These rules apply to new and changed code only.
- Make structural changes beyond the request. Propose them separately.
- Add comments nobody asked for. Comment only what the code cannot say.
- Multiply classes to follow a rule. Rule 9 comes first.
