# Docker local development: a stack that starts the same way everywhere

What goes into a Compose setup so that one command works on a new machine.
The decision is [ADR-0002](../adr/0002-one-compose-file-for-local-dev.md).

## Networks

```mermaid
flowchart LR
    dev[Developer machine] -->|127.0.0.1 only| proxy
    subgraph edge
        proxy[Proxy]
    end
    subgraph apps [apps: internal]
        api[API]
        worker[Worker]
    end
    subgraph data [data: internal]
        db[(Database)]
        cache[(Cache)]
    end
    proxy --> api
    api --> db
    api --> cache
    worker --> db
```

- `internal: true` removes the route out, so a service that quietly depends on the
  internet fails on your machine instead of in production.
- The proxy never joins `data`, so it has no path to the database.
- Write `127.0.0.1:9443:8443`, not `9443:8443`. The short form listens on every network
  interface, which includes the café Wi-Fi.

## Start-up order

`depends_on` alone waits for a container to start, not for the software in it to be
ready. Use conditions:

```mermaid
flowchart LR
    db[(Database)] -->|service_healthy| migrate[Run migrations]
    migrate -->|service_completed_successfully| api[API]
    api -->|service_healthy| proxy[Proxy]
```

```yaml
services:
  db:
    image: postgres:18.1
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets: [db_password]
    healthcheck:
      # Without -h this can pass against the temporary server used during first-time setup.
      test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "postgres"]
      interval: 5s
      timeout: 3s
      retries: 10

  migrate:
    build: .
    command: ["./migrate"]
    depends_on:
      db: { condition: service_healthy }

  api:
    build: .
    depends_on:
      migrate: { condition: service_completed_successfully }

secrets:
  db_password:
    file: ${SECRETS_DIR:?set SECRETS_DIR to a folder outside the repository}/db_password
```

Migrations run as their own step. If the API ran them at start-up, two copies could race.
This ordering applies to `docker compose up`; services must still handle a database that
restarts later.

## Secrets

- Mount them as files. Environment variables show up in `docker inspect` and often in
  crash reports.
- Keep them outside the repository. If the folder is synced to cloud storage,
  `.gitignore` does not stop the upload.
- Generate them with a script, so nobody shares a password in chat.

## Limits worth setting

| Setting | What it prevents |
|---|---|
| `read_only: true` with a `tmpfs` for `/tmp` | Hidden state written inside the container |
| `cap_drop: [ALL]` | Privileges the service never needed |
| `no-new-privileges:true` | Gaining privileges through setuid programs |
| Memory and process limits | One runaway service freezing the laptop |
| Log size limits | A chatty service filling the disk |

Some official database images need a few capabilities added back to prepare their data
folder on first start.

## Windows and macOS

- Bind mounts cross a virtual machine boundary and are slow for folders with many small
  files. Keep dependency folders in named volumes, or keep the code inside WSL 2.
- File change events may not reach the container. Do not rely on hot reload until you
  have seen it work.
- Shell scripts checked out with Windows line endings fail with confusing "not found"
  errors. Set `eol=lf` in `.gitattributes`.
