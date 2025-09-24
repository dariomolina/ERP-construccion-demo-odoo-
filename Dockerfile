# syntax=docker/dockerfile:1

# Imagen extendida de Odoo para desarrollo (y producción ligera)
# - Instala dependencias del sistema para compilar librerías Python opcionales
# - Permite instalar requirements adicionales de Python si se provee requirements.txt
# - Copia addons personalizados a /mnt/extra-addons
# - Corre como usuario no-root (odoo)
# NOTA: No almacenar secretos en la imagen. Usar variables de entorno/secretos de orquestador.
ARG ODOO_VERSION=18.0
FROM odoo:${ODOO_VERSION}

USER root

# Dependencias del sistema para compilar ruedas y soportar addons comunes
# Nota: se evita instalar libpq-dev para no entrar en conflicto con libpq5 de PGDG
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      build-essential \
      libxml2-dev libxslt1-dev \
      libldap2-dev libsasl2-dev \
      libjpeg-dev zlib1g-dev libffi-dev \
      curl ca-certificates; \
    rm -rf /var/lib/apt/lists/*

# Instalar requirements opcionales si el archivo existe y no está vacío
COPY requirements.txt /tmp/requirements.txt
RUN set -eux; \
    if [ -s /tmp/requirements.txt ]; then \
      python3 -m pip install --no-cache-dir --break-system-packages -r /tmp/requirements.txt; \
    fi; \
    rm -f /tmp/requirements.txt

# Copiar addons personalizados (si existen) a la ruta de extra-addons
COPY addons/ /mnt/extra-addons/

# Asegurar permisos correctos y ejecutar como usuario no-root
RUN chown -R odoo:odoo /mnt/extra-addons
USER odoo

# Variables de entorno útiles
# ODOO_RC: ubicación del archivo de configuración montado por docker-compose
# PYTHONUNBUFFERED: logs inmediatos a stdout (útil en contenedores)
ENV ODOO_RC=/etc/odoo/odoo.conf \
    PYTHONUNBUFFERED=1

# Puerto por defecto de Odoo (HTTP)
EXPOSE 8069

# El comando por defecto se hereda de la imagen oficial (entrypoint de Odoo)

# Build:
#   docker build -t myorg/odoo:18 .
# Run local con compose:
#   docker compose up --build

