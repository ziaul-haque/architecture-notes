# ADR-0002: Run local development from one Compose file

- Status: Accepted
- Date: 2026-12-29
- System: an invented online shop used throughout these notes

## Context

A developer needs the proxy, several services and their data stores to work on one
feature. Hand-installed dependencies drift between machines, and setup instructions
go stale without anyone noticing.

## Decision

Keep one `compose.yaml` in the repository as the definition of the local stack.

- Pin every image to an exact version. Never use `latest`.
- Give long-running services a health check, and make dependents wait on it.
- Publish only the proxy, and only on `127.0.0.1`.
- Use Compose profiles for optional parts such as test runners.
- Keep secrets in files outside the repository.

## Alternatives considered

| Option | Why not |
|---|---|
| Services installed on each machine | Versions drift, and two projects cannot need different ones |
| Local Kubernetes | Closer to a Kubernetes production, but more to learn and run. Worth it when manifests or operators are what is being developed |
| Shared development environment | No local cost, but one person's broken change blocks everyone |

## Consequences

- A new machine needs a container runtime, the repository and one command.
- Pinned versions need deliberate, regular updates.
- The full stack uses real memory, so services need limits.
- Compose is not production. It does not test scaling, rollout or cloud identity.

See the [Docker local development note](../design-notes/local-dev-docker.md).
