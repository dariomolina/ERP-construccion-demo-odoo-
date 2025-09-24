#!/usr/bin/env bash
set -euo pipefail

# Backup de la base de datos PostgreSQL del servicio `db` usando pg_dump.
# - Lee variables desde .env si existe (POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD).
# - Genera un archivo comprimido con timestamp en ./backups.
#
# Uso:
#   scripts/backup_db.sh [DB_NAME]
# Ejemplos:
#   scripts/backup_db.sh                 # usa POSTGRES_DB de .env o "odoo"
#   scripts/backup_db.sh mydb            # fuerza el nombre de DB

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")"/.. && pwd)"
cd "${PROJECT_DIR}"

# Cargar .env si existe
if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi

DB_NAME="${1:-${POSTGRES_DB:-odoo}}"
BACKUP_DIR="${PROJECT_DIR}/backups"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
OUT_FILE="${BACKUP_DIR}/${DB_NAME}_${TIMESTAMP}.sql.gz"

mkdir -p "${BACKUP_DIR}"

if ! command -v docker >/dev/null 2>&1; then
  echo "[backup_db] docker no encontrado" >&2
  exit 1
fi

echo "[backup_db] Creando dump de  en ${OUT_FILE} ..."
docker compose exec -T db bash -lc "PGPASSWORD=\"$POSTGRES_PASSWORD\" pg_dump -U \"$POSTGRES_USER\" -d \"${DB_NAME}\" -F p --no-owner --no-privileges" | gzip -9 >"${OUT_FILE}"
echo "[backup_db] Listo: ${OUT_FILE}"




