# Architecture notes

Decisions and design notes on modernizing legacy systems and running them locally.
Every system here is invented. The patterns are real; no employer or client details appear.

```mermaid
flowchart LR
    client[Client] --> proxy[Routing layer]
    proxy -->|migrated paths| new[New services]
    proxy -->|everything else| legacy[Monolith]
```

## Design notes

| Note | Covers |
|---|---|
| [Strangler fig](design-notes/strangler-fig.md) | Routing, data ownership, rollback, when not to use it |
| [Docker local development](design-notes/local-dev-docker.md) | Networks, start-up order, secrets, limits |
| [Traefik local development](design-notes/local-dev-traefik.md) | HTTPS on localhost, router priority, troubleshooting |

## Decisions

| ADR | Decision |
|---|---|
| [0001](adr/0001-strangler-fig-over-rewrite.md) | Replace the monolith route by route, not in one rewrite |
| [0002](adr/0002-one-compose-file-for-local-dev.md) | Run local development from one Compose file |
| [0003](adr/0003-traefik-file-provider.md) | Configure Traefik from files, not the Docker socket |

## Run something

The [Traefik demo](examples/traefik-local/README.md) shows a migration in progress: one
path moved, one split 9 to 1, and the rest still on the monolith.

## Upkeep

Topics come from the [backlog](BACKLOG.md). Each note goes through the
[sanitization checklist](SANITIZATION.md) before it is published.
