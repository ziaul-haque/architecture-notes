# Strangler fig: moving off a monolith

How to replace a legacy application gradually, using an invented online shop.
The decision itself is [ADR-0001](../adr/0001-strangler-fig-over-rewrite.md).
The routing below runs in the [demo](../examples/traefik-local/README.md).

## The shape

```mermaid
flowchart LR
    client[Browser or API client] --> proxy[Routing layer]
    proxy -->|/orders| orders[Orders service]
    proxy -->|/catalog 10%| catalog[Catalog service]
    proxy -->|/catalog 90%| legacy[Monolith]
    proxy -->|everything else| legacy
    orders --> ordersdb[(Orders DB)]
    catalog --> catalogdb[(Catalog DB)]
    legacy --> legacydb[(Legacy DB)]
```

Clients see one address throughout. The routing layer decides who answers.

## One capability, start to finish

```mermaid
stateDiagram-v2
    [*] --> Legacy
    Legacy --> Canary: replacement ready
    Canary --> Legacy: errors or mismatches
    Canary --> Migrated: metrics hold
    Migrated --> Canary: problem found
    Migrated --> Removed: old code deleted
    Removed --> [*]
```

Until the old code is removed, going back is a routing change, as long as the old path
still has current data. After removal, it is a restore. Treat that step as the real
point of no return.

## Data is the hard part

Routing takes an afternoon. Deciding who owns the data takes much longer.

| Stage | Who writes | How the other side reads | Watch for |
|---|---|---|---|
| Shared database | Monolith and service | Same tables | Schema changes now break two systems |
| Service owns, legacy reads | Service | Events or change data capture into the old tables | The copy lags behind |
| Service owns, legacy calls API | Service | API call | Legacy inherits the service's downtime |
| Separated | Service | No legacy reader | Reports that joined the old tables |

A shared database is acceptable as a short stage with an end date. Left in place, it
gives you a distributed monolith: separate deployments that still cannot change
independently.

Avoid writing to both databases from application code. If the second write fails, the
two disagree and nothing reports it. Write once, record the change in an outbox table in
the same transaction, and publish from there.

```mermaid
sequenceDiagram
    participant C as Client
    participant O as Orders service
    participant D as Orders DB
    participant R as Outbox relay
    participant L as Legacy DB
    C->>O: Place order
    O->>D: Save order and outbox row in one transaction
    O-->>C: Accepted
    R->>D: Read unsent rows
    R->>L: Apply change (safe to repeat)
    R->>D: Mark as sent
```

The relay can crash between the last two steps and send a row twice, so applying a
change must be safe to repeat.

## Details that cause trouble

- **Prefix matching is too greedy.** A rule for the prefix `/orders` also captures
  `/orders-archive`. Match on a path boundary.
- **Weighted routing is per request, not per user.** One user can see both versions in a
  single visit. Use sticky sessions, or route by customer, when the versions differ visibly.
- **A canary that writes is not just a routing change.** Requests handled by the new
  service leave data behind. Settle data sync before sending it writes.
- **Falling back to legacy automatically is risky.** If the new service owns the data,
  the old path answers from stale records. Prefer a visible error and a deliberate rollback.
- **Sessions and login come first.** Both sides must accept the same identity before any
  route can move.

## Before removing the old path

- [ ] No requests on the old route for a full business cycle, including month end
- [ ] Batch jobs, reports and exports checked, not only web traffic
- [ ] Data compared between old and new, with differences explained
- [ ] Rollback rehearsed, and the restore that replaces it written down

## When not to use this

- The system is small enough to rewrite in a few weeks.
- Nothing can sit in front of it to redirect calls.
- The goal is cleaner code, not independent releases. Restructure inside the monolith.

## From experience

<!-- TODO(author): the hardest call in a migration you led, what you gave up to make it,
and what you would do differently. No company, client or system names. -->
