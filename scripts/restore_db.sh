#!/usr/bin/env bash
set -euo pipefail

# Restauración de la base de datos desde un archivo .sql.gz hacia el servicio `db`.
# - Elimina si existe y recrea la DB destino.
# - Lee credenciales desde .env si está presente.
#
# Uso:
#   scripts/restore_db.sh backups/archivo.sql.gz [DB_NAME]

if [[ $# -lt 1 ]]; then
  echo "Uso: $0 backups/archivo.sql.gz [DB_NAME]" >&2
  exit 1
fi

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")"/.. && pwd)"
cd "${PROJECT_DIR}"

if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi

DUMP_FILE="$1"
DB_NAME="${2:-${POSTGRES_DB:-odoo}}"

if [[ ! -f "$DUMP_FILE" ]]; then
  echo "[restore_db] No existe el archivo: $DUMP_FILE" >&2
  exit 1
fi

echo "[restore_db] Restaurando en  desde ${DUMP_FILE} ..."
docker compose exec -T db bash -lc "PGPASSWORD=\"$POSTGRES_PASSWORD\" dropdb -U \"$POSTGRES_USER\" --if-exists \"${DB_NAME}\""
docker compose exec -T db bash -lc "PGPASSWORD=\"$POSTGRES_PASSWORD\" createdb -U \"$POSTGRES_USER\" \"${DB_NAME}\""

gzip -cd "$DUMP_FILE" | docker compose exec -T db bash -lc "PGPASSWORD=\"$POSTGRES_PASSWORD\" psql -U \"$POSTGRES_USER\" -d \"${DB_NAME}\" -v ON_ERROR_STOP=1"

echo "[restore_db] Restauración completada."




