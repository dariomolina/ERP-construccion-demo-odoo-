#!/usr/bin/env bash
set -euo pipefail

# Backup del filestore de Odoo (directorio /var/lib/odoo en el contenedor).
# - Genera un tar.gz con timestamp en ./backups.
# - Requiere que el servicio `odoo` esté en ejecución.
#
# Uso:
#   scripts/backup_odoo_filestore.sh

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")"/.. && pwd)"
cd "${PROJECT_DIR}"

BACKUP_DIR="${PROJECT_DIR}/backups"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
OUT_FILE="${BACKUP_DIR}/filestore_${TIMESTAMP}.tar.gz"

mkdir -p "${BACKUP_DIR}"

echo "[backup_filestore] Empaquetando filestore en ${OUT_FILE} ..."
docker compose exec -T odoo bash -lc "tar -C /var/lib -czf - odoo" >"${OUT_FILE}"
echo "[backup_filestore] Listo: ${OUT_FILE}"




