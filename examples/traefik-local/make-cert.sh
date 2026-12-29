#!/bin/sh
# Create a throwaway certificate for shop.localhost. Never reuse it elsewhere.
set -eu
cd "$(dirname "$0")/certs"
# MSYS_NO_PATHCONV stops Git Bash on Windows rewriting "/CN=..." as a file path.
MSYS_NO_PATHCONV=1 openssl req -x509 -newkey rsa:2048 -sha256 -nodes -days 90 \
  -keyout local.key -out local.crt \
  -subj "/CN=shop.localhost" \
  -addext "subjectAltName=DNS:shop.localhost,DNS:localhost" \
  -addext "keyUsage=critical,digitalSignature,keyCertSign"
# Traefik runs as an unprivileged user and must be able to read the key.
chmod 644 local.key
echo "Created certs/local.crt and certs/local.key"
