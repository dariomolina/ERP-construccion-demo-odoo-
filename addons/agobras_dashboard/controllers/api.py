from odoo import http
from odoo.http import request


class AgobrasDashboardAPI(http.Controller):
    @http.route("/agobras/api/dashboard/curva_s", type="json", auth="user", methods=["GET"], csrf=False)
    def curva_s(self, project_id=None, period="monthly", **kw):
        if not project_id:
            return {"error": "project_id requerido"}
        evm = request.env["agobras.evm"].sudo().search([("project_id", "=", int(project_id))], order="period asc")
        series = {"pv": [], "ev": [], "ac": [], "periods": []}
        for r in evm:
            series["periods"].append(str(r.period))
            series["pv"].append(r.pv)
            series["ev"].append(r.ev)
            series["ac"].append(r.ac)
        return series

