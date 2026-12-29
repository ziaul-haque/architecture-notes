# Traefik local development: HTTPS and routing on localhost

One proxy in front of every local service, with the same routing ideas used in production.
The decision is [ADR-0003](../adr/0003-traefik-file-provider.md), and there is a
[working example](../examples/traefik-local/README.md).

## Request path

```mermaid
flowchart LR
    browser[Browser] -->|HTTPS, port 9443| entry[Entry point<br/>websecure]
    subgraph traefik [Traefik]
        entry --> router{Router<br/>host + path}
        router --> middleware[Middleware<br/>optional]
        middleware --> service[Service<br/>servers + weights]
    end
    service --> app[Container]
```

| Piece | Question it answers |
|---|---|
| Entry point | Which port is open? |
| Router | Which request is this? |
| Middleware | What changes on the way through? |
| Service | Who handles it? |

The split between static and dynamic configuration causes the most confusion. Entry points
and providers are static and read at start-up. Routers, middleware, services and
certificates are dynamic.

## Hostnames without editing the hosts file

Browsers treat names ending in `.localhost` as the local machine, so
`shop.localhost` works with no setup. Other programs may not: many use the operating
system's lookup instead. With curl, be explicit:

```sh
curl --cacert certs/local.crt \
  --resolve shop.localhost:9443:127.0.0.1 https://shop.localhost:9443/orders
```

## Certificates

A self-signed certificate is enough for scripts that can be told to trust it. For a
browser without warnings, use [mkcert](https://github.com/FiloSottile/mkcert), which
creates a local authority and adds it to your trust store. Never share its root key:
whoever has it can impersonate any site to your machine.

List hostnames explicitly. Wildcards directly under a top-level name, such as
`*.localhost`, are rejected by some clients.

## Router priority

By default, Traefik tries longer rules first. That works until someone adds a condition to a
rule and changes the order by accident. When rules overlap, set `priority` yourself. In
the demo, migrated paths are 100 and the catch-all is 1.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| 404 from Traefik | No router matched. Check the host, then the path |
| 502 | A router matched, but the container refused the connection. Often the wrong port, or an app listening only on its own `127.0.0.1` |
| 503 | Every server behind the service failed its health check |
| Certificate for "TRAEFIK DEFAULT CERT" | Your certificate did not load, or no `tls` store points to it |
| Edited route has no effect | File watching is off, or events are not crossing the bind mount. Restart Traefik |
