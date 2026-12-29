# Demo: strangler fig routing with Traefik

An invented shop, part-way through a migration. Three small containers stand in for the
monolith and two new services, and each reply names the one that answered.

| Path | Answered by |
|---|---|
| `/orders` | New orders service |
| `/catalog` | Monolith 9 times in 10, new catalog service once |
| Anything else, including `/orders-archive` | Monolith |

## Run it

You need Docker with Compose, OpenSSL, and Python 3 for the checks. On Windows, use Git Bash.

```sh
./make-cert.sh
docker compose up -d --wait
python smoke.py
```

Then open <https://shop.localhost:9443/orders>. The browser warns about the certificate
because it is self-signed.

If port 9443 is taken, run `HTTPS_PORT=9543 docker compose up -d --wait`, then
`python smoke.py 9543`.

## Try a rollback

In [dynamic/routes.yml](dynamic/routes.yml), change the `orders` router's `service` from
`orders` to `legacy`, then run `docker compose restart traefik`. Orders are back on the
monolith, and no application was redeployed.

## See a failure

Run `docker compose stop orders` and wait a few seconds. `/orders` returns 503 instead of
quietly falling back to the monolith. The
[design note](../../design-notes/strangler-fig.md#details-that-cause-trouble) explains why.

## Clean up

```sh
docker compose down
```
