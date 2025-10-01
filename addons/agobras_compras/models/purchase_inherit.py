from odoo import fields, models


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    budget_line_id = fields.Many2one("agobras.budget.line", string="Línea de Presupuesto")

