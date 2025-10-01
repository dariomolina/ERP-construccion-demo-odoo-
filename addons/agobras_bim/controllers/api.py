import base64
import csv
from io import StringIO
from odoo import http
from odoo.http import request


class AgobrasBIMAPI(http.Controller):
    @http.route("/agobras/api/bim/import", type="json", auth="user", methods=["POST"], csrf=False)
    def import_bim(self, **payload):
        """Importa elementos BIM desde CSV/XML/JSON.
        CSV esperado: element_id,description,quantity,unit,category_code,level
        Opcional: project_id
        """
        content_b64 = payload.get("file")
        project_id = payload.get("project_id")
        if not content_b64:
            return {"error": "file requerido (base64)"}
        data = base64.b64decode(content_b64).decode("utf-8")
        reader = csv.DictReader(StringIO(data))
        created = 0
        for row in reader:
            code = row.get("element_id")
            name = row.get("description")
            uom_name = row.get("unit") or "Unit"
            rubro_code = row.get("category_code")
            qty = float(row.get("quantity") or 0.0)
            rubro = request.env["agobras.rubro"].sudo().search([("code", "=", rubro_code)], limit=1)
            if not rubro:
                rubro = request.env["agobras.rubro"].sudo().create({"name": rubro_code or "Sin Rubro", "code": rubro_code or "N/A"})
            uom = request.env["uom.uom"].sudo().search([("name", "=", uom_name)], limit=1) or request.env.ref("uom.product_uom_unit")
            product = request.env["agobras.product"].sudo().search([("x_code", "=", code)], limit=1)
            if not product:
                product = request.env["agobras.product"].sudo().create({
                    "x_code": code,
                    "name": name,
                    "uom_id": uom.id,
                    "product_type": "material",
                    "category_id": rubro.id,
                })
            if project_id:
                # Crear línea de presupuesto asociada si no existe
                budget = request.env["agobras.budget"].sudo().search([("project_id", "=", int(project_id))], limit=1)
                if budget:
                    existing = request.env["agobras.budget.line"].sudo().search([("budget_id", "=", budget.id), ("item_code", "=", code)], limit=1)
                    if not existing:
                        request.env["agobras.budget.line"].sudo().create({
                            "budget_id": budget.id,
                            "rubro_id": rubro.id,
                            "product_id": product.id,
                            "item_code": code,
                            "description": name,
                            "unit": uom.name,
                            "qty_estimated": qty,
                        })
            created += 1
        return {"created": created}

