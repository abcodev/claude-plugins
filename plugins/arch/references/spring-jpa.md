# Spring and JPA: where structure meets silent data bugs

Load this only when the change touches Spring beans, transactions, JPA entities, or repositories. The common thread is one question: **can data go wrong without an error?**

## Beans and layers

- Use constructor injection: `private final` fields with `@RequiredArgsConstructor`, or the Kotlin primary constructor. No `@Autowired` fields.
- Keep controllers thin: bind, validate the shape, call one application method, map the response. No branching on business state.
- `@Transactional` belongs on application services, never on controllers.

## Transaction boundaries

- **No external calls inside a transaction** (HTTP, S3, mail, messaging). A slow partner holds a DB connection the whole time, and the pool runs dry. Wrap only the DB work, with `TransactionTemplate` or a separate bean method, and call outside it.
- **Self-invocation skips the proxy.** Calling a `@Transactional` method from the same class does not start a transaction. The annotation then gives a false signal. Call it through another bean or through the injected self proxy.
- **Do not record a failure inside the transaction that is failing.** It rolls back with everything else. Record it in `REQUIRES_NEW` or after the rollback.
- Reads use `readOnly = true`. A common convention is class-level `readOnly = true` with write methods overriding it. Follow the repository's choice.
- Lazy loading outside the transaction throws `LazyInitializationException`, or silently runs extra queries with open-in-view. Fetch what the response needs inside the boundary.

## Partial updates

The most common silent data loss:

- A PATCH implemented as a full overwrite wipes fields the client did not send.
- `null` must mean exactly one thing per field: "unchanged" or "clear." Make the code match what the API docs promise.
- Do not collapse empty string and `null` with `hasText()` when clearing a value must be possible.
- When several fields depend on each other, compute the target state from the request once, then apply it. Order-dependent update blocks break when someone reorders them.

## Dirty checking

- A managed entity whose setter is called is updated at flush, even if you only meant to compute something. Do not mutate entities you loaded for reading.
- Prefer intention-revealing entity methods over setters, which also makes accidental updates visible.

## Cascades and soft delete

- `CascadeType.ALL` and `orphanRemoval = true` can delete rows when a collection is replaced. Make sure that is intended.
- Soft delete annotations (`@SQLDelete`, `@SQLRestriction` or `@Where`) are not inherited from `@MappedSuperclass` in many setups. Declare them on each entity, or a `delete()` becomes a hard delete.
- Native queries ignore `@SQLRestriction`. Add `deleted_at IS NULL` yourself, or name the method `...IncludingDeleted`.
- When soft-deleting a parent and its children, delete the parent last, or restricted joins hide the children.
- A unique constraint plus soft delete means a deleted row still occupies the slot.

## Queries

- **N+1:** repository calls inside loops or streams, or lazy collections walked in a loop. Load in bulk (`findAllById`, a fetch join, `@EntityGraph`, batch size) and map in memory.
- A fetch join on a collection combined with pagination silently paginates in memory.
- Required filters (tenant, owner, soft delete) are the ones most often missing in new queries.
- A bulk `@Modifying` query leaves the persistence context stale. Decide on `clearAutomatically`.

## Entities

- Base `equals`/`hashCode` on the identifier, with care for unsaved entities. Never base them on mutable fields or collections.
- An entity field that exists in the DDL but is not mapped makes a feature silently disappear.
- Ship entity changes and migrations together. Never edit an applied migration. Validation at startup fails, and app-only rollback becomes impossible.

## Exceptions

Raise domain or application exceptions that the global handler maps to the right status. A raw `RuntimeException` or `IllegalArgumentException` becomes a 500 for what is really a 400 or 403.
