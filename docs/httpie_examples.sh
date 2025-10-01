#!/usr/bin/env bash

# Autenticación sugerida: pre-loguearse y reutilizar cookie (cookie.txt)

# Crear avance
http POST :8069/agobras/api/avances \ 
  Content-Type:application/json \ 
  <(echo '{"date":"2025-10-01","budget_line_id":1,"qty_executed":120,"unit":"m2","plant":"1"}')

# Curva S
http GET :8069/agobras/api/dashboard/curva_s project_id==1 period==monthly

# Líneas de presupuesto (versión ajustada)
http GET :8069/agobras/api/presupuesto/1/lines version==ajustada

# Importación BIM CSV (base64)
BASE64=$(base64 -w0 sample_bim.csv)
http POST :8069/agobras/api/bim/import Content-Type:application/json <(echo '{"file":"'"$BASE64"'","project_id":1}')


