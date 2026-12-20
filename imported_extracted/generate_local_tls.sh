#!/usr/bin/env bash
set -euo pipefail
mkdir -p certs
openssl req -x509 -newkey rsa:4096 -sha256 -days 365 -nodes \
  -keyout certs/server.key -out certs/server.crt \
  -subj "/CN=TVTradutorCyberShieldLocal"
chmod 600 certs/server.key
echo "Certificado TLS 4096-bit gerado em certs/server.crt e certs/server.key"
echo "Use: export TLS_CERT_FILE=certs/server.crt TLS_KEY_FILE=certs/server.key"
