from odoo import api, fields, models


class AgobrasRFQComparison(models.Model):
    _name = "agobras.rfq.comparison"
    _description = "Comparativa de RFQ por línea de presupuesto"

    name = fields.Char(required=True)
    budget_line_id = fields.Many2one("agobras.budget.line", required=True)
    line_ids = fields.One2many("agobras.rfq.comparison.line", "comparison_id")
    best_vendor_id = fields.Many2one("res.partner", compute="_compute_best", store=True)
    best_price = fields.Monetary(compute="_compute_best", store=True)
    currency_id = fields.Many2one("res.currency", default=lambda s: s.env.company.currency_id.id)

    @api.depends("line_ids.price", "line_ids.lead_time_days", "line_ids.freight_cost")
    def _compute_best(self):
        for comp in self:
            best = None
            for l in comp.line_ids:
                total = (l.price or 0.0) + (l.freight_cost or 0.0)
                score = total + (l.lead_time_days or 0) * 0.01
                if best is None or score < best["score"]:
                    best = {"vendor": l.vendor_id, "price": total, "score": score}
            comp.best_vendor_id = best["vendor"].id if best else False
            comp.best_price = best["price"] if best else 0.0


class AgobrasRFQComparisonLine(models.Model):
    _name = "agobras.rfq.comparison.line"
    _description = "Opción de proveedor en RFQ"

    comparison_id = fields.Many2one("agobras.rfq.comparison", required=True, ondelete="cascade")
    vendor_id = fields.Many2one("res.partner", required=True, domain=[("supplier_rank", ">", 0)])
    price = fields.Monetary(required=True)
    currency_id = fields.Many2one("res.currency", related="comparison_id.currency_id", store=True)
    lead_time_days = fields.Integer(string="Plazo (días)")
    freight_cost = fields.Monetary(string="Flete")
    notes = fields.Text()

