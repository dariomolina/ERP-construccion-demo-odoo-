#!/usr/bin/env bash
set -euo pipefail

# Healthcheck básico del stack local:
# 1) HTTP 200 en /web/login
# 2) DB lista via pg_isready
# Variables opcionales: ODOO_HOST (default localhost), ODOO_PORT (default 8069)

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")"/.. && pwd)"
cd "${PROJECT_DIR}"

ODOO_HOST="${ODOO_HOST:-localhost}"
ODOO_PORT="${ODOO_PORT:-8069}"

http_ok() {
  curl -fsS "http://${ODOO_HOST}:${ODOO_PORT}/web/login" >/dev/null
}

db_ok() {
  docker compose exec -T db pg_isready -U "${POSTGRES_USER:-odoo}" -d "${POSTGRES_DB:-odoo}" >/dev/null 2>&1
}

if http_ok && db_ok; then
  echo "healthy"
  exit 0
else
  echo "unhealthy"
  exit 1
fi




