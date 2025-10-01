from odoo import http
from odoo.http import request


class AgobrasAvanceAPI(http.Controller):
    @http.route("/agobras/api/avances", type="json", auth="user", methods=["POST"], csrf=False)
    def create_progress(self, **payload):
        """Crea un avance rápido desde tablet.
        Payload esperado (JSON):
        {"date": "YYYY-MM-DD", "budget_line_id": id, "qty_executed": float, "unit": "m2", "plant": "1", "notes": "..."}
        """
        values = {
            "date": payload.get("date"),
            "budget_line_id": payload.get("budget_line_id"),
            "qty_executed": payload.get("qty_executed"),
            "unit": payload.get("unit"),
            "plant": payload.get("plant"),
            "notes": payload.get("notes"),
            "rubro_id": payload.get("rubro_id"),
        }
        rec = request.env["agobras.progress"].sudo().create(values)
        return {"id": rec.id, "percent_of_line": rec.percent_of_line}

