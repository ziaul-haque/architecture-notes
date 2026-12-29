# ADR-0003: Configure Traefik from files, not the Docker socket

- Status: Accepted
- Date: 2026-12-29
- System: an invented online shop used throughout these notes

## Context

Traefik can discover routes from container labels. To do that it needs access to the
Docker API, usually by mounting `/var/run/docker.sock`. Anyone who controls a process
with that access can start a privileged container and take over the host. Mounting the
socket read-only does not help: the file is read-only, but the API behind it is not.

The proxy is also the one container that accepts outside connections.

## Decision

Use Traefik's file provider. Routes live in version-controlled YAML mounted read-only,
and Traefik gets no Docker access. The dashboard stays off.

## Alternatives considered

| Option | Why not |
|---|---|
| Docker labels with the socket mounted | Convenient, but gives the exposed container control of the host |
| Labels through a socket proxy | Limits which API calls work. Reasonable when many services come and go, but it is one more component to configure correctly |
| Nginx | Works well. Traefik was preferred for weighted services and routing expressed as data |

## Consequences

- Every route is visible in one place and reviewed like code, which suits a migration.
- Adding a service means editing a file as well as the Compose definition.
- Changes need a Traefik restart here because file watching is off.

See the [Traefik local development note](../design-notes/local-dev-traefik.md).
