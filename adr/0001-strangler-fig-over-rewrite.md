# ADR-0001: Replace the monolith route by route, not in one rewrite

- Status: Accepted
- Date: 2026-12-29
- System: an invented online shop used throughout these notes

## Context

The shop is one application with one database. Orders change weekly, and every
change ships the whole application. The business cannot stop feature work for a
rewrite, and nobody fully knows what the old code does.

## Decision

Put a routing layer in front of the monolith and move one capability at a time
behind it. For each capability:

1. Route all traffic through the proxy with no change in behaviour.
2. Build the replacement and send it a small share of traffic.
3. Move the remaining traffic, then data ownership.
4. Delete the old code. A capability is not migrated until this is done.

Start with a capability that changes often and has few writers. The first move
should prove the process, not tackle the hardest domain.

## Alternatives considered

| Option | Why not |
|---|---|
| Full rewrite, single cutover | No value until the end, and all the risk lands on one day |
| Modular monolith only | Improves the code, but does not separate deployments. Often still the right first step, and enough if independent releases are not needed |
| Extract shared libraries | Moves code around without separating data or releases |

## Consequences

- Each step ships on its own, and a routing change can undo it while the old path
  still has current data.
- Two implementations run side by side, so both need monitoring and support.
- The proxy becomes critical infrastructure.
- Stopping halfway is the main risk. Every migration needs a removal date and an owner.

See the [strangler fig design note](../design-notes/strangler-fig.md).
