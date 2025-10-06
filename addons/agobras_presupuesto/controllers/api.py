from odoo import http
from odoo.http import request


class AgobrasPresupuestoAPI(http.Controller):
    @http.route("/agobras/api/presupuesto/<int:budget_id>/lines", type="json", auth="user", methods=["GET"], csrf=False)
    def budget_lines(self, budget_id, version=None, **kw):
        domain = [("budget_id", "=", budget_id)]
        if version:
            domain.append(("cost_type", "=", version))
        lines = request.env["agobras.budget.line"].sudo().search(domain)
        res = []
        for l in lines:
            res.append({
                "id": l.id,
                "item_code": l.item_code,
                "description": l.description,
                "unit": l.unit,
                "qty_estimated": l.qty_estimated,
                "unit_price_material": l.unit_price_material,
                "unit_price_labour": l.unit_price_labour,
                "cost_total": l.cost_total,
            })
        return res

