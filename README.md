# ERP Odoo - Entorno local con Docker Compose

Este repositorio provee un entorno reproducible para desarrollo de Odoo usando Docker Compose, con base de datos PostgreSQL, Odoo, y pgAdmin opcional. Incluye scripts de backup/restore, healthchecks, integración opcional con Sentry y pipelines CI/CD de ejemplo.

## Requisitos
- Docker y Docker Compose v2
- 4 GB RAM libres recomendados

## Inicio rápido (dev)
1. Copia `.env.example` a `.env` y completa secretos:
   - `POSTGRES_PASSWORD`, `ADMIN_PASSWD`
2. Levanta los servicios:
```bash
docker compose up --build -d
```
3. Accede a Odoo en `http://localhost:8069`.

### Inicialización de base de datos
La primera vez (o si la base `odoo` quedó vacía/inconsistente) inicializa así:

- Opción A) Inicializar la base `odoo` por CLI (recomendado)
```bash
# 1) Parar Odoo para liberar conexiones
docker compose stop odoo

# 2) Dropear si existe y recrear la DB "odoo"
docker compose exec db bash -lc 'dropdb -U "$POSTGRES_USER" --force --if-exists odoo || true'
docker compose exec db bash -lc 'createdb -U "$POSTGRES_USER" odoo'

# 3) Arrancar Odoo y ejecutar la inicialización del módulo base
docker compose start odoo
docker compose exec odoo odoo -d odoo -i base --without-demo=all --stop-after-init
```

- Opción B) Crear una nueva base desde la UI
```bash
# Asegura que no exista una "odoo" previa
docker compose exec db bash -lc 'dropdb -U "$POSTGRES_USER" --force --if-exists odoo || true'
# Luego visita: http://localhost:8069/web/database/manager y crea la DB
```

### Nota sobre healthchecks de Docker
Para simplificar y evitar falsos negativos en el arranque, los healthchecks de Docker fueron removidos en dev y prod. Verifica la salud manualmente con:
```bash
# 1) Conectividad HTTP (Odoo)
curl -fsS http://localhost:8069/ >/dev/null && echo ok || echo fail

# 2) Estado de contenedores
docker compose ps

# 3) Logs de Odoo y Postgres
docker compose logs -n 100 odoo db

# 4) Readiness de Postgres (desde el contenedor)
docker compose exec db pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"
```

### Servicios
- Odoo: `http://localhost:8069`
- pgAdmin: `http://localhost:5050` (email/pass en `.env`)

### Addons personalizados
Coloca tus módulos en `./addons`. Se montan en `/mnt/extra-addons` dentro del contenedor.

## Instalación de módulos personalizados
Tus módulos deben vivir en `./addons/<nombre_modulo>`. Este repo ya incluye ejemplos:
- `construction_budget`
- `construction_tracking`
- `material_price_index`

- Instalación por UI:
  1) Activa Modo Desarrollador (Settings → Developer Mode).
  2) Apps → `Update Apps List` → `Update`.
  3) Busca el módulo (p. ej. “Construction Budget”) y pulsa `Install`.

- Instalación por CLI (rápida):
```bash
docker compose exec odoo odoo -d odoo -i construction_budget,construction_tracking,material_price_index --stop-after-init
```

- Actualizar un módulo tras cambios de código:
```bash
docker compose exec odoo odoo -d odoo -u construction_budget --stop-after-init
```

Notas:
- No es necesario reconstruir la imagen al cambiar código Python de un módulo montado por volumen; sí debes actualizar el módulo (`-u`) para aplicar cambios en modelos/vistas.
- Si agregas dependencias Python nuevas (requirements.txt), entonces reconstruye:
```bash
docker compose -f docker-compose.yml -f docker-compose.override.yml build
```

### Logs
Los logs se emiten a stdout/stderr. Para verlos:
```bash
docker compose logs -f odoo db
```

### Healthcheck manual
```bash
scripts/healthcheck.sh
```

### Backups
- Base de datos:
```bash
scripts/backup_db.sh [DB_NAME]
```
- Restauración:
```bash
scripts/restore_db.sh backups/odoo_YYYYmmdd_HHMMSS.sql.gz [DB_NAME]
```
- Filestore:
```bash
scripts/backup_odoo_filestore.sh
```

## Integración con Sentry (opcional)
- Exporta `SENTRY_DSN` en `.env`.
- (Opcional) Carga el módulo server-wide agregando en `docker-compose.override.yml`:
  - `ODOO_SERVER_WIDE_MODULES=web,sentry_init`
- Variables soportadas: `SENTRY_DSN`, `SENTRY_ENVIRONMENT`, `SENTRY_RELEASE`, `SENTRY_TRACES_SAMPLE_RATE`.

## CI/CD
- `/.github/workflows/ci.yml`: Lint, build y verificación básica del stack.
- `/.github/workflows/deploy-staging.yml`: Build & push de imagen y deploy a un servidor staging por SSH.

## Producción
Lee `DEPLOYMENT.md` para guía de arquitectura, proxy (Nginx/Traefik + SSL), escalado de workers, backups, monitorización y logging centralizado.

## Comandos útiles
```bash
# Subir y reconstruir
docker compose up -d --build

# Apagar y limpiar volúmenes (¡borra datos!)
docker compose down -v

# Ejecutar shell dentro de Odoo
docker compose exec odoo bash

# Ejecutar actualización de módulos
docker compose exec odoo odoo -u all -d <DB_NAME> --stop-after-init
```

## Seguridad y secretos
- Nunca subas `.env` al repositorio.
- En producción, usa un Secret Manager (Vault, AWS Secrets Manager, etc.).

## Licencia
LGPL-3 (ajusta a tus necesidades).
