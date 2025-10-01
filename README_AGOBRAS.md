## AgObras - Sistema de Gestión de Costos y Presupuestos de Obra (Odoo 18)

### Alcance
Este README complementa el README principal y documenta:
- Módulos y dependencias
- Instalación y datos demo
- Endpoints REST disponibles (cURL de ejemplo)
- Jobs programados (cron)
- Cómo ejecutar tests (unidad e integración)

### Módulos incluidos
- agobras_base: catálogo, rubros, historial de precios
- agobras_presupuesto: presupuestos, líneas, totales y versiones
- agobras_avance: avances (AvanceJO) y certificados
- agobras_indices: índice CAC y ajuste de precios (versionado)
- agobras_dashboard: EVM mensual (PV/EV/AC), KPIs CPI/SPI y Curva S
- agobras_compras: comparativas RFQ, vínculo PO/stock a líneas de presupuesto
- agobras_contabilidad: imputación de costos en facturas a líneas/certificados
- agobras_cronograma: campos de cronograma en project.task y PV simplificado
- agobras_bim: importación BIM/Revit por API (CSV base64)

### Instalación rápida
1) Copiar módulos a rutas de `addons` y añadir ruta en `config/odoo.conf` (`addons_path`).
2) Reiniciar Odoo y Actualizar aplicaciones.
3) Instalar, al menos, en este orden: `agobras_base`, `agobras_presupuesto`, `agobras_avance`, `agobras_indices`, `agobras_dashboard`. Luego los demás.

Datos demo mínimos quedan instalados con los módulos base (rubros, productos, CAC y presupuesto ejemplo).

### Seguridad y roles
Grupos: admin, jefe_obra, compras, certificados, contabilidad. Los accesos están definidos en cada módulo (`security/ir.model.access.csv`).

### Endpoints REST
Autenticación: sesión de Odoo (cookie) o token de usuario.

- Crear avance (tablet)
  - Método: POST ` /agobras/api/avances`
  - Body (JSON): `{ "date": "2025-10-01", "budget_line_id": 1, "qty_executed": 120, "unit": "m2", "plant": "1", "notes": "..." }`
  - cURL:
    ```bash
    curl -X POST -H "Content-Type: application/json" -b cookie.txt \
      -d '{"date":"2025-10-01","budget_line_id":1,"qty_executed":120,"unit":"m2","plant":"1"}' \
      http://localhost:8069/agobras/api/avances
    ```

- Curva S (PV/EV/AC acumulados)
  - Método: GET ` /agobras/api/dashboard/curva_s?project_id=<ID>&period=monthly`
  - Respuesta: `{ periods: ["YYYY-MM-01",...], pv: [...], ev: [...], ac: [...] }`
  - cURL:
    ```bash
    curl -X GET -H "Content-Type: application/json" -b cookie.txt \
      "http://localhost:8069/agobras/api/dashboard/curva_s?project_id=1&period=monthly"
    ```

- Líneas de presupuesto (por presupuesto y versión)
  - Método: GET ` /agobras/api/presupuesto/<id>/lines?version=ajustada`
  - cURL:
    ```bash
    curl -X GET -H "Content-Type: application/json" -b cookie.txt \
      http://localhost:8069/agobras/api/presupuesto/1/lines?version=ajustada
    ```

- Importación BIM/Revit (CSV base64)
  - Método: POST ` /agobras/api/bim/import`
  - Body (JSON): `{ "file": "<base64-csv>", "project_id": 1 }`
  - CSV esperado: `element_id,description,quantity,unit,category_code,level`
  - cURL (ejemplo simple):
    ```bash
    BASE64=$(base64 -w0 sample_bim.csv)
    curl -X POST -H "Content-Type: application/json" -b cookie.txt \
      -d '{"file":"'"$BASE64"'","project_id":1}' \
      http://localhost:8069/agobras/api/bim/import
    ```

### Jobs programados (cron)
- CAC mensual: crea/usa último índice CAC y genera versión ajustada de presupuestos confirmados con líneas que aplican CAC.
  - Modelo: `agobras.index.cac` → método `_cron_update_cac`
- EVM semanal: recalcula series acumuladas PV/EV/AC.
  - Modelo: `agobras.evm` → método `_compute_monthly`

### Cómo ejecutar tests
Se recomienda entorno con `--test-enable` o `-i` con módulos de AgObras.

Ejemplos (ajustar rutas/DB según entorno):
```bash
odoo -d agobras_db --test-enable -i agobras_base,agobras_presupuesto,agobras_avance,agobras_indices,agobras_dashboard
```

Cobertura de tests esperada (a completar):
- Unidad:
  - Cómputos de `agobras.budget.line` (costos directos/indirectos/impuestos/total)
  - Versionado por CAC sin modificar la versión original
  - Cálculo EVM con dataset sintético
- Integración:
  - Importador BIM (CSV) crea productos y líneas
  - Flujo RFQ → PO → Recepción → Factura vincula `budget_line_id` y refleja AC (cuando se implemente AC)

### Notas y supuestos
- Moneda por defecto: ARS (usar `currency_id` en modelos monetarios)
- Importadores idempotentes por código (`x_code`, `item_code`)
- Campos `x_extra` para datos no mapeados
- Ajuste CAC: factor multiplicador `(CAC_actual / CAC_base)` y versionado automático


