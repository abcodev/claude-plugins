# Clean architecture, applied lightly

The goal is one rule: **source dependencies point toward the domain.** Hexagonal, onion, and clean architecture are different drawings of that rule. You do not need the full drawing to get the benefit, and an unneeded port costs as much as a missing one.

## The dependency rule

```
adapter (web, persistence, messaging, external clients)
   └──> application (use cases: load → tell → save → publish)
           └──> domain (entities, value objects, policies)
```

| Layer | May import | Must not import |
|---|---|---|
| domain | the language standard library, other domain types | Spring, JPA/Jakarta Persistence, Jackson, web DTOs, adapter packages, `now()` |
| application | domain, its own port interfaces | controllers, web DTOs, ORM entities (when they are separate from the domain) |
| adapter | anything it needs | being imported by domain or application |

Check it, do not eyeball it. Run `${CLAUDE_PLUGIN_ROOT}/scripts/check_deps.py`. Paths and forbidden imports come from `.claude/arch.json` when the repository has one.

## Pragmatic exceptions: say which one you chose

Many working codebases deliberately bend the rule. Bending is fine if it is a decision rather than an accident. Identify which of these the repository has chosen and follow it:

- **JPA entity as domain model.** `@Entity` sits on the domain class. Accept it. Still keep business rules in the entity's methods, and keep Spring services, web DTOs, and repositories out of it.
- **Layered (controller → service → repository), no separate domain package.** Accept it. Apply the rule inside the service layer: rules move into entities and value objects, and services coordinate.
- **Spring annotations on use cases** (`@Service`, `@Transactional`). Usually acceptable. The transaction boundary has to live somewhere, and application is the right layer.

Never introduce a full layer split inside a change that did not ask for it.

## When to create a port (an interface the inner layer owns)

Create one when **at least one** of these is true now, not someday:

1. The outer system is a real variation point: two implementations exist or are being written (two payment gateways, two notification channels).
2. A test needs a fake the inner layer can call, and that fake is actually written in this change or already exists.
3. The outer system is unstable or slow (a third-party HTTP API), and the inner layer must not know its client library, exception types, or DTOs.

Do not create one when:

- The only implementation is your own database through Spring Data. The repository interface already is the port; do not wrap it again.
- The interface mirrors one class method for method and nothing else will ever implement it.
- The reason is "clean architecture says so."

## Where translation happens

Translate once at each boundary, not layer by layer.

- **Web → application:** the controller maps the request DTO to a command or to domain values. The domain never sees the request DTO.
- **Application → web:** map domain objects to a response DTO in the controller or a query service. Do not put presentation fields on entities.
- **Persistence:** when the ORM model is separate from the domain, keep the mapping functions private to the persistence adapter. Do not expose mappers as public utilities.
- **External APIs:** wrap the client in an adapter that returns domain types or a result type. Third-party exceptions stop at the adapter.

A DTO that looks like the entity is not duplication. It is the boundary doing its job. A chain of three DTOs copying the same fields across internal layers is duplication.

## Reads are allowed to be simpler

Queries that only display data may skip the domain model: a query service or repository projection straight into a response DTO is fine. The dependency rule protects business rules, and pure reads have none.

## Package by feature first

Prefer `order/{domain,application,adapter}` over `domain/order`, `service/order`, `controller/order`. A change to one feature then touches one directory. Follow whatever the repository already does. Do not reorganize packages in a feature change.

## Smells to report

- Domain imports a framework, ORM, or adapter type (🔴 when the repository declares a pure domain; otherwise 🟡).
- A lower layer calls a higher layer: repository → service, domain → application.
- One adapter imports another adapter's internals instead of going through the application layer.
- A port with one implementation and no test double (over-built; suggest inlining).
- An external client's exception or DTO leaking into application or domain code (under-built; suggest an adapter).
- Business rules in a controller, a scheduler, or a message listener.
