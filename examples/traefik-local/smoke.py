"""Check the running demo: python smoke.py [port]"""
import http.client
import socket
import ssl
import sys
import time
from collections import Counter
from pathlib import Path

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 9443
HOST = "shop.localhost"
TLS = ssl.create_default_context(cafile=Path(__file__).parent / "certs" / "local.crt")


def get(path, host=HOST):
    """Return (status, name of the service that answered). The certificate is verified."""
    conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=5)
    raw = socket.create_connection(("127.0.0.1", PORT), timeout=5)
    conn.sock = TLS.wrap_socket(raw, server_hostname=HOST)
    try:
        conn.request("GET", path, headers={"Host": host})
        response = conn.getresponse()
        body = response.read().decode()
    finally:
        conn.close()
    names = [line[6:] for line in body.splitlines() if line.startswith("Name: ")]
    return response.status, names[0] if names else None


def wait_until_ready(seconds=20):
    deadline = time.monotonic() + seconds
    while True:
        try:
            if get("/")[0] == 200:
                return
        except OSError:
            pass
        if time.monotonic() > deadline:
            sys.exit(f"Nothing healthy on port {PORT}. Is the demo running?")
        time.sleep(0.5)


def main():
    wait_until_ready()
    failed = False
    for label, actual, expected in [
        ("unmigrated path stays on legacy", get("/basket"), (200, "legacy")),
        ("/orders is on the new service", get("/orders"), (200, "orders")),
        ("/orders/42 is on the new service", get("/orders/42"), (200, "orders")),
        ("/orders-archive stays on legacy", get("/orders-archive"), (200, "legacy")),
        ("unknown host is refused", get("/", host="other.localhost"), (404, None)),
        ("catalog splits 9 to 1", Counter(get("/catalog")[1] for _ in range(20)),
         Counter(legacy=18, catalog=2)),
    ]:
        ok = actual == expected
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'}  {label}" + ("" if ok else f": got {actual}, expected {expected}"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
