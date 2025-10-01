# Guía de despliegue a producción

Esta guía resume decisiones y snippets para ejecutar Odoo en producción con buenas prácticas.

## Infraestructura
- **VM única (simple)**: Docker Compose en 1 VM (CPU >= 4 vCPU, RAM >= 8GB). Fácil y económico. SPOF.
- **Múltiples VMs (alta disponibilidad)**: Separar Postgres, Odoo y proxy. Opcional réplica de Postgres.
- **Orquestadores**:
  - Docker Swarm: sencillo, rolling updates, secretos.
  - Kubernetes: más potente (HPA, ServiceMesh), más complejidad.

## Reverse proxy + SSL
Usa Nginx o Traefik frente a Odoo (puerto interno 8069).

### Nginx mínimo
```
server {
    listen 80;
    server_name ejemplo.tu_dominio.com;
    location / {
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_pass http://127.0.0.1:8069;
    }
}
```
Usa Let's Encrypt (Certbot o acme.sh) para SSL y redirige a 443.

### Traefik (Docker labels)
En `docker-compose.yml` añade etiquetas al servicio `odoo` y un entrypoint TLS. Ejemplo:
```
services:
  odoo:
    labels:
      - traefik.enable=true
      - traefik.http.routers.odoo.rule=Host(`ejemplo.tu_dominio.com`)
      - traefik.http.routers.odoo.entrypoints=websecure
      - traefik.http.routers.odoo.tls.certresolver=letsencrypt
      - traefik.http.services.odoo.loadbalancer.server.port=8069
```

## Odoo workers (producción)
- Fórmula orientativa: workers = (CPU * 2) + 1. Ajusta `limit_time_cpu`, `limit_time_real` y `limit_request` según carga.
- Habilita `workers > 0` en `odoo.conf`. Ejemplo en VM 4 vCPU:
```
workers = 9
limit_time_cpu = 60
limit_time_real = 120
limit_request = 8192
```
- Activa `proxy_mode = True` si hay proxy delante.

## PostgreSQL (producción)
- Aumenta `shared_buffers` (~25% RAM), `work_mem` y `effective_cache_size`.
- Respaldos:
  - `pg_dump` diarios + retención (7-30 días).
  - Opcional: WAL archiving + réplica standby.
- Monitoreo: pg_stat_statements, logs lentos (200-500ms).

## Backups y retención
- Ejecuta los scripts como cron en el host o contenedor dedicado (e.g., `backup_db.sh` y `backup_odoo_filestore.sh`).
- Subir a almacenamiento externo (S3/Backblaze) con credenciales de solo escritura.
- Política de retención: 7 diarios, 4 semanales, 12 mensuales.

## Monitorización y logging
- Métricas: Prometheus + Grafana (node_exporter, postgres_exporter, traefik). O soluciones SaaS (Datadog, New Relic).
- Logs centralizados: enviar stdout de contenedores a ELK/Graylog o Cloud Logging.
- Alertas: salud HTTP, tiempos de respuesta, errores 5xx, tasa de excepciones (Sentry).

## Despliegues sin downtime (orientativo)
1. Backup DB y filestore.
2. Activar mantenimiento en el proxy (retornar 503 o página estática).
3. `docker compose pull && docker compose up -d` con nueva versión.
4. Ejecutar actualizaciones de módulos:
```
docker compose exec odoo odoo -u all -d <DB_NAME> --stop-after-init
```
5. Desactivar mantenimiento.

## Actualizaciones de Odoo
- Prueba en staging con snapshot de la DB.
- Revisa notas de versión y módulos incompatibles.
- Realiza migraciones de datos si cambias de versión mayor (OpenUpgrade u Odoo.sh).

## Secretos en producción
- Usa un Secret Manager (Vault, AWS Secrets Manager, GCP Secret Manager).
- No almacenes credenciales en el repo. Inyecta como variables de entorno/secretos del orquestador.

## Checklist pre-producción
- Dominio y SSL configurados.
- Backups automáticos y restauración probada.
- `workers` configurados correctamente.
- Monitorización (métricas, logs) y alertas.
- Sentry habilitado y recibiendo eventos.
- Tests de regresión ejecutados en staging.
- Procedimiento de rollback listo (usar imagen previa/tag).










